# AetherAddons.zip in the repo (user, Dec 14 17:55): a player downloads it and
# unzips it into AddOns. Checks its shape, not its age: tools/make_release_zip.py
# rebuilds it on main at every release (HANDOFF.md, "How a release goes").
import os, re, sys, zipfile
ok = True
def expect(label, got, want):
    global ok
    good = got == want; ok &= good
    print(("ok   " if good else "FAIL ") + label + ("" if good else "   got %r, want %r" % (got, want)))
REPO = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
if not os.path.isdir(os.path.join(REPO, 'AetherHub')):
    REPO = '/home/claude/aether-suite'
path = os.path.join(REPO, 'AetherAddons.zip')
expect("AetherAddons.zip is in the repo", os.path.isfile(path), True)
if not os.path.isfile(path):
    print("FAILED"); sys.exit(1)
z = zipfile.ZipFile(path)
names = z.namelist()
tops = sorted({n.split('/')[0] for n in names})
folders = [t for t in tops if '.' not in t]
expect("thirteen Aether folders at the top", (len(folders), all(f.startswith('Aether') for f in folders)), (13, True))
docs = sorted(t for t in tops if '.' in t)
expect("the docs and the license beside them", docs,
       ['AetherAddons-LICENSE.txt', 'AetherAddons-NPC-Refresh.txt', 'AetherAddons-README.txt', 'AetherAddons-Reference.txt'])
for d in [n for n in names if n.endswith(('.txt', '.xml', '.ps1', '.cmd'))]:
    data = z.read(d)
    expect(d + " has CRLF line ends", data.count(b'\n') == data.count(b'\r\n') and data.count(b'\n') > 0, True)
expect("the license is the GNU GPL v3", z.read('AetherAddons-LICENSE.txt').decode().startswith(
    '                    GNU GENERAL PUBLIC LICENSE\r\n                       Version 3, 29 June 2007'), True)
expect("no repo-only files (tools, mock, notes)", [n for n in names if re.match(r'(tools|mock|refs)/|.*\.md$|setup\.sh', n)], [])
for f in folders:
    expect(f + " has its .toc", (f + '/' + f + '.toc') in names, True)
raw = 'AetherPathfinder/AetherPathfinder_Raw.lua'
expect("Pathfinder's NPC data is the placeholder (the updater fills it)", raw in names and z.getinfo(raw).file_size < 20000, True)
# The README's version table matches the .toc files inside the same zip.
readme = z.read('AetherAddons-README.txt').decode()
table = dict(re.findall(r'^  (Aether\w+)\s+(\d+\.\d+\.\d+)\s', readme, re.M))
tocs = {}
for f in folders:
    m = re.search(r'^## Version:\s*(\S+)', z.read(f + '/' + f + '.toc').decode('utf-8', 'replace'), re.M)
    tocs[f] = m.group(1) if m else None
expect("README version table = the .toc versions in the zip", table, tocs)
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
