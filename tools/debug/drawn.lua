-- Log every strip, description and label the game draws, for tools/cover.py (docs/debug.md). warp.lua loads it when emu.py
-- runs with --debugger. Lines: DRAW <frame> <id> <x> <y>  and  TEXT <hex address of build/strings.tsv>.
-- view: { group = {first, last}, .. } replaces what the game draws by the next number of the group each time, so one
-- list shows them all.
return function(G, view)
  local STRIPS, BUFFER, STAGES = 0x801CF190, 0x801CBC14, 0x8000  -- pointers to file 829 and to the menus' buffer
  -- group: offset in file 829, end, bytes per row (tools/strips.py)
  local GROUPS = { stat = { 0x6E0, 0xCE0, 8 }, user = { 0xCE0, 0x13A0, 9 }, spell = { 0x13A0, 0x4FA0, 15 },
    name_wa = { 0x4FA0, 0x55D0, 11 }, name = { 0x55D0, 0x6890, 10 }, unit = { 0x6950, 0xAAF0, 14 },
    status = { 0xAAF0, 0xADF0, 4 }, item = { 0xADF0, 0x14C60, 15 } }
  local FILES = { itemdesc = { 830, 1007 }, spelldesc = { 1008, 1073 }, unitdesc = { 1074, 1147 } }
  local next_, desc = {}, nil
  local function gpr() return PCSX.getRegisters().GPR.n end
  local function u(v) return tonumber(v) % 2 ^ 32 end

  -- the number to draw instead of n
  local function swap(group, n)
    local range = view and view[group]
    if not range or G.on_the_way then return n end  -- on_the_way: the buttons to the list are still being pressed
    local k = next_[group] or range[1]
    if k > range[2] then return n end
    next_[group] = k + 1
    return k
  end
  local function drawn(address, id, x, y)
    L.log(string.format("DRAW %d %s %d %d", L.frame, id, x * 8, y * 8))
    L.log(string.format("TEXT %x", address))
  end

  L.on_exec(0x80187DE4, function()  -- load file a0 to a1
    local r = gpr()
    local f = u(r.a0) % 65536
    for group, range in pairs(FILES) do
      if f >= range[1] and f <= range[2] then
        local n = swap(group, f - range[1])
        r.a0 = range[1] + n
        desc = { group .. ":" .. n, 0x200000 + range[1] + n }
      end
    end
  end)
  L.on_exec(0x80187D84, function()  -- every load of a file, a0
    L.log(string.format("TEXT %x", 0x200000 + u(gpr().a0) % 65536))
  end)
  L.on_exec(0x801AD230, function()  -- x, y in tiles, width, height; the picture's address is on the stack
    local r = gpr()
    local x, y, at = u(r.a0) % 65536, u(r.a1) % 65536, u(r.sp) + 0x10
    local from, base, buffer = G.r32(at), G.r32(STRIPS), G.r32(BUFFER)
    if from == buffer + 0x2000 and u(r.a2) % 65536 == 36 and desc then return drawn(desc[2], desc[1], x, y) end
    local stage = (from - buffer - STAGES) / 0x130
    if u(r.a2) % 65536 == 19 and stage >= 0 and stage < 75 then
      local n = swap("stage", stage)
      G.w32(at, buffer + STAGES + n * 0x130)
      return drawn(0x300000 + n, "stage:" .. n, x, y)
    end
    for group, g in pairs(GROUPS) do
      if from >= base + g[1] and from < base + g[2] then
        local size = g[3] * 16
        local n = swap(group, (from - base - g[1]) / size)
        G.w32(at, base + g[1] + n * size)
        return drawn(0x100000 + g[1] + n * size, group .. ":" .. n, x, y)
      end
    end
  end)
  for address, sheet in pairs({ [0x801AC900] = "menu", [0x801B5458] = "card" }) do  -- label a0 of sheet 827 or 1201
    L.on_exec(address, function()
      local r = gpr()
      local n = u(r.a0) % 65536
      drawn((sheet == "menu" and 0x400000 or 0x500000) + n, sheet .. ":" .. n, u(r.a1) % 65536, u(r.a2) % 65536)
    end)
  end

  -- true once every number of the view was drawn
  return function()
    for group, range in pairs(view or {}) do
      if (next_[group] or range[1]) <= range[2] then return false end
    end
    return true
  end
end
