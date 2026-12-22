-- With warp.lua: dump VRAM, palette and OAM when the scene's proof shot is taken (L.stop), as <out>/<SCENE>.vram.bin ...
--   emu.py ROM --out DIR --script tools/debug/dumpend.lua --script tools/debug/warp.lua --var "SCENE='win_00'" --frames 2400
local stop = L.stop
L.stop = function() L.dump_ppu(SCENE); stop() end
