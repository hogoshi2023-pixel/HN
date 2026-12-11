# -*- coding: utf-8 -*-
"""Which i18n keys are used vs. defined (literal t("key") calls only)."""
import io
import pathlib
import re
import sys

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.')
prefix = sys.argv[2] if len(sys.argv) > 2 else 'cc'

used = set()
for p in list(root.rglob('*.tsx')) + list(root.rglob('*.ts')):
    t = io.open(p, encoding='utf-8').read()
    used |= set(re.findall(r't\(\s*"(' + prefix + r'[A-Za-z0-9_.]*)"', t))
    used |= set(re.findall(r't\(\s*`(' + prefix + r'[A-Za-z0-9_.]*)`', t))

src = io.open(root / 'lib' / 'i18n.ts', encoding='utf-8').read()
defined = set(re.findall(r'"(' + prefix + r'[A-Za-z0-9_.]*)"\s*:', src))

print('used:', len(used))
print('orphans (defined, unused):', sorted(defined - used))
print('missing (used, undefined):', sorted(used - defined))
