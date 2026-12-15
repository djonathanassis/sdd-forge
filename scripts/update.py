#!/usr/bin/env python3
"""Explicit, core-only updater for SDD Forge releases. Requires Python 3.10+ and gh."""
import argparse
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile

REPO = 'djonathanassis/sdd-forge'
OWN = ('sdd-workflow', 'sdd-hld', 'sdd-lld', 'sdd-roadmap', 'sdd-prd', 'sdd-spec',
       'sdd-tasks', 'sdd-plan-task', 'sdd-implement', 'sdd-setup', 'sdd-doctor')
TAG = re.compile(r'v?(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)\Z')
MARKER = re.compile(r'^<!-- Modular SDD release: (\d+\.\d+\.\d+) -->$', re.M)

class UpdateError(Exception):
    pass

def version(s):
    m = TAG.fullmatch(s)
    if not m:
        raise UpdateError(f'Versão inválida: {s}')
    return tuple(map(int, m.groups()))

def gh_json(endpoint):
    return json.loads(subprocess.check_output(['gh', 'api', '--hostname', 'github.com', endpoint], text=True))

def releases():
    page = 1
    while True:
        items = gh_json(f'repos/{REPO}/releases?per_page=100&page={page}')
        if not isinstance(items, list):
            raise UpdateError('Resposta de releases inválida')
        yield from items
        if len(items) < 100:
            break
        page += 1

def choose(items, requested=None, prerelease=False):
    candidates = []
    for r in items:
        tag = r.get('tag_name', '')
        if r.get('draft') or not TAG.fullmatch(tag) or not tag.startswith('v'):
            continue
        if requested is not None:
            if version(tag) == version(requested):
                candidates.append(r)
        elif prerelease or not r.get('prerelease'):
            candidates.append(r)
    if not candidates:
        raise UpdateError('Nenhuma release elegível; informe --version ou permita --prerelease.')
    return max(candidates, key=lambda r: version(r['tag_name']))

def release_of(p):
    if p.is_symlink() or not p.is_dir() or (p/'SKILL.md').is_symlink():
        return None
    f = p/'SKILL.md'
    if not f.is_file():
        return None
    matches = MARKER.findall(f.read_text(encoding='utf-8'))
    return matches[0] if len(matches) == 1 and TAG.fullmatch(matches[0]) else None

def tree(p):
    """Return exact regular-file and directory inventory; refuse links and special files."""
    if p.is_symlink() or not p.is_dir():
        raise UpdateError(f'Diretório inválido ou symlink: {p}')
    out = {}
    for q in p.rglob('*'):
        key = q.relative_to(p).as_posix()
        if q.is_symlink():
            raise UpdateError(f'Symlink preservado: {q}')
        if q.is_dir():
            out[key] = None
        elif q.is_file():
            out[key] = q.read_bytes()
        else:
            raise UpdateError(f'Arquivo especial preservado: {q}')
    return out

def extract(archive, target):
    """Extract GitHub archive without trusting paths, links, devices or duplicate files."""
    root = None
    seen = set()
    total = 0
    with tarfile.open(archive, 'r:gz') as tf:
        for member in tf:
            path = PurePosixPath(member.name)
            if path.is_absolute() or '..' in path.parts or not path.parts:
                raise UpdateError('Caminho inseguro no pacote')
            if root is None:
                root = path.parts[0]
            if path.parts[0] != root or not (member.isdir() or member.isfile()):
                raise UpdateError('Pacote com múltiplas raízes ou entradas não regulares')
            if len(path.parts) == 1:
                if not member.isdir():
                    raise UpdateError('Raiz inválida no pacote')
                continue
            rel = PurePosixPath(*path.parts[1:])
            if rel in seen:
                raise UpdateError('Entrada duplicada no pacote')
            seen.add(rel)
            total += member.size
            if total > 128 * 1024 * 1024 or len(seen) > 20000:
                raise UpdateError('Pacote excede limites de extração')
            dest = target.joinpath(*rel.parts)
            if member.isdir():
                dest.mkdir(parents=True, exist_ok=True)
            else:
                dest.parent.mkdir(parents=True, exist_ok=True)
                with tf.extractfile(member) as src, dest.open('xb') as dst:
                    shutil.copyfileobj(src, dst)
                # Git archives preserve the executable bit. Do not restore special bits,
                # ownership or group/world write permissions from the archive.
                dest.chmod(0o755 if member.mode & 0o111 else 0o644)
    if not seen:
        raise UpdateError('Pacote vazio')

