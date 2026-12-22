-- Fight cheat for playtest sessions (docs/playtester-brief.md): the party stays at full HP and MP, enemies fall in one hit.
--   play.py SESSION --rom build/farland-saga_en.cue --state S --script tools/debug/cheat.lua [--var ARM=1] [--var AL=1] [--var VOICE=1] [--var UNITLOG=1]
-- Addresses: docs/re/events.md. Units are 0x7C bytes, 10 for the party, then the others.
local GP, UNITS, SIZE = 0x801CBAC8, 0x801EB310, 0x7C
local mem = PCSX.getMemPtr()
local function r16(a) a = a % 0x200000; return mem[a] + mem[a + 1] * 256 end
local function w16(a, v) a = a % 0x200000; mem[a] = v % 256; mem[a + 1] = math.floor(v / 256) end

-- A call whose first press is select: the strongest enemy steps next to the lead, the others leave the map.
-- Units with AI 7 or no HP are people and things of the story and stay.
local clear = ROUTE_STEPS and ROUTE_STEPS[1] and ROUTE_STEPS[1][2] == "select"
local function clear_map()
  local boss
  for i = 10, 49 do
    local a = UNITS + i * SIZE
    if r16(a) ~= 0 and r16(a + 0x24) > 0 and r16(a + 0x12) ~= 7 then
      if not boss or r16(a + 0x24) > r16(boss + 0x24) then a, boss = boss, a end
      if a then w16(a, 0) end
    end
  end
  if not boss then return L.log("CLEAR no enemy on the map") end
  -- it trades cells with the member nearest to the lead: both cells are ones a unit can stand on
  local lead = UNITS + (AL and 1 or 0) * SIZE  -- some bosses fall to Al only (chapters 14 and 16)
  local x, y, near, best = r16(lead + 8), r16(lead + 0xC), nil, 999
  for i = 0, 9 do
    local a = UNITS + i * SIZE
    local d = math.abs(r16(a + 8) - x) + math.abs(r16(a + 0xC) - y)
    if r16(a) ~= 0 and r16(a + 0x26) > 0 and d > 0 and d < best then near, best = a, d end
  end
  local bx, by = r16(boss + 8), r16(boss + 0xC)
  if near and best <= 6 then
    w16(boss + 8, r16(near + 8)); w16(boss + 0xC, r16(near + 0xC)); w16(near + 8, bx); w16(near + 0xC, by)
  else
    w16(boss + 8, x); w16(boss + 0xC, y + 2)
  end
  local dx, dy = r16(boss + 8) - x, r16(boss + 0xC) - y
  L.log(string.format("CLEAR the last enemy stands %s %d, %s %d from %s (its picture moves later)",
                      dx < 0 and "left" or "right", math.abs(dx), dy < 0 and "up" or "down", math.abs(dy), AL and "Al" or "Karin"))
end

L.on_frame(function(n)
  if not VOICE then w16(GP + 0x1F4, 1) end  -- voices off: a page shows whole at once
  if clear and r16(GP + 0xE) == 1 and r16(GP + 0x3FE) == 0 then clear = false; clear_map() end
  if UNITLOG and n % 60 == 1 then
    for i = 0, 49 do
      local a, t = UNITS + i * SIZE, {}
      for o = 0, SIZE - 2, 2 do t[#t + 1] = string.format("%x", r16(a + o)) end
      if r16(a) ~= 0 then L.log("UNIT " .. i .. " " .. table.concat(t, " ")) end
    end
  end
  if ARM then  -- a warped late party has no weapons: one for each member (unit id) who has none
    for i = 0, 9 do
      local a = UNITS + i * SIZE
      local weapon = ({ 30, 10, 30, 21, 40, 38, 30 })[r16(a)]  -- staff, sword, staff, knuckles, pike, whip, staff
      if weapon and r16(a + 0x14) == 0 then w16(a + 0x14, weapon) end
    end
  end
  if r16(GP + 0xE) ~= 1 then return end  -- only while units move: a fight's own write-back is left alone
  for i = 0, 9 do
    local a = UNITS + i * SIZE
    if r16(a) ~= 0 and r16(a + 0x26) > 0 then w16(a + 0x26, r16(a + 0x24)); w16(a + 0x2A, r16(a + 0x28)) end
  end
  for i = 10, 49 do
    local a = UNITS + i * SIZE
    if r16(a) ~= 0 and r16(a + 0x26) > 1 then w16(a + 0x26, 1) end
  end
end)
