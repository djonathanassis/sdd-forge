#!/usr/bin/env python3
"""Generate release markers from VERSION (not dependency revisions)."""
import argparse
import re
from pathlib import Path

root = Path(__file__).resolve().parent.parent
parser = argparse.ArgumentParser()
parser.add_argument('--check', action='store_true')
args = parser.parse_args()
version = (root / 'VERSION').read_text().strip()
if not re.fullmatch(r'\d+\.\d+\.\d+', version):
    raise SystemExit('VERSION inválida')
changes = []

def sync(path, text):
    if not path.is_file() or path.read_text() != text:
        changes.append(str(path.relative_to(root)))
        if not args.check:
            path.write_text(text)

for p in sorted((root / 'skills').glob('*/SKILL.md')):
    s = p.read_text()
    marker = '<!-- Modular SDD release: ' + version + ' -->'
    if re.search(r'^<!-- Modular SDD release: .* -->$', s, re.M):
        s = re.sub(r'^<!-- Modular SDD release: .* -->$', marker, s, flags=re.M)
    else:
        end = s.index('\n---\n', 4) + 5
        s = s[:end] + '\n' + marker + '\n' + s[end:]
    s = re.sub(r'(Modular SDD(?: —)? )v\d+\.\d+\.\d+(?: \(candidato\))?', lambda m: m[1]+'v'+version, s, count=1)
    sync(p, s)
readme = root / 'README.md'
sync(readme, re.sub(r'^# (?:SDD Forge|Modular SDD) v\d+\.\d+\.\d+[^\n]*', '# SDD Forge v'+version, readme.read_text(), count=1, flags=re.M))
for name in ('VERSION', 'DEPENDENCIES'):
    sync(root/'skills/sdd-doctor'/name, (root/name).read_text())
if changes:
    print(('Divergências: ' if args.check else 'Atualizados: ') + ', '.join(changes))
else:
    print('Marcadores, README e metadados do doctor consistentes.')
raise SystemExit(1 if args.check and changes else 0)