def validate(package, tag):
    want = tag.removeprefix('v')
    if (package/'VERSION').read_text().strip() != want:
        raise UpdateError('VERSION não corresponde à tag')
    for name in ('install.sh', 'DEPENDENCIES', 'skills/sdd-doctor/scripts/doctor.sh'):
        if not (package/name).is_file():
            raise UpdateError(f'Arquivo obrigatório ausente: {name}')
    for name in OWN:
        if release_of(package/'skills'/name) != want:
            raise UpdateError(f'Marcador de release inválido: {name}')

def destination(args):
    if args.project is not None:
        p = Path(args.project).expanduser().resolve(strict=True)
        if not p.is_dir():
            raise UpdateError('Projeto inválido')
        base = p / ('.claude' if args.agent == 'claude-code' else '.opencode')
    elif args.agent == 'claude-code':
        base = Path(os.environ.get('CLAUDE_CONFIG_DIR') or Path.home()/'.claude')
    else:
        base = Path(os.environ.get('XDG_CONFIG_HOME') or Path.home()/'.config')/'opencode'
    base = base.expanduser().absolute()
    if base.is_symlink() or (base/'skills').is_symlink():
        raise UpdateError('Destino é symlink; revisão manual necessária')
    return base/'skills'

def inventory(dest):
    return {n: release_of(dest/n) for n in OWN if (dest/n).exists() or (dest/n).is_symlink()}

def preflight(package, dest, tag):
    current = inventory(dest)
    if not current:
        raise UpdateError('Nenhum núcleo instalado neste escopo; use install.sh.')
    conflicts = []
    if (dest.parent/'modular-sdd-backups').is_symlink():
        conflicts.append('modular-sdd-backups: symlink; revisão manual necessária')
    for n in OWN:
        p = dest/n
        if n not in current:
            print(f'AUSENTE: {n} (será instalado)')
            continue
        if current[n] and version(current[n]) > version(tag):
            conflicts.append(f'{n}: downgrade não autorizado')
            continue
        try:
            actual = tree(p)
            if actual == tree(package/'skills'/n):
                print(f'IGUAL: {n}')
                continue
            # Migration snapshots are the trusted content baseline, not marker text alone.
            matches = []
            for snapshot in sorted((package/'migration').glob('v*')):
                m = re.fullmatch(r'v(0|[1-9]\d*)\.(0|[1-9]\d*)(?:\.(0|[1-9]\d*))?(?:-[a-zA-Z0-9_-]+)?', snapshot.name)
                if m and tuple(int(x or '0') for x in m.groups()) < version(tag) and not snapshot.is_symlink() and (snapshot/n).is_dir():
                    if actual == tree(snapshot/n):
                        matches.append(snapshot.name)
            if matches:
                print(f'MIGRÁVEL: {n} ({", ".join(matches)})')
            else:
                conflicts.append(f'{n}: conteúdo alterado ou versão sem snapshot reconhecido')
        except UpdateError as e:
            conflicts.append(f'{n}: {e}')
    # A legacy active skill is not silently removed by an updater.
    if (dest/'sdd-design').exists() or (dest/'sdd-design').is_symlink():
        conflicts.append('sdd-design: instalação legada; migração manual pelo instalador')
    for conflict in conflicts:
        print(f'CONFLITO: {conflict}', file=sys.stderr)
    return not conflicts

