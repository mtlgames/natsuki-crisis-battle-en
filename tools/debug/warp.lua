-- Debug warp: from a cold boot, jump to one scene of tools/debug/scenes.tsv.
--   emu.py ROM --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='cut_03'" --frames 1200 --sheet
--   options, each --var NAME=1: GOD (1P can't be beaten), WEAK (one hit beats 2P), LOSE (one hit
--   beats 1P), WINS=n (HYAKU: at least n wins; without a SCENE these are the playtest cheats, docs/playtester-brief.md), STAY (run on after the scene is reached), TRACE (log state changes),
--   TRAP (original ROM only: fail when free space is read)
-- A scene is: the mode to enter with the RAM it reads (enter), pokes and presses on the way (steps), and the RAM or code
-- event that proves the screen is up (goal). `hold` frames after the goal the run ends, so the last frame is the proof shot.
-- scene_states.py regen passes SCENE_FLAG/SCENE_VAL; "SCENE_OK <scene>" is logged when that byte and the goal both hold.
-- RAM and mode numbers: docs/re/modes.md
local WRAM = emu.memType.snesWorkRam
local function r8(a) return emu.read(a, WRAM) end
local function r16(a) return emu.read16(a, WRAM) end
local function w8(a, v) emu.write(a, v, WRAM) end
local function w16(a, v) emu.write16(a, v, WRAM) end

local MODE_NEXT, MODE = 0x08D4, 0x08D6
local FIGHT, LETTERS, ROUND, WINS100 = 0x0F69, 0x0F7E, 0x0F65, 0x0F60  -- fight state, lettering state, round, HYAKU wins
local HP1, HP2 = 0x095F, 0x0A5F                                        -- 0100 full, negative = knocked out

-- Text events: whole messages drawn so far, by either engine
local typed16, typed8 = 0, 0
L.on_exec(0xC25DA9, 0xC25DA9, function() typed16 = typed16 + 1 end)
L.on_exec(0xC30FBF, 0xC30FBF, function() typed8 = typed8 + 1 end)

-- $C0:01AD is the main loop's idle spin: it runs only after the mode's init, while $08D4/$08D6 change before it.
-- $C0:01B2 is its way out, once a frame: a hook on the spin itself fires thousands of times a frame
local running = false
L.on_exec(0xC001B2, 0xC001B2,function() running = r16(MODE_NEXT) == 0xFFFF end)
local inMode, since = nil, 0  -- current mode once its init is done, frames in it
local sinceStep = 0           -- frames since the last step ran
local function later(n) return function() return sinceStep >= n end end
local function mode(m) return function() return inMode == m end end
local function after(m, n) return function() return inMode == m and since >= n end end
local function text16(n) return function() return typed16 >= n end end
local function text8(n) return function() return typed8 >= n end end
local function at(a, v) return function() return r8(a) == v end end
local function both(f, g) return function() return f() and g() end end

local function go(m, bytes) return function()
  for a, v in pairs(bytes or {}) do w8(a, v) end
  w16(MODE_NEXT, m)
end end
local function press(spec) return function() L.press(spec, 6) end end

local S = {}
local function scene(name, enter, goal, hold, steps) S[name] = { enter = enter, goal = goal, hold = hold or 30, steps = steps or {} } end

-- Menus
scene("notice", go(3), after(3, 60))
scene("opening", go(13), after(13, 210))
scene("title", go(4), after(4, 300))
scene("menu", go(4), after(4, 420), 60, { { after(4, 360), press("start") } })
scene("option", go(5), after(5, 60))
scene("hidden_option", go(12), after(12, 60))
scene("password", go(10, { [0x1259] = 3 }), after(10, 60))
-- $1259 bit 0: the extra characters are unlocked; bit 1: HYAKU select (the main menu sets it)
scene("select_vs", go(7, { [0x0F5B] = 0, [0x1259] = 0 }), after(7, 180))
scene("select_vs_all", go(7, { [0x0F5B] = 0, [0x1259] = 1 }), after(7, 180))
scene("select_hyaku", go(7, { [0x0F5B] = 2, [0x1259] = 2 }), after(7, 180))
scene("select_stage", go(7, { [0x0F5B] = 0, [0x1259] = 0 }), later(150), 1,
  { { after(7, 180), press("a") }, { later(60), press("a") }, { later(60), press("a") } })
