# -*- coding: utf-8 -*-
"""Full static audit of the APKDB payload scripts (read-only)."""
import io, os, re, sys
from collections import Counter, defaultdict

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

ROOT = sys.argv[1] if len(sys.argv) > 1 else 'base/APKDB_X'

def load(p):
    raw = open(p, 'rb').read()
    if raw.startswith(b'\xef\xbb\xbf'):
        return raw[3:].decode('utf-8', 'replace'), 'utf-8-bom', raw
    for enc in ('gbk', 'utf-8'):
        try:
            return raw.decode(enc), enc, raw
        except UnicodeDecodeError:
            pass
    return raw.decode('latin1'), 'latin1', raw

scripts = []
for dp, _, ns in os.walk(ROOT):
    for n in ns:
        if n.lower().endswith(('.bat', '.cmd')):
            scripts.append(os.path.join(dp, n))
scripts.sort()

# Also D.bat if present next to APKDB_X
d_bat = os.path.join(os.path.dirname(ROOT), 'D.bat')
if os.path.exists(d_bat):
    scripts.append(d_bat)

print('%-46s %-8s %-5s %s' % ('script', 'enc', 'lines', 'notes'))
print('-' * 110)
issues = defaultdict(list)

for p in scripts:
    rel = os.path.relpath(p, os.path.dirname(ROOT) if 'APKDB_X' in p else ROOT).replace('\\', '/')
    text, enc, raw = load(p)
    lines = text.splitlines()
    crlf = raw.count(b'\r\n')
    lf = raw.count(b'\n') - crlf
    if lf:
        issues[rel].append('%d LF-only' % lf)
    if enc == 'latin1':
        issues[rel].append('mixed/bad encoding')
    if enc == 'utf-8-bom':
        issues[rel].append('UTF-8 BOM')
    if enc == 'utf-8' and any(ord(c) > 127 for c in text):
        issues[rel].append('UTF-8 non-ASCII (cmd may misparse)')
    if 'chcp 65001' in text.lower():
        issues[rel].append('chcp 65001 present')

    labels = [m.group(1).lower() for m in re.finditer(r'(?mi)^\s*:([A-Za-z0-9_ ]+?)\s*$', text)]
    dup = [k for k, v in Counter(labels).items() if v > 1]
    if dup:
        issues[rel].append('dup labels: %s' % ','.join(dup[:6]))

    active_lines = []
    for ln in lines:
        s = ln.strip()
        if not s or s.startswith('::') or re.match(r'(?i)^(rem\b|@?rem\b)', s):
            continue
        active_lines.append(ln)
    active = '\r\n'.join(active_lines)

    gt = set(m.group(1).lower() for m in re.finditer(r'(?i)\bgoto\s+:?([A-Za-z0-9_]+)', active))
    missing = sorted(t for t in gt if t not in labels and t != 'eof')
    if missing:
        issues[rel].append('goto undefined: %s' % ','.join(missing[:8]))

    bare_exit = [i + 1 for i, l in enumerate(lines)
                 if re.match(r'(?i)^\s*exit\s*$', l) and not re.match(r'(?i)^\s*(::|rem)', l)]
    if bare_exit:
        issues[rel].append('bare exit line %s' % ','.join(map(str, bare_exit[:4])))

    if re.search(r'(?i)if\s+%1\s*==\s*\(\)', active):
        issues[rel].append('broken if %1 == ()')

    if re.search(r'(?i)if\s+%[a-z0-9_]+%?\s*==?\s*\(\)', active):
        pass

    # unterminated quote / control chars
    ctl = [i + 1 for i, l in enumerate(lines) if any(ord(c) < 32 and c != '\t' for c in l)]
    if ctl:
        issues[rel].append('ctrl chars line %s' % ','.join(map(str, ctl[:4])))

    # dead domains / stale versions
    for pat, tag in ((r'idoog\.me', 'dead domain idoog.me'), (r'coding\.net', 'dead domain coding.net'),
                     (r'apktool2[0-4][0-9]\.jar', 'old apktool jar ref'),
                     (r'v2\.1\.[0-4]\b', 'old version label')):
        if re.search(pat, text, re.I):
            issues[rel].append(tag)

    print('%-46s %-8s %-5d %s' % (rel, enc, len(lines), '; '.join(issues[rel])[:70]))

print('\n===== DETAIL =====')
for rel in sorted(issues):
    print(rel)
    for it in issues[rel]:
        print('   -', it)

print('\n===== .bat/.cmd/.ini encodings =====')
for dp, _, ns in os.walk(ROOT):
    for n in sorted(ns):
        low = n.lower()
        if low.endswith(('.bat', '.cmd', '.bat.ini', '.ini')):
            p = os.path.join(dp, n)
            _, enc, _ = load(p)
            print('%-58s %s' % (os.path.relpath(p, ROOT), enc))
