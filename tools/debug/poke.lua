-- Switch the game to a mode: at frame POKE_AT write POKES ({addr, byte} pairs), then MODE to the next-mode word $08D4.
--   --var MODE=8 --var "POKES={{0x1214,3}}"
-- Modes and scene ids: docs/re/modes.md
local mem = emu.memType.snesWorkRam
L.on_frame(function(n)
  if n ~= (POKE_AT or 5) then return end
  for _, p in ipairs(POKES or {}) do emu.write(p[1], p[2], mem) end
  emu.write(0x08D4, MODE & 0xFF, mem)
  emu.write(0x08D5, MODE >> 8, mem)
end)
