-- When each line starts, is complete, and goes: logs "TEXT start|done|gone <line> f<frame>". Loaded after warp.lua, on any ROM;
-- tools/texttime.py runs it over all cutscenes. A start with no done = the scene cut the line off: many scenes feed the text
-- engine only while an animation runs, so a longer line can stop half-typed and stay like that.
local WRAM = emu.memType.snesWorkRam
local function r8(a) return emu.read(a, WRAM) end
local frame, line = 0, nil
local function event(what) if line then L.log(("TEXT %s %s f%d"):format(what, line, frame)) end end
local function start(id) event("gone"); line = id; event("start") end
local count, last = 0, nil  -- lines complete, frame of the last one
local function done() event("done"); count, last = count + 1, frame end  -- SHOOT=1: line_<count>.png 15 frames later (tools/tour.py)
L.on_exec(0xC25BF9, 0xC25BF9, function()  -- cards and EDIT labels use this routine too, but are drawn whole
  if r8(0x08D6) == 8 then start(("scene_%d/%d"):format(r8(0x1214), r8(0x122C))) end
end)
L.on_exec(0xC25DA9, 0xC25DA9, done)
L.on_exec(0xC30F64, 0xC30F64, function() if r8(0x15B7) == 0 then start("battle_" .. r8(0x15B8)) end end)
L.on_exec(0xC30FBF, 0xC30FBF, done)
local mode
L.on_frame(function(n)
  frame = n
  if mode and r8(0x08D6) ~= mode then event("gone"); line = nil end
  mode = r8(0x08D6)
  if SHOOT and last and n == last + 15 then L.shot(("line_%d.png"):format(count)) end
  if LINES and count >= LINES and n > last + 100 then L.stop() end  -- LINES: the scene has no more than this
end)