def main(argv=None):
    p = argparse.ArgumentParser(description='Atualiza o núcleo SDD Forge usando releases do GitHub.')
    p.add_argument('--agent', choices=['claude-code','opencode'], required=True)
    scope = p.add_mutually_exclusive_group(required=True)
    scope.add_argument('--project')
    scope.add_argument('--global', dest='global_scope', action='store_true')
    select = p.add_mutually_exclusive_group(required=True)
    select.add_argument('--check', action='store_true')
    select.add_argument('--version')
    select.add_argument('--latest', action='store_true')
    p.add_argument('--prerelease', action='store_true', help='Inclui pre-releases em --latest/--check')
    p.add_argument('--dry-run', action='store_true')
    a = p.parse_args(argv)
    try:
        if a.version:
            version(a.version)
        dest = destination(a)
        inv = inventory(dest)
        print(f'Destino: {dest}')
        print('Versões detectadas: ' + (', '.join(sorted({v or 'UNKNOWN' for v in inv.values()})) or 'nenhuma'))
        if not shutil.which('gh'):
            raise UpdateError('GitHub CLI ausente. Instale gh e execute gh auth login.')
        r = choose(releases(), a.version, a.prerelease)
        tag = r['tag_name']
        print(f'Release selecionada: {tag}' + (' (pre-release)' if r.get('prerelease') else ''))
        if a.check:
            versions = {version(v) for v in inv.values() if v}
            if len(inv) == len(OWN) and None not in inv.values() and len(versions) == 1:
                installed = next(iter(versions))
                print('Atualização disponível.' if installed < version(tag) else 'Versão selecionada já instalada.' if installed == version(tag) else 'Versão selecionada é anterior à instalada.')
            else:
                print('Instalação ausente, incompleta ou com versões mistas; confira o diagnóstico.')
            return 0
        # Pin the resolved commit, not a mutable branch or tag, for the download.
        sha = gh_json(f'repos/{REPO}/commits/{tag}').get('sha', '')
        if not re.fullmatch(r'[0-9a-f]{40}', sha):
            raise UpdateError('Não foi possível resolver o commit da release')
        print(f'Commit da release: {sha}')
        with tempfile.TemporaryDirectory(prefix='sdd-forge-update-') as d:
            tmp = Path(d)
            archive = tmp/'release.tar.gz'
            with archive.open('wb') as f:
                subprocess.run(['gh','api','--hostname','github.com',f'repos/{REPO}/tarball/{sha}'], stdout=f, check=True)
            package = tmp/'package'
            package.mkdir()
            extract(archive, package)
            validate(package, tag)
            if not preflight(package, dest, tag):
                print('Atualização bloqueada; nenhuma skill foi alterada.', file=sys.stderr)
                return 2
            if a.dry_run:
                print('Dry-run concluído; nenhuma skill foi alterada.')
                return 0
            args = ['bash', str(package/'install.sh'), '--agent', a.agent, '--core-only']
            args += ['--project', str(Path(a.project).expanduser().resolve())] if a.project else ['--global']
            rc = subprocess.run(args, cwd=package).returncode
            if rc == 0:
                if any(release_of(dest/n) != tag[1:] or tree(dest/n) != tree(package/'skills'/n) for n in OWN):
                    raise UpdateError('Instalador retornou sucesso, mas versões instaladas divergem')
                print('Atualização concluída. Reinicie o agente e confirme a versão carregada.')
            else:
                print(f'Instalador terminou com código {rc}; confira o diagnóstico e backups.', file=sys.stderr)
            return rc if rc in (0,1,2) else 1
    except (UpdateError, OSError, ValueError, subprocess.CalledProcessError, tarfile.TarError) as e:
        print(f'ERRO: {e}', file=sys.stderr)
        return 1

if __name__ == '__main__':
    sys.exit(main())
