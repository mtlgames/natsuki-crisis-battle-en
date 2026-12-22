-- String viewer: show string ids FROM..TO of one table, each in the game's own box, one shot per id (<table>_<id>.png).
--   emu.py ROM --out work/qa/view --script tools/debug/viewer.lua --var "VIEW='battle'" --var FROM=0 --var TO=21 --frames 20000
--   VIEW: cutscene (0-34), card (0-9), edit (0-70), battle (0-21). tools/viewer.py runs all of them.
-- It enters the screen that draws the table, swaps the id in where the game picks its string, waits for the end of the
-- string, shoots, and goes on. "VIEW <table> <id> f<frame>" is logged per shot; the run ends after TO.
local WRAM = emu.memType.snesWorkRam
local function r8(a) return emu.read(a, WRAM) end
local function r16(a) return emu.read16(a, WRAM) end
local function w8(a, v) emu.write(a, v, WRAM) end
local function w16(a, v) emu.write16(a, v, WRAM) end
local MODE_NEXT, MODE = 0x08D4, 0x08D6

local id, picked, done = FROM, false, false  -- id on show, the game picked it, its last character is drawn
local TABLES = {
  -- The 16x16 engine reads a table pointer at $1232 and an index at $122C
  -- Scene 0 waits for its text; the HYAKU endings run for a fixed time and cut a long line off
  cutscene = { mode = 8, ram = { [0x1214] = 0 }, table16 = 0xC25DB2, wait = 20 },
  edit = { mode = 11, ram = { [0x1259] = 1 }, table16 = 0xC339B4, wait = 12, stay = true },
  card = { mode = 14, table16 = 0xC26385, wait = 120 },  -- the card fades out after about 200
  battle = { mode = 6, ram = { [0x1580] = 0, [0x1581] = 0 }, wait = 10 },
}
local T = TABLES[VIEW] or error("viewer.lua: no table " .. tostring(VIEW))

local index
L.on_exec(0xC25BF9, 0xC25BF9, function()  -- 16x16: string pick, before its table and index are read
  if not T.table16 or r16(MODE) ~= T.mode or (T.stay and not T.open) then return end
  index = r8(0x122C)
  w16(0x1232, T.table16 & 0xFFFF); w8(0x1234, T.table16 >> 16); w8(0x122C, id)
  picked, done = true, VIEW ~= "cutscene"  -- cards and EDIT labels are drawn whole
end)
L.on_exec(0xC25C2B, 0xC25C2B, function()  -- index read: give the game its own back
  if index then w8(0x122C, index); index = nil end
end)
L.on_exec(0xC25DA9, 0xC25DA9, function() done = picked end)  -- 16x16: FFFF reached
L.on_exec(0xC30F64, 0xC30F64, function()  -- 8x8: next character, line in $15B8, position in $15B7
  if VIEW == "battle" and not picked then w8(0x15B8, id); picked = true end
end)
L.on_exec(0xC30FBF, 0xC30FBF, function() done = picked end)  -- 8x8: FF reached

local function enter()
  for a, v in pairs(T.ram or {}) do w8(a, v) end
  if VIEW == "card" then w8(0x1214, math.max(id - 1, 0)) end  -- the game's index is $1214 + 1
  w16(MODE_NEXT, T.mode)
end
local running = false  -- the mode's init is done: $C0:01B2 ends the main loop's idle spin ($C0:01AD), once a frame
L.on_exec(0xC001B2, 0xC001B2,function() running = r16(MODE_NEXT) == 0xFFFF end)
local started, idle, inEdit = false, 0, 0
L.on_frame(function(n)
  local ready = running and r16(MODE)
  running = false
  if not started then  -- cards need the font a cutscene loads: go through mode 8 first
    if ready == 3 then
      if VIEW == "card" then w8(0x1214, 0); w16(MODE_NEXT, 8) else enter() end
      started = true
    end
    return
  end
  if VIEW == "card" and ready == 8 then enter(); return end
  if T.stay and not T.open then  -- EDIT: open the move list, then every Left/Right redraws the label
    if ready == T.mode then inEdit = inEdit + 1 end
    if inEdit == 60 then L.press("down", 6) elseif inEdit == 100 then L.press("a", 6)
    elseif inEdit == 160 then T.open = true; L.press("left", 6) end
    return
  end
  if not done then
    if VIEW == "cutscene" and picked and r8(0x1242) > 1 then w8(0x1242, 1) end  -- frames to the next character (8)
    return
  end
  idle = idle + 1
  if idle < T.wait then return end
  local name = ("%s_%02d"):format(VIEW, id)
  L.shot(name .. ".png")
  L.log(("VIEW %s %d f%d"):format(VIEW, id, n))
  id, picked, done, idle = id + 1, false, false, 0
  if id > TO then L.stop() elseif T.stay then L.press(id % 2 == 0 and "left" or "right", 6) else enter() end
end)
