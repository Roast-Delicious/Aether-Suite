# Builds AetherAddons.zip at the repo root: what a player unzips into their
# AddOns folder (user, Dec 14 17:55: "the AetherAddons zip should be in git, so
# all they'd have to do is copy the zip"). Run it on main after each release,
# then commit the zip with the release.
#
# - Only committed files (git archive of HEAD): nothing half-done gets in.
# - The thirteen Aether folders at the top of the zip, plus the docs and the
#   license as AetherAddons-*.txt beside them; every text file (.lua, .toc,
#   .xml, .txt, .ps1, .cmd) in CRLF, byte for byte what's installed on the
#   user's PC (checked file by file, Dec 14).
# - Fixed timestamps and sorted entries: the same commit gives the same zip,
#   so git only sees a change when the addons change.
# Usage: python3 -I tools/make_release_zip.py [REF]   (default HEAD)
import io, os, subprocess, sys, tarfile, zipfile
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = sys.argv[1] if len(sys.argv) > 1 else 'HEAD'
OUT = os.path.join(REPO, 'AetherAddons.zip')
DOCS = {'AetherAddons-README.txt': 'AetherAddons-README.txt',
        'AetherAddons-Reference.txt': 'AetherAddons-Reference.txt',
        'AetherAddons-NPC-Refresh.txt': 'AetherAddons-NPC-Refresh.txt',
        'LICENSE': 'AetherAddons-LICENSE.txt'}
STAMP = (2026, 1, 1, 0, 0, 0)
CRLF = ('.lua', '.toc', '.xml', '.txt', '.ps1', '.cmd')   # every text file; images and fonts as they are

names = subprocess.run(['git', '-C', REPO, 'ls-tree', '--name-only', REF],
                       check=True, capture_output=True, text=True).stdout.split()
folders = sorted(n for n in names if n.startswith('Aether') and '.' not in n)
assert 'art-archive' not in folders   # retired art stays out of the zip (user Dec 22 04:04)
missing = [d for d in DOCS if d not in names]
assert not missing, ('not committed', missing)
tar = subprocess.run(['git', '-C', REPO, 'archive', '--format=tar', REF] + folders + list(DOCS),
                     check=True, capture_output=True).stdout
entries = {}
with tarfile.open(fileobj=io.BytesIO(tar)) as t:
    for m in t.getmembers():
        if not m.isfile():
            continue
        data = t.extractfile(m).read()
        name = m.name
        if name in DOCS:
            name = DOCS[name]
        if name.endswith(CRLF):            # Windows text files in CRLF, like the user's install
            data = data.replace(b'\r\n', b'\n').replace(b'\n', b'\r\n')
        entries[name] = data
tmp = OUT + '.tmp'
with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for name in sorted(entries):
        info = zipfile.ZipInfo(name, STAMP)
        info.compress_type = zipfile.ZIP_DEFLATED
        info.external_attr = 0o644 << 16
        z.writestr(info, entries[name])
os.replace(tmp, OUT)
print('%s: %d folders, %d files, %d KB, from %s' % (os.path.basename(OUT), len(folders), len(entries),
                                                    os.path.getsize(OUT) // 1024, REF))
