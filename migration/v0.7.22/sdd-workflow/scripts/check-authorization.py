#!/usr/bin/env python3
"""R20-02: protótipo de preflight de autorização declarada, não sandbox.

Não autentica o operador, não intercepta ferramentas, não aprova G4 e não
faz stage/commit. Apenas o comando executado por run passa pelo preflight.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys


class Refused(ValueError):
    pass


def require(condition, reason):
    if not condition:
        raise Refused(reason)


def git(root, *args):
    result = subprocess.run(['git', '-C', str(root), *args], capture_output=True)
    require(result.returncode == 0, 'git-failed: ' + result.stderr.decode(errors='replace').strip())
    return result.stdout


def project(value):
    root = Path(value).resolve(strict=True)
    require(root.is_dir(), 'project-not-directory')
    actual = Path(os.fsdecode(git(root, 'rev-parse', '--show-toplevel').rstrip(b'\n'))).resolve()
    require(root == actual, 'project-not-git-root')
    return root


def relative(value):
    require(isinstance(value, str) and value and '\\' not in value and '\x00' not in value,
            'invalid-path')
    p = PurePosixPath(value)
    require(not p.is_absolute() and str(p) == value and all(x not in ('.', '..', '.git') for x in p.parts)
            and bool(p.parts), 'invalid-path: ' + value)
    return p


def safe_path(root, value):
    p = relative(value)
    current = root
    for part in p.parts:
        current = current / part
        require(not current.is_symlink(), 'symlink-path: ' + value)
    require(current.resolve().is_relative_to(root), 'path-outside-project: ' + value)
    return current


def sha(root, value):
    p = safe_path(root, value)
    require(p.is_file(), 'document-not-found: ' + value)
    return hashlib.sha256(p.read_bytes()).hexdigest()


def paths(root, values):
    require(isinstance(values, list) and bool(values), 'empty-scope')
    for value in values:
        safe_path(root, value)
    require(len(values) == len(set(values)), 'duplicate-scope-path')
    return set(values)


def private_receipt(root, value):
    original = Path(value).absolute()
    require(not original.is_symlink(), 'receipt-symlink')
    p = original.resolve(strict=True)
    require(not p.is_relative_to(root), 'receipt-inside-project')
    require(p.is_file(), 'receipt-not-file')
    require(not (p.stat().st_mode & 0o077) and not (p.parent.stat().st_mode & 0o077),
            'receipt-not-private')
    data = json.loads(p.read_text(encoding='utf-8'))
    require(isinstance(data, dict), 'invalid-receipt')
    return data


def request(args):
    root = project(args.project)
    require(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]{0,127}', args.task), 'invalid-task')
    require(args.spec != args.plan, 'spec-and-plan-must-be-distinct-in-prototype')
    docs = {key: {'path': value, 'sha256': sha(root, value)}
            for key, value in [('spec', args.spec), ('plan', args.plan)]}
    scope = sorted(paths(root, args.path))
    return root, {'schema': 1, 'project': str(root), 'task': args.task,
                  'action': args.action, 'documents': docs, 'paths': scope}


def verify(args):
    root, expected = request(args)
    receipt = private_receipt(root, args.receipt)
    require(type(receipt.get('schema')) is int and receipt['schema'] == 1, 'unsupported-receipt-schema')
    require(receipt.get('authority') == 'declared', 'unsupported-authority')
    require(isinstance(receipt.get('approval_ref'), str) and bool(receipt['approval_ref'].strip()),
            'missing-approval-reference')
    require(args.allow_declared, 'human-authority-not-authenticated: explicit prototype opt-in required')
    for key in ('project', 'task', 'action'):
        require(receipt.get(key) == expected[key], key + '-mismatch')
    require(receipt.get('documents') == expected['documents'], 'stale-document-revision')
    approved = paths(root, receipt.get('paths'))
    proposed = set(expected['paths'])
    require(proposed <= approved, 'scope-mismatch')
    if args.action == 'commit':
        # --no-renames exposes both sides of a rename; use NUL-delimited paths.
        staged = {os.fsdecode(p) for p in git(root, 'diff', '--cached', '--name-only', '--no-renames', '-z', '--').split(b'\0') if p}
        require(proposed == approved == staged, 'staged-scope-mismatch: ' +
                json.dumps({'missing': sorted(approved - staged), 'extra': sorted(staged - approved)}, ensure_ascii=True))
    return root


def verify_delivery(root, args):
    """Experimental read-only delivery preflight, not commit or approval."""
    journal = Path(args.journal).absolute()
    require(not journal.is_symlink(), 'journal-symlink')
    journal = journal.resolve(strict=True)
    require(journal.is_file() and not journal.is_relative_to(root), 'journal-not-private-file')
    require(not (journal.stat().st_mode & 0o077) and not (journal.parent.stat().st_mode & 0o077),
            'journal-not-private')
    with journal.open(encoding='utf-8') as stream:
        header = json.loads(stream.readline())
    require(isinstance(header, dict) and header.get('root') == str(root), 'journal-project-mismatch')
    verifier = Path(__file__).resolve().parents[2] / 'sdd-implement/scripts/check-execution.py'
    result = subprocess.run([sys.executable, str(verifier), 'report', str(journal)],
                            cwd=root, capture_output=True, text=True)
    require(result.returncode == 0, 'journal-current-check-failed')
    report = json.loads(result.stdout)
    require(report.get('g4') == 'ATENDIDO_REGISTRADO' and report.get('closed') is True,
            'journal-not-closed-attended')
    require(report.get('task') == args.task, 'journal-task-mismatch-or-unbound')
    inventory = {os.fsdecode(p) for p in git(root, 'ls-files', '-co', '--exclude-standard', '-z').split(b'\0') if p}
    require({args.spec, args.plan} <= inventory, 'documents-not-covered-by-fingerprint')
    # The reviewed worktree includes all tracked and nonignored untracked files.
    # A subset of the reviewed delta must not pass as an equivalent index.
    # Compare bytes and mode for the entire inventory, including staged deletions.
    for name in sorted(inventory | set(args.path)):
        path = safe_path(root, name)
        entries = git(root, '--literal-pathspecs', 'ls-files', '--stage', '-z', '--', name)
        if not entries:
            require(not path.exists(), 'staged-content-mismatch: ' + name)
            continue
        records = entries.rstrip(b'\0').split(b'\0')
        require(len(records) == 1, 'unmerged-index: ' + name)
        meta, raw_name = records[0].split(b'\t', 1)
        mode, oid, stage = meta.split()
        require(os.fsdecode(raw_name) == name and stage == b'0' and mode in (b'100644', b'100755')
                and path.is_file(), 'unsupported-index-entry: ' + name)
        require((mode == b'100755') == bool(path.stat().st_mode & 0o111)
                and git(root, 'cat-file', 'blob', oid.decode('ascii')) == path.read_bytes(),
                'staged-content-mismatch: ' + name)
    # Same scope and current target again to detect changes during inspection.
    verify(args)
    final = subprocess.run([sys.executable, str(verifier), 'report', str(journal)],
                           cwd=root, capture_output=True, text=True)
    require(final.returncode == 0 and final.stdout == result.stdout, 'journal-changed-during-preflight')


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    command = []
    if '--' in argv:
        pos = argv.index('--')
        command, argv = argv[pos + 1:], argv[:pos]
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='operation', required=True)
    for name in ('proposal', 'check', 'run', 'delivery'):
        p = sub.add_parser(name)
        p.add_argument('--project', required=True)
        p.add_argument('--task', required=True)
        p.add_argument('--spec', required=True)
        p.add_argument('--plan', required=True)
        p.add_argument('--action', choices=('implement', 'commit'), required=True)
        p.add_argument('--path', action='append', required=True, help='caminho relativo; repita por arquivo')
        if name != 'proposal':
            p.add_argument('--receipt', required=True)
            p.add_argument('--allow-declared', action='store_true', help='somente experimento; identidade humana não autenticada')
        if name == 'delivery':
            p.add_argument('--journal', required=True, help='journal privado fechado da tarefa')
    args = parser.parse_args(argv)
    try:
        if args.operation == 'proposal':
            require(not command, 'unexpected-command')
            _, data = request(args)
            # A proposal is deliberately NOT an approval.
            print(json.dumps(dict(data, authority='declared', approval_ref=''), indent=2, ensure_ascii=False))
            return 0
        require(args.operation == 'run' or not command, 'unexpected-command')
        if args.operation == 'run':
            require(args.action == 'implement' and command, 'run-only-supports-implementation-command')
        root = verify(args)
        if args.operation == 'delivery':
            require(args.action == 'commit', 'delivery-only-supports-commit-preflight')
            verify_delivery(root, args)
            print('ENTREGA CONFERIDA — journal atual fechado e índice conferido; não autoriza nem executa commit.')
        print('PREFLIGHT OK — autorização declarada, identidade humana NÃO autenticada; '
              'não é sandbox nem aprovação G4/Git.', flush=True)
        if args.operation == 'run':
            result = subprocess.run(command, cwd=root)
            print('RESULTADO REAL DO COMANDO: exit=' + str(result.returncode), flush=True)
            return result.returncode if result.returncode >= 0 else 128 - result.returncode
        return 0
    except (Refused, OSError, ValueError, TypeError) as error:
        print('PREFLIGHT RECUSADO: ' + str(error), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