-- Kocho (character 11) can't be played: picking him stamps "not available" on his portrait
scene("select_vs_kocho", go(7, { [0x0F5B] = 0, [0x1259] = 1 }), both(later(60), at(0x125D, 11)), 1,
  { { after(7, 180), press("a") }, { later(60), function() w8(0x125D, 11); L.press("a", 6) end } })
scene("select_hyaku_edit",go(7, { [0x0F5B] = 2, [0x1259] = 3 }), later(90), 1, { { after(7, 180), press("right") }, { later(30), press("a") } })
scene("password_edit", go(10, { [0x1259] = 3 }), later(90), 1, { { after(10, 90), press("right") }, { later(30), press("a") } })
-- The countdown digit is 9 - $124C; Natsuki's bubble changes as it runs down
local function count(n) return { after(9, 60), function() w8(0x124C, 8 - n) end } end
scene("continue", go(9), after(9, 90))
scene("continue_hurry", go(9), at(0x124C, 5), 30, { count(4) })
scene("continue_last", go(9), at(0x124C, 8), 30, { count(1) })
scene("game_over", go(9), both(mode(9), at(0x1217, 8)), 60, { count(0) })

-- EDIT: one move list per character (11 with the extra ones unlocked). Pressing Right loads the next character.
for c = 0, 10 do
  scene(("edit_%02d"):format(c), go(11, { [0x1259] = 1 }), later(90), 1, {
    { after(11, 90), function() w8(0x125D, (c + 10) % 11); L.press("right", 6) end },
    { both(later(60), at(0x125D, c)), press("down") }, { later(30), press("a") }, { later(60), press("left") } })
end

-- Cutscenes, "CLASH n" cards (they need the font a cutscene loads), conversations, staff rolls
for i = 0, 25 do
  if i ~= 9 and i ~= 10 then  -- 11 has no text
    scene(("cut_%02d"):format(i), go(8, { [0x1214] = i }), i == 11 and after(8, 300) or both(mode(8), text16(1)), 20)
  end
end
for i = 0, 8 do  -- one card per story cutscene
  scene(("card_%02d"):format(i), go(8, { [0x1214] = 0 }), both(after(14, 100), at(0x1214, i)), 20,
    { { after(8, 10), go(14, { [0x1214] = i }) } })
end
for i = 0, 9 do scene(("talk_%02d"):format(i), go(6, { [0x1580] = i, [0x1581] = 0 }), both(mode(6), text8(1)), 10) end
scene("staff_roll_a", go(6, { [0x1580] = 0x80 }), after(6, 600))
scene("staff_roll_b", go(6, { [0x1580] = 0x81 }), after(6, 330))  -- "this is not the true last scene" (English)

-- Fights. Story takes both fighters and the stage from the clash number ($0F5A); VS takes them from RAM.
local function versus(p1, p2, extra)
  local b = { [0x0F5B] = 0, [0x090F] = 0, [0x0A0F] = 1, [0x0912] = p1, [0x0A12] = p2, [0x0F59] = 0 }
  for a, v in pairs(extra or {}) do b[a] = v end
  return go(1, b)
end
local fighting = both(mode(1), at(FIGHT, 0))
local OUT_COLD, FULL, HURT = 0xFFFF, 0x0100, 0x0080
-- A knockout counts only for a fighter flagged as just hit ($0911/$0A11 bit 1)
local function hp(h1, h2) return { fighting, function()
  w16(HP1, h1); w16(HP2, h2)
  if h1 == OUT_COLD then w8(0x0911, r8(0x0911) | 2) end
  if h2 == OUT_COLD then w8(0x0A11, r8(0x0A11) | 2) end
end } end
local function time_up(h1, h2) return { fighting, function() w16(HP1, h1); w16(HP2, h2); w8(0x0F63, 0); w8(0x0F64, 1) end } end
for i = 0, 9 do scene(("clash_%02d"):format(i), go(1, { [0x0F5B] = 1, [0x0F5A] = i }), fighting, 60) end
-- Round call: the round number is read when the lettering starts (fight state 6)
for i = 0, 3 do
  scene("round_" .. i, versus(0, 1), both(mode(1), at(FIGHT, 6)), 30, { { both(mode(1), at(FIGHT, 4)), function() w8(ROUND, i) end } })
