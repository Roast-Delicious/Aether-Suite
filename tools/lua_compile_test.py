# Every Aether Lua file compiles under Lua 5.1, WoW's Lua (Dec 21: AetherFrames
# passed 200 top-level locals mid-build, which would have stopped it loading
# in game; the other tests run on a newer Lua and only caught it by luck).
import glob, os, sys
import lupa.lua51 as l
L = l.LuaRuntime()
compile_ = L.eval('function(src, name) local f, err = loadstring(src, name); return f ~= nil, err end')
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
bad = 0; n = 0
for p in sorted(glob.glob(os.path.join(root, 'Aether*', '*.lua'))):
    n += 1
    ok, err = compile_(open(p, encoding='utf-8', errors='replace').read(), '@' + os.path.relpath(p, root))
    if not ok:
        bad += 1; print("FAIL %s: %s" % (os.path.relpath(p, root), err))
print("%d files compile under Lua 5.1" % (n - bad) if not bad else "%d of %d failed" % (bad, n))
sys.exit(1 if bad else 0)
