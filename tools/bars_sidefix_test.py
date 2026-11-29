# Needs the user's own saved-variable files (staged from the WTF folder at
# session start, not kept in the public repo); skipped without them.
import os as _os, sys as _sys
_need = ['/mnt/user-data/uploads/54619117#1--SavedVariables/AetherBars.lua']
if not all(_os.path.exists(_p) for _p in _need):
    print('SKIP: needs ' + ', '.join(_os.path.basename(_p) for _p in _need) + ' from the WTF folder')
    _sys.exit(0)

from lupa import LuaRuntime
L=LuaRuntime(unpack_returned_tuples=True)
L.execute(open('/mnt/user-data/uploads/54619117#1--SavedVariables/AetherBars.lua').read())
src=open('/home/claude/brand/AetherBars/AetherBars.lua').read()
a=src.index('        -- 1.13.4: an older Align'); b=src.index('        AetherBarsDB, AetherBarsCharDB = db, db')
L.execute('db=AetherBarsDB\n'+src[a:b])
print("before had MultiBarRight: True")
print("after align keys:", sorted(L.eval('db.align').keys()), "flag:", L.eval('db.sideFix1134'))
L.execute('db.align.MultiBarRight={1,2}\n'+src[a:b]); print("second load keeps a new spot:", L.eval('db.align.MultiBarRight') is not None)
