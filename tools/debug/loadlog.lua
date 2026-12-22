-- Log every file load: FUN_80187a64(dest, start sector, sectors). Run with --debugger.
L.on_exec(0x80187a64, function()
  local r = PCSX.getRegisters().GPR.n
  L.log(string.format("load ra=%08x dest=%08x sec=%05x n=%d", tonumber(r.ra), tonumber(r.a0),
    bit.band(tonumber(r.a1), 0x1ffff), bit.band(tonumber(r.a2), 0xffff)))
end)
