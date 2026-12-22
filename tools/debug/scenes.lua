-- Scene list for warp.lua. A scene is { words = event script to run, want = check of game RAM that proves it,
--   arm = place from which `route` (button presses) starts, hold = frames want must last, auto = confirm text boxes }.
-- Op numbers: tools/events.py. Files 1206-1213 etc.: docs/re/graphics.md.
return function(G)
  local S = {}
  local END = 0xFFFF
  -- party: a placement file that holds the party of about that chapter (op 0B adds the members that are missing)
  local PARTY = { [0] = 14, 1, 2, 3, 4, 5, 6, 7, 27, 8, 8, 8, 8, 13, 57, 57, 36, 36 }

  local function cat(...)
    local out = {}
    for _, t in ipairs({ ... }) do for _, w in ipairs(t) do out[#out + 1] = w end end
    return out
  end
  -- black screen, a map loaded, the party there, story variable 0 (chapter) set, money for the shops
  local function setup(chapter, day)
    return { 0x33, 0x03, 0, 0x23, 0x0A, 8, 0x0B, PARTY[chapter], 0x29, 0, day or chapter, 0x00, 0x06, 0,
             0x00, 0x0A, chapter < 6 and 1 or chapter < 15 and 2 or 3, 0x00, 0x22, 1 }
  end
  -- ops that announce something (sub 2C money, 16 item, ..) wait for a button: LIT turns the screen back on first
  local LIT = { 0x02, 0, 0x09 }

  -- story variable an event tests on entry: without it the event goes back to town
  local NEEDS = { ["12_43"] = { 0x29, 2, 1 } }
  local function event(chapter, number, as)  -- as: whose party and day an event shared by all chapters (0:n) gets
    local day = number == 0 and chapter > 1 and chapter - 1 or nil  -- the opening events 2:0 to 17:0 add 1 to the day
    return cat(setup(as or chapter, day),NEEDS[chapter .. "_" .. number] or {}, { 0x3C, chapter, number, END })
  end
  local function in_event(chapter) return function() return G.chapter() == chapter and G.message() ~= nil end end
  local function player_turn() return G.mode() == 1 and G.map_state() == 0 end
  local function script_op(op, sub)  -- the interpreter is busy inside this op of ours (it stands behind it)
    return function()
      if G.mode() ~= 4 then return false end
      local pc = G.r16(G.GP + 0x1DE)
      for i = pc - 1, pc - 4, -1 do
        if G.word(i) == op and (not sub or G.word(i + 1) == sub) then return true end
      end
      return false
    end
  end

  -- chapters, from their first event past the day card to its first line, or to the town where it opens there
  S.ch0 = { words = { 0x3C, 0, 0, END }, want = in_event(0), skip_screens = true }
  for c = 1, 17 do
    S["ch" .. c] = { words = event(c, 0), auto = true, stop_at = in_event(c),
                     want = function() return in_event(c)() or G.mode() == 9 and G.r16(G.VARS) == c end }
  end

  -- every battle, at the player's first turn. The condition card must have been shown on the way.
  local function battle(c, e, route, want, hold)
    local card, at
    return { words = event(c, e), auto = true, hold = hold or 60,
             each = function(n) card = card or G.card() end,
             arm = function() return card and player_turn() end,
             route = cat({ { 90, "-" } }, route or {}), want = want or player_turn }
  end
  local BATTLES = { { 1, 6 }, { 2, 65 }, { 3, 6 }, { 3, 77 }, { 3, 78 }, { 4, 100 }, { 5, 6 }, { 5, 43 }, { 5, 48 },
    { 6, 95 }, { 7, 6 }, { 7, 114 }, { 8, 0 }, { 9, 6 }, { 10, 6 }, { 11, 6 }, { 12, 43 }, { 12, 138 }, { 13, 151 },
    { 14, 0 }, { 15, 0 }, { 15, 156 }, { 15, 158 }, { 15, 159 }, { 15, 160 }, { 15, 161 }, { 15, 162 }, { 16, 0 },
    { 17, 6 }, { 17, 43 }, { 17, 177 }, { 17, 179 } }
  for _, b in ipairs(BATTLES) do S["battle_" .. b[1] .. "_" .. b[2]] = battle(b[1], b[2]) end

  -- Menus, opened with real button presses from a late battle (7 members, spells). Proof: the file of the window's
  -- picture was read after the route began.
  local function window(file)  -- true once the file was read after arming
    return function() return G.files[file] and G.armed and G.files[file] >= G.armed end
  end
  local function keys(list)  -- "cross-down3-circle-wait5": presses 4 frames long with a pause for the menu; wait: seconds
    local out = {}
    for k, times in list:gmatch("(%a+)(%d*)") do
      for _ = 1, tonumber(times) or 1 do
        if k == "wait" then out[#out + 1] = { 60, "-" } else out[#out + 1] = { 4, k }; out[#out + 1] = { 40, "-" } end
      end
    end
    return out
  end
  -- every consumable, and four pieces of equipment for each member
  local CONSUMABLES = { 1, 2, 3, 4, 5, 6, 7, 8, 9, 155, 156, 161, 162, 163, 164 }
  local function supply()
    for i, id in ipairs(CONSUMABLES) do
      G.w16(0x801E7F18 + (i - 1) * 4, id); G.w16(0x801E7F1A + (i - 1) * 4, 99)
    end
    for a = G.UNITS, G.UNITS + 0x7C * 9, 0x7C do
      if G.r16(a) ~= 0 then for i, id in ipairs({ 48, 93, 168, 169 }) do G.w16(a + 0x1A + i * 2, id) end end
    end
  end
  local function menu(route, want)
    local s = battle(13, 151, keys(route), want)
    s.on_arm = supply
    return s
  end
  -- the lead has an enemy with 1 HP on the next cell and needs 1 more point for a level
  local function fight(route, want)
    local s = menu(route, want)
    s.on_arm = function()
      supply()
      local lead, foe = G.UNITS, G.UNITS + 0x7C * 10
      G.w16(foe + 8, G.r16(lead + 8)); G.w16(foe + 0xC, G.r16(lead + 0xC) + 2)
      G.w16(foe + 0x26, 1); G.w16(lead + 0x2C, G.r16(lead + 4) * 100 - 1); G.w16(lead + 0x2A, G.r16(lead + 0x28))
    end
    return s
  end
  local function shop(ids, route)
    local list, open = { 0x31 }, script_op(0x31)
    for id in ids:gmatch("%d+") do list[#list + 1] = tonumber(id) end
    return { words = cat(setup(8), LIT, list, { 0, END }), arm = open, on_arm = supply,
             route = cat({ { 90, "-" } }, keys(route or "")), want = open, hold = 60 }
  end
  -- a town's menu (mode 9); 0:3 to 0:6 are the events that open it, each with its own picture
  local function town(number, route, want)
    local places = {}  -- all 15 places open; the label of the chosen one stands at the bottom
    for i = 0, 14 do places = cat(places, { 0x00, 0x04, i, 1 }) end
    return { words = cat(places, event(0, number, 8)), arm = function() return G.mode() == 9 end, on_arm = supply,
             route = cat({ { 120, "-" } }, keys(route or "")), want = want or function() return G.mode() == 9 end }
  end
  -- title screen, before any game is started
  local function title(route, want)
    return { arm = function() return G.frame > 900 end, route = keys(route),
             want = want or function() return G.chapter() == 0xFFFF end }
  end

  -- what proves a screen that reads no file of its own
  local function mode(m) return function() return G.mode() == m end end
  local function state(m) return function() return G.mode() == 1 and G.map_state() == m end end
  local function commands() local x, y = G.window(); return x == 28 and y == 2 end  -- the list of commands is open

  -- the longest names (item id = strip + 1) and the largest numbers everywhere
  local WIDE = { 68, 34, 164, 121, 127, 129 }
  local function stress()
    supply()
    for i = 0, 19 do
      G.w16(0x801E7F18 + i * 4, WIDE[i + 1] or i + 1); G.w16(0x801E7F1A + i * 4, 9999)
    end
    for a = G.UNITS, G.UNITS + 0x7C * 9, 0x7C do
      if G.r16(a) ~= 0 then
        G.w16(a + 4, 99); G.w16(a + 0x2C, 9999)
        for o = 0x24, 0x2A, 2 do G.w16(a + o, 999) end
        for i = 0, 3 do G.w16(a + 0x1C + i * 2, WIDE[i + 1]) end
      end
    end
    G.w32(0x801CBEE4, 999999)
  end
  local STRESS = { units = 1, units_stats = 1, units_equipment_entry = 1, units_items = 1, unit = 1, skills = 1, items = 1,
                   stats = 1, equipment = 1, equipment_entry = 1, equipment_give = 1, equipment_info = 1 }

  local UNITS, SAVED = "cross-down-circle", "cross-down3-circle-wait3-circle-wait6-circle-wait2"
  for name, m in pairs({
    -- the map's command list and what it opens
    field = { "cross", commands }, end_turn = { "cross-circle", window(1208) }, condition = { "cross-down2-circle", window(813) },
    options = { "cross-down4-circle", window(1187) },
    save = { "cross-down3-circle-wait3", window(1202) }, saved = { "cross-down3-circle-wait3-circle-wait6", window(1202) },
    load = { SAVED .. "-cross-wait1-down4-circle-wait3", window(1202) },  -- greyed out until the card holds a save
    -- the unit list and its four pages, down to one entry
    units = { UNITS, window(1183) }, units_stats = { UNITS .. "-circle", window(1170) },
    units_equipment = { UNITS .. "-right-circle", window(1177) },
    units_equipment_entry = { UNITS .. "-right-circle-circle", window(1176) },
    units_skills = { UNITS .. "-right2-circle", window(1179) }, units_items = { UNITS .. "-right3-circle", window(1180) },
    -- one unit's commands
    unit = { "circle", commands }, move = { "circle-circle", state(1) }, direction = { "circle-circle-circle", state(2) },
    skills = { "circle-down-circle", window(1179) }, skill_target = { "circle-down-circle-circle", state(3) },
    items = { "circle-down2-circle", window(1180) }, items_last = { "circle-down2-circle-down14", window(1180) },
    item_target = { "circle-down2-circle-circle", state(4) }, stats = { "circle-down3-circle", window(1170) },
    equipment = { "circle-down4-circle", window(1177) }, equipment_entry = { "circle-down4-circle-circle", window(1176) },
    equipment_give = { "circle-down4-circle-circle-circle", window(1173) },
    equipment_info = { "circle-down4-circle-circle-down-circle", window(1174) },
  }) do
    S["menu_" .. name] = menu(m[1], m[2])
    if STRESS[name] then
      S["stress_" .. name] = menu(m[1], m[2])
      S["stress_" .. name].on_arm = stress
    end
  end

  local CAST = "circle-down-circle-circle-down2-circle"
  S.fight_confirm = fight(CAST, window(1198))
  S.fight_cast = fight(CAST .. "-left-circle", mode(3))
  S.fight_cast.hold = 20
  S.fight_level_up = fight(CAST .. "-left-circle-wait8", state(5))
  -- the same with a level that brings a new spell: 0x801EABD8 has 0x16 bytes a spell, level first, who learns it at +0x14
  S.fight_learn = fight(CAST .. "-left-circle-wait8-circle-wait2", window(1197))
  local ready = S.fight_learn.on_arm
  S.fight_learn.on_arm = function()
    ready()
    for i = 0, 0x53 do
      local a = 0x801EABD8 + i * 0x16
      local level = G.r16(a)
      if level > 1 and G.r16(a + 0x14) % 2 == 1 then
        G.w16(G.UNITS + 4, level - 1); G.w16(G.UNITS + 0x2C, (level - 1) * 100 - 1)
        return
      end
    end
  end
  -- the two pages about an enemy
  S.enemy_info = fight("down2-square-wait1", window(1172))
  S.enemy_text = fight("down2-square-wait1-left-circle-wait1", window(1171))
  S.enemy_hover = fight("down2-wait1", state(0))
  S.fight_enemy = menu("cross-circle-left-circle", mode(2))
  S.fight_enemy.hold = 5

  for i = 3, 6 do S["town_" .. i] = town(i) end
  for name, m in pairs({ harbour = { "right7" }, commands = { "cross", commands }, units = { "cross-down-circle", window(1183) },
                         save = { "cross-down2-circle-wait2", window(1202) }, options = { "cross-down3-circle", window(1187) } }) do
    S["town_" .. name] = town(4, m[1], m[2])
  end

  local GOODS, ARMS = "1_2_3_4_5_6_7_8_161", "17_18_27_28_36_47_48_55_68_92"
  S.shop_goods = shop(GOODS)
  S.shop_goods_entry = shop(GOODS, "circle")
  S.shop_goods_amount = shop(GOODS, "circle-circle", window(1178))
  S.shop_arms = shop(ARMS)
  S.shop_arms_info = shop(ARMS, "down-circle-circle", window(1174))
  S.shop_arms_effects = shop("26_29", "down-circle-circle", window(1174))  -- the items with the most effects
  S.shop_arms_effects_2 = shop("29_26", "down-circle-circle", window(1174))
  S.shop_arms_buyer = shop(ARMS, "circle-circle", window(1184))
  S.shop_units = shop(ARMS, "down2-circle", window(1183))
  S.shop_sell_goods = shop(ARMS, "down2-circle-right3-circle-circle", window(1181))
  S.shop_sell_arms = shop(ARMS, "down2-circle-right-circle-circle", window(1176))

  for name, route in pairs({ sell_goods = "down2-circle-right3-circle-circle", sell_arms = "down2-circle-right-circle-circle",
                             buyer = "circle-circle", info = "down-circle-circle" }) do
    S["stress_shop_" .. name] = shop("68_34_121_127_129", route)
    S["stress_shop_" .. name].on_arm = stress
  end

  S.title = title("wait1")
  S.title_menu = title("start-wait1", window(1206))
  S.title_load = title("start-circle-wait3", window(1202))

  S.item_got = { words = cat(setup(8), LIT, { 0x00, 0x25, 1, 48, END }), hold = 60,
                 want = function() return G.files[1192] end }

  -- boxes that scripts open: questions, money, money with experience to share out, an item for a full bag
  local function box(ops, file)
    return { words = cat(setup(8), LIT, ops, { END }), hold = 60, want = function() return G.files[file] end }
  end
  for n, file in pairs({ [0] = 1208, 1205, 1195, 1209, 1203, 1204, [7] = 1199 }) do S["ask_" .. n] = box({ 0x00, 0x08, n }, file) end
  S.money = box({ 0x00, 0x2C, 500 }, 1193)
  S.reward = box({ 0x00, 0x09, 500, 300 }, 1200)
  S.experience = box({ 0x00, 0x09, 0, 300 }, 1190)
  S.bag_full = box({ 0x00, 0x25, 1, 1 }, 1189)
  S.bag_full.each = function()
    for i = 0, 19 do G.w16(0x801E7F18 + i * 4, 1); G.w16(0x801E7F1A + i * 4, 9999) end
  end
  S.boot = { want = function() return G.frame > 1000 end }  -- the makers' logos before the title

  -- goals of the battles, day cards, still pictures, animated pictures
  local function after(c, op, n) return { words = cat(setup(8), LIT, { op, n, END }), want = c } end
  for n = 1, 16 do
    S["goal_" .. n] = after(function() return G.card() == n end, 0x3E, n)
  end
  local STAGE = { 1, 5, 12, 13, 17, 20, 28, 31, 33, 37, 42, 45, 47, 51, 57, 60, 66, 68 }  -- the card goes by the stage
  for n = 1, 18 do
    S["day_" .. n] = { words = cat(setup(8), LIT, { 0x3B, STAGE[n], n, 0x42, 9000, END }), hold = 60,
                       want = function() return G.files[1150 + n] end }
  end
  for n = 0, 22 do
    S["picture_" .. n] = { words = cat(setup(8), { 0x32, n, 8, 0x09, 0x42, 9000, END }), want = script_op(0x42), hold = 20 }
  end
  for _, n in ipairs({ 23, 24, 26, 27, 29, 30, 31, 33 }) do
    S["screen_" .. n] = after(mode(8), 0x34, n)
    S["screen_" .. n].hold = 250
  end

  -- the attract mode with its profile cards, up to a while after the last one
  S.attract = after(function() return G.files[286] end, 0x34, 0)
  S.attract.hold = 1500

  -- the last event from its last battle on, the poem after it, and the staff roll
  S.ending = { words = event(17, 181), auto = true, want = function() return G.message() == 17219 end, hold = 5,
               stop_at = function() return G.message() == 17219 end }
  S.poem = after(mode(8), 0x34, 32)
  S.poem.hold = 660
  S.credits = after(mode(8), 0x34, 32)
  S.credits.hold = 4000

  -- Strip viewer (drawn.lua, needs --debugger): the texts a..b of a group instead of the ones the screen shows
  local VIEWS = {
    itemdesc = { "circle-down2-circle", { "down", "up" } }, item = { "circle-down2-circle", { "down", "up" } },
    spelldesc = { "circle-down-circle", { "down", "up" } }, spell = { "circle-down-circle", { "down", "up" } },
    unitdesc = { "down2-wait1", { "square", "left", "circle", "cross" } },
    unit = { "down2-wait1", { "up", "down" } }, name = { UNITS .. "-circle", { "cross", "circle" } },
    status = { UNITS .. "-circle", { "cross", "circle" } },
    stage = { SAVED .. "-cross-wait1-down4-circle-wait3", { "down", "up" } },
    user = { "circle-down4-circle-circle-down-circle", { "cross", "circle" } },
    name_wa = { CAST .. "-left-circle-wait8", {} },
  }
  local function view(group, a, b)
    local v = VIEWS[group]
    local s = fight(v[1])
    s.view, s.pages = { [group] = { a, b } }, #v[2] > 0 and v[2] or nil
    s.want = function() return not s.pages and G.all_viewed() end
    if group == "stage" then  -- one save on the card: copy it to all seven rows, with the longest numbers
      local each = s.each
      s.each = function(n)
        each(n)
        if G.on_the_way then return end
        local slots = G.r32(0x801CBF2C)
        for i = 0, 6 do
          for k = 0, 7 do G.w8(slots + i * 8 + k, G.r8(slots + k)) end
          G.w8(slots + i * 8 + 1, i + 1); G.w8(slots + i * 8 + 2, 75); G.w16(slots + i * 8 + 6, 99 * 60 + 59)
        end
        G.w16(G.GP + 0x434, 7)
      end
    end
    return s
  end

  -- Walks: from an open screen press the keys in turn, `count` times in all, with a shot before each press
  local function walk(s, keys_, count)
    local at, page = 0, 0
    local want, each = s.want, s.each
    s.each = function(n)
      if each then each(n) end
      if page > count or not G.armed or not L.route_done() or n < at then return end
      if page == 0 and not want() then return end
      if page > 0 then L.shot(string.format("v%04d.png", page)) end
      page, at = page + 1, n + 40
      if page <= count then L.press(keys_[(page - 1) % #keys_ + 1], 4) end
    end
    s.want = function() return page > count end
    return s
  end
  for name, w in pairs({
    field = { "cross", commands, { "down" }, 7 }, unit = { "circle", commands, { "down" }, 6 },
    units = { UNITS, window(1183), { "right" }, 5 }, condition = { "cross-down2-circle", window(813), { "circle" }, 1 },
    options = { "cross-down4-circle", window(1187), { "right", "left", "down" }, 30 },
    equipment = { "circle-down4-circle-circle", window(1176), { "down" }, 5 },
    stats = { "circle-down3-circle", window(1170), { "right" }, 2 },
    end_turn = { "cross-circle", window(1208), { "left", "right" }, 2 },
  }) do S["walk_" .. name] = walk(menu(w[1], w[2]), w[3], w[4]) end
  S.walk_shop = walk(shop(ARMS), { "down" }, 4)
  S.walk_shop_buy = walk(shop(GOODS, "circle"), { "down" }, 9)
  S.walk_shop_amount = walk(shop(GOODS, "circle-circle", window(1178)), { "right", "up", "down", "left" }, 8)
  S.walk_shop_units = walk(shop(ARMS, "down2-circle", window(1183)), { "right" }, 5)
  S.walk_shop_sell = walk(shop(ARMS, "down2-circle-right3-circle-circle", window(1181)), { "up", "right", "right" }, 6)
  S.walk_shop_buyer = walk(shop(ARMS, "circle-circle", window(1184)), { "right" }, 8)
  S.walk_town = walk(town(4), { "right" }, 15)
  S.walk_town_menu = walk(town(4, "cross", commands), { "down" }, 5)
  S.walk_enemy = walk(fight("down2-square-wait1", window(1172)), { "left", "right" }, 2)
  S.walk_confirm = walk(fight(CAST, window(1198)), { "left", "right" }, 2)

  -- Messages about the memory card (labels a..b of file 1201): the load screen draws the lines about a save again
  -- whenever the cursor moves; each time the next label stands there instead, the rest goes below the screen.
  local function card(a, b)
    local s = view("stage", 0, 0)
    local n, last = a - 1, 0
    local function gpr() return PCSX.getRegisters().GPR.n end
    L.on_exec(0x801B5458, function()
      local r = gpr()
      if G.on_the_way or tonumber(r.a2) % 65536 < 20 then return end
      if L.frame - last > 10 and n < b then n, last = n + 1, L.frame; r.a0, r.a1, r.a2 = n, 5, 21 else r.a0 = 60 end
    end)
    L.on_exec(0x801AD230, function()
      local r = gpr()
      if not G.on_the_way and tonumber(r.a1) % 65536 >= 20 then r.a1 = 30 end
    end)
    local ready, each = false, s.each
    s.each = function(f)
      if not ready then ready = true; G.all_viewed = function() return n >= b end end
      each(f)
    end
    return s
  end

  -- Menu labels a..b of files 827 and 828, one at a time in the corner of the screen, for those no scene here shows in
  -- their place (greyed-out rows, the turn's number)
  local function labels(a, b)
    local s, n, last = menu("circle", commands), a - 1, 0
    s.pages, s.want = { "down", "up" }, function() return not s.pages end
    L.on_exec(0x801AC900, function()
      local r = PCSX.getRegisters().GPR.n
      if G.on_the_way or L.frame - last < 10 or n >= b then return end
      n, last = n + 1, L.frame
      r.a0, r.a1, r.a2 = n, 1, 1
    end)
    local ready, each = false, s.each
    s.each = function(f)
      if not ready then ready = true; G.all_viewed = function() return n >= b end end
      each(f)
    end
    return s
  end
  S.shop_sell_ask = walk(shop(ARMS, "down2-circle-right-circle-circle-down-circle", window(1175)), { "up", "down" }, 2)
  -- a ring anyone can wear: its commands, then the slots after it was put on
  S.menu_equip = walk(menu("circle-down4-circle-circle", window(1176)), { "down" }, 5)
  S.menu_equipped = walk(menu("circle-down4-circle-circle-circle-wait1-circle-down4-circle", window(1177)), { "up" }, 4)
  S.menu_remove = walk(menu("circle-down4-circle-circle-circle-wait1-circle-down4-circle-up4-circle", window(1176)), { "down" }, 5)
  for _, s in ipairs({ S.menu_equip, S.menu_equipped, S.menu_remove }) do
    s.on_arm = function()
      supply()
      for a = G.UNITS, G.UNITS + 0x7C * 9, 0x7C do if G.r16(a) ~= 0 then G.w16(a + 0x1C, 121) end end
    end
  end
  S.next_turn = menu("cross-circle-left-circle-wait3", player_turn)

  return { scenes = S, pattern = function(name)
    local l1, l2 = name:match("^labels_(%d+)_(%d+)$")
    if l1 then return labels(tonumber(l1), tonumber(l2)) end
    local c1, c2 = name:match("^card_(%d+)_(%d+)$")
    if c1 then return card(tonumber(c1), tonumber(c2)) end
    local group, v1, v2 = name:match("^view_([%a_]+)_(%d+)_(%d+)$")
    if group then return view(group, tonumber(v1), tonumber(v2)) end
    local tk = name:match("^title_([%w-]+)$")
    if tk then return title(tk) end
    local c, e = name:match("^ev_(%d+)_(%d+)$")
    if c then
      c = tonumber(c)
      return { words = event(c, tonumber(e)), want = in_event(c) }
    end
    local a, b = name:match("^msg_(%d+)_(%d+)$")
    if a then
      local face, words = dofile(ROOT .. "tools/debug/speakers.lua"), cat(setup(1), LIT)
      local last
      for id = tonumber(a), tonumber(b) do
        local f = face[id]
        if f then
          last = id
          if f[4] then words = cat(words, { 0x3D, f[4] }) end
          words = cat(words, f[2] == 0 and { f[1], 0 } or { f[1], f[2], f[3] }, { 0x06, id })
        end
      end
      return { words = cat(words, { END }), viewer = true, auto = true, hold = 8,
               want = function() return G.message() == last end,
               stop_at = function() return G.message() == last end }
    end
    local route = name:match("^keys_([%w-]+)$")  -- any button route from the late battle, to find a new menu's
    if route then return menu(route, function() return true end) end
    local fkeys = name:match("^fight_([%w-]+)$")
    if fkeys then return fight(fkeys, function() return true end) end
    local place, tkeys =name:match("^town_(%d)_([%w-]+)$")
    if place then return town(tonumber(place), tkeys, function() return true end) end
    local ids2, skeys = name:match("^shopkeys_([%d_]+)_([%w-]+)$")
    if ids2 then return shop(ids2, skeys) end
    local raw = name:match("^raw_([%d_]+)$")  -- any ops, decimal, behind a lit map with the party
    if raw then
      local list = {}
      for w in raw:gmatch("%d+") do list[#list + 1] = tonumber(w) end
      return { words = cat(setup(8), LIT, list, { END }), want = function() return false end }
    end
    local ids = name:match("^shop_([%d_]+)$")
    if ids then return shop(ids) end
  end }
end