end
scene("round_begin", versus(0, 1), both(mode(1), at(FIGHT, 6)), 100)
-- Result call: "name wins", "name loses", draw; a winner with full life adds the "crushing" line
local function letters(state, l) return both(mode(1), both(at(FIGHT, state), at(LETTERS, l))) end
local result = letters(7, 2)
for c = 0, 11 do scene(("win_%02d"):format(c), versus(c, 0), result, 60, { hp(HURT, OUT_COLD) }) end
scene("win_perfect", versus(0, 1), letters(7, 6), 60, { hp(FULL, OUT_COLD) })
scene("win_bonus", versus(0, 1), letters(8, 10), 90, { hp(HURT, OUT_COLD) })
scene("lose", versus(0, 1), result, 60, { hp(OUT_COLD, HURT) })
scene("draw", versus(0, 1), result, 60, { hp(OUT_COLD, OUT_COLD) })
scene("draw_time", versus(0, 1), result, 60, { time_up(HURT, HURT) })
-- HYAKU: the opening call, the count after a win (the counter is one lower before it), the end of a run
local function hyaku(wins) return versus(0, 0, { [0x0F5B] = 2, [WINS100] = wins, [0x095F] = 0, [0x0960] = 1, [0x0963] = 0, [0x0964] = 1 }) end
scene("hyaku_ready", hyaku(0), both(mode(1), at(FIGHT, 12)), 60)
scene("hyaku_begin", hyaku(0), both(mode(1), at(FIGHT, 12)), 150)
for _, n in ipairs({ 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 20, 99, 100 }) do
  scene(("hyaku_%02d"):format(n), hyaku(n - 1), letters(13, 3), 60, { hp(HURT, OUT_COLD) })
end
scene("hyaku_password", hyaku(9), both(mode(1), at(FIGHT, 17)), 60, { hp(HURT, OUT_COLD) })  -- every tenth win
scene("hyaku_lose", hyaku(5), letters(13, 7), 60, { hp(OUT_COLD, HURT) })

-- TRAP: on the ORIGINAL ROM, fail if anything reads the free space the build writes to (tools/insert.py FREE, asm/text.asm)
if TRAP then
  for _, r in ipairs({ { 0x02DB00, 0x02DBFF }, { 0x034B00, 0x034BFF }, { 0x220D44, 0x22FFFF }, { 0x263AA0, 0x27FFFF } }) do
    emu.addMemoryCallback(L.safe(function(a, v)
      L.fail(("TRAP: read of free space at %06X = %02X, pc %06X"):format(a, v, L.pc()))
    end), emu.callbackType.read, r[1], r[2], emu.cpuType.snes, emu.memType.snesPrgRom)
  end
end

-- No SCENE: only the cheats (a normal boot)
local s = SCENE and SCENE ~= "" and (S[SCENE] or error("warp.lua: no scene " .. tostring(SCENE)))
local step, reached, last, seen = 0, nil, nil, {}
L.on_frame(function(n)
  if running then
    if inMode ~= r16(MODE) then inMode, since = r16(MODE), 0 end
    since = since + 1
  end
  running = false
  if TRACE then
    for _, a in ipairs({ MODE, FIGHT, LETTERS, ROUND, WINS100, 0x1214, 0x1217, 0x1219, 0x122C, 0x125D, 0x15B8 }) do
      if seen[a] ~= r8(a) then seen[a] = r8(a); L.log(("f%d $%04X=%02X typed %d/%d"):format(n, a, seen[a], typed16, typed8)) end
    end
  end
  if inMode == 1 and r8(FIGHT) == 0 then
    local function cap(a) if r16(a) > 1 and r16(a) < 0x8000 then w16(a, 1) end end
    if GOD and (r16(HP1) < 0x60 or r16(HP1) >= 0x8000) then w16(HP1, 0x60) end
    if WEAK then cap(HP2) end
    if LOSE then cap(HP1) end
    if WINS and r8(WINS100) < WINS then w8(WINS100, WINS) end
  end
  if not s then return end
  if step == 0 then
    if inMode == 3 then s.enter(); step, inMode, typed16, typed8 = 1, nil, 0, 0; L.log("WARP " .. SCENE .. " frame " .. n) end
    return
  end
  sinceStep = sinceStep + 1
  local todo = s.steps[step]
  if todo then
    if todo[1]() then todo[2](); step, sinceStep = step + 1, 0 end
    return
  end
  if not reached and s.goal() then reached = n end
  if SCENE_FLAG and reached then
    local ok = r8(SCENE_FLAG & 0x1FFFF) == SCENE_VAL
    if ok ~= last then L.log((ok and "SCENE_OK " or "SCENE_FAIL ") .. SCENE .. " frame " .. n); last = ok end
  end
  if reached and n >= reached + s.hold and not STAY then L.stop() end
end)
