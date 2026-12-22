-- Dump WRAM and PPU memory at frame DUMP_AT (count starts at the loaded state). Files: <--out>/d.ram.bin, d.vram.bin...
L.on_frame(function(n)
  if n == (DUMP_AT or 5) then L.dump_ram("d.ram.bin"); L.dump_ppu("d") end
end)
