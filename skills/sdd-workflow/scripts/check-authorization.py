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


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    command = []
    if '--' in argv:
        pos = argv.index('--')
        command, argv = argv[pos + 1:], argv[:pos]
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='operation', required=True)
    for name in ('proposal', 'check', 'run'):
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
