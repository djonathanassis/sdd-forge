#!/usr/bin/env python3
"""Read-only inventory of Claude plugin settings/manifests; not a runtime probe."""
import json
import re
import sys
from pathlib import Path

config = Path(sys.argv[1]).expanduser()
project = Path(sys.argv[2]).resolve() if sys.argv[2] else None
wanted = set(sys.argv[3:])

def emit(*fields):
    print('\t'.join(str(x).replace('\t', ' ').replace('\r', ' ').replace('\n', ' ') for x in fields))

def safe(value, pattern):
    # Free text from the manifest can carry a credential: only known forms are shown.
    return value if isinstance(value, str) and re.fullmatch(pattern, value, re.ASCII) else 'UNKNOWN'

def invalid(name):
    raise ValueError(name)  # NaN and Infinity are not JSON: Claude Code ignores the whole file

def load(path):
    try:
        if path.exists() and not path.is_file():  # a FIFO would block the read
            raise ValueError(path)
        return json.loads(path.read_text(encoding='utf-8'), parse_constant=invalid)
    except FileNotFoundError:
        return None
    except (OSError, ValueError):
        emit('NOTE', f'Não foi possível interpretar {path}; estado UNKNOWN')
        return None

def same_project(value):
    if not isinstance(value, str) or not value or project is None:
        return False
    try:
        return Path(value).expanduser().resolve() == project
    except (OSError, RuntimeError):
        return False

enabled = {}
settings = [config / 'settings.json']
if project:
    settings.extend([project / '.claude/settings.json', project / '.claude/settings.local.json'])
for path in settings:
    data = load(path)
    if isinstance(data, dict) and isinstance(data.get('enabledPlugins'), dict):
        enabled.update({k: v for k, v in data['enabledPlugins'].items() if isinstance(v, bool)})
manifest = load(config / 'plugins/installed_plugins.json')
if not isinstance(manifest, dict) or manifest.get('version') != 2 or not isinstance(manifest.get('plugins'), dict):
    emit('NOTE', 'Manifesto de plugins instalados ausente ou formato não reconhecido; confirme /plugin na sessão.')
    sys.exit(0)
for raw_key, entries in sorted(manifest['plugins'].items()):
    key = safe(raw_key, r'[\w.-]{1,64}@[\w.-]{1,32}')
    if not isinstance(entries, list):
        # Old/unknown formats cannot prove active state.
        emit('NOTE', f'Formato de registro não reconhecido: {key}')
        continue
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        scope = entry.get('scope', 'unknown')
        if scope in ('project', 'local') and not same_project(entry.get('projectPath')):
            continue
        path = entry.get('installPath')
        if not isinstance(path, str) or not path:
            continue
        root = Path(path).expanduser()
        if not root.is_absolute():
            emit('NOTE', f'{key}: installPath relativo; confirmação manual necessária')
            continue
        state = 'enabled-config' if enabled.get(raw_key) is True else 'disabled-config' if enabled.get(raw_key) is False else 'unknown-config'
        if scope not in ('user', 'project', 'local'):
            state = 'unknown-config'
        try:
            candidates = sorted((root / 'skills').rglob('SKILL.md'))
        except OSError:
            candidates = []
        candidates = [skill for skill in candidates if skill.parent.name in wanted]
        scope = safe(scope, 'user|project|local|managed')
        version = safe(entry.get('version'), r'\d{1,5}(\.\d{1,5}){1,3}(-[a-z0-9.]{1,12})?|[0-9a-f]{7,40}')
        if candidates:
            emit('PLUGIN', key, version, scope, state, safe(entry.get('gitCommitSha'), '[0-9a-f]{40}'))
        for skill in candidates:
            name = skill.parent.name
            emit('SKILL', name, key, version, scope, state, skill)
    # Never print raw settings, credentials or full manifest contents.
