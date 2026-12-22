-- Debug warp (docs/debug.md): from a cold boot, start a new game and run a short event script of our own instead of the
-- first event. The game's interpreter does the rest, so every scene is entered the way the game enters it.
--   emu.py ROM --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='battle_1_6'" --frames 6000 --sheet
--   SCENE: a name from tools/debug/scenes.lua, or  ev_<chapter>_<event>  (any event),  msg_<first>_<last>  (viewer:
--   every message id in that range in the game's box, one shot each), shop_<id>_<id>.. (any item or spell ids)
--   options, each --var NAME=1: GOD (party HP and MP stay full), AUTO (confirm every text box), VOICE (keep voices on)
-- scene_states.py passes SCENE_FLAG/SCENE_VAL: use PROOF=01. This script writes PROOF only after the scene's own
-- check of game RAM (its `want`) held; the run then stops, so the state and shot are of the scene itself.
local GP = 0x801CBAC8
local MODE = GP + 0xE            -- 1 map/battle, 2 attack, 3 spell, 4 event script, 8 full-screen picture, 9 town
local SCRIPT = GP + 0x2C         -- pointer to the loaded chapter's words
local CHAPTER, PC = GP + 0x190, GP + 0x1DE
local TEXT = GP + 0x1C0          -- 0 no text, 1-2 voice playing, 3 waiting for a button
local CARD = GP + 0x1BC          -- 1: a condition card waits for a button
local AFTER = GP + 0x194         -- mode an event returns to when it ends; the town sets 1 before it starts one
local NO_VOICE = GP + 0x1F4
local MAP_STATE = GP + 0x3FE     -- in mode 1: 0 player's turn (docs/debug.md)
local CAN_CONTINUE = 0x801CBBD2  -- 0: the title menu starts on New Game and offers nothing else
local VARS, UNITS = 0x801CF168, 0x801EB310
local MONEY = 0x801CBEE4
local PROOF = 0x8000FFF0        -- unused RAM below the game's buffers
local INJECT = 2048              -- word index: chapter 0's file ends here, its buffer holds 5120 words

local mem = PCSX.getMemPtr()
local function r8(a) return mem[a % 0x200000] end
local function r16(a) return r8(a) + r8(a + 1) * 256 end
local function r32(a) return r16(a) + r16(a + 2) * 65536 end
local function w8(a, v) mem[a % 0x200000] = v end
local function w16(a, v) v = v % 65536; w8(a, v % 256); w8(a + 1, math.floor(v / 256)) end

local function w32(a, v) w16(a, v); w16(a + 2, math.floor(v / 65536)) end

local G = { r8 = r8, r16 = r16, r32 = r32, w8 = w8, w16 = w16, w32 = w32, GP = GP, VARS = VARS, UNITS = UNITS }
function G.mode() return r16(MODE) end
function G.chapter() return r16(CHAPTER) end
function G.map_state() return r16(MAP_STATE) end
function G.word(i) return r16(r32(SCRIPT) + i * 2) end
-- id of the message on screen, or nil: the interpreter stands right behind its op
function G.message()
  if r16(MODE) ~= 4 or r16(TEXT) ~= 3 then return end
  local pc = r16(PC)
  if G.word(pc - 2) == 6 then return G.word(pc - 1) end
end
function G.card() return r16(MODE) == 4 and r16(CARD) == 1 and r16(GP + 0x1F8) end
function G.window() return r16(GP + 0x44A), r16(GP + 0x44C) end  -- cell of the window opened last

-- G.files[file number] = frame of its last load, from the game's own queue of disc reads. The queue restarts at slot 0
-- when it runs empty, so a file loaded twice in a row counts once.
G.files = {}
local QUEUE, DIRECTORY, N_FILES = 0x801D0D20, 0x801C4F68, 4450
local by_sector, seen = nil, {}
local function track_files(n)
  if not by_sector then
    if n < 600 then return end  -- the EXE is still loading
    by_sector = {}
    for i = N_FILES - 1, 0, -1 do by_sector[r16(DIRECTORY + i * 2)] = i end
  end
  for slot = 0, 7 do
    local entry = r32(QUEUE + slot * 4)
    local f = entry ~= seen[slot] and by_sector[entry]
    if f then
      G.files[f] = n
      if TRACE then L.log(n .. " FILE " .. f) end
      if DEBUGGER then L.log(string.format("TEXT %x", 0x200000 + f)) end
    end
    seen[slot] = entry
  end
end

local scene
local viewer
if SCENE and SCENE ~= "" then
  local defs = dofile(ROOT .. "tools/debug/scenes.lua")(G)
  scene = defs.scenes[SCENE] or defs.pattern(SCENE) or error("warp.lua: no scene " .. tostring(SCENE), 0)
  viewer, G.on_the_way = scene.viewer, scene.pages ~= nil
end
if DEBUGGER then  -- log what is drawn, and when each shot was taken
  G.all_viewed = dofile(ROOT .. "tools/debug/drawn.lua")(G, scene and scene.view)
  local shoot = L.shot
  function L.shot(name) L.log("SHOT " .. L.frame .. " " .. name); return shoot(name) end
end

local started, armed, reached, last, done = false, nil, nil, nil, false
local textFrames, pressAt, page, pageAt = 0, 0, 0, 0
w8(PROOF, 0)

local function boot(n)  -- title: Start opens the menu, Start again takes New Game
  w16(CAN_CONTINUE, 0)
  if n > 600 and n % 40 == 0 then L.press("start", 5) end
  if r16(MODE) == 4 and r16(CHAPTER) == 0 and r16(PC) == 641 and r32(SCRIPT) ~= 0 then
    local base = r32(SCRIPT) + INJECT * 2
    for i, w in ipairs(scene.words) do w16(base + (i - 1) * 2, w) end
    w16(PC, INJECT)
    w16(MONEY, 30000)
    started = true
    L.log("WARP " .. SCENE .. " frame " .. n .. " words " .. #scene.words)
  end
end

local function god()
  for a = UNITS, UNITS + 0x7C * 9, 0x7C do
    if r16(a) ~= 0 and r16(a + 0x10) ~= 9 then w16(a + 0x26, r16(a + 0x24)); w16(a + 0x2A, r16(a + 0x28)) end
  end
end

L.on_frame(function(n)
  track_files(n)
  G.frame = n
  if scene and scene.words and not started then return boot(n) end
  if TRACE then
    local s = string.format("mode %d chapter %d pc %d map %d text %d card %d window %d,%d", r16(MODE), r16(CHAPTER),
                            r16(PC), r16(MAP_STATE), r16(TEXT), r16(CARD), G.window())
    if s ~= G.trace then L.log(n .. " " .. s); G.trace = s end
  end
  if scene and scene.words and r16(AFTER) ~= 1 then w16(AFTER, 1) end
  if not VOICE then w16(NO_VOICE, 1) end
  if GOD then god() end
  local id = G.message()
  textFrames = (id or G.card()) and textFrames + 1 or 0
  if id and textFrames == 1 then L.log(string.format("TEXT %x", id)) end
  if viewer and id and textFrames == 4 then L.shot(string.format("m%05d.png", id)) end
  local auto = AUTO or scene and scene.auto
  if auto and textFrames >= 6 and n >= pressAt and not (scene.stop_at and scene.stop_at()) then
    L.press("circle", 3); pressAt = n + 8
  end
  if not scene or done then return end
  if scene.skip_screens and r16(MODE) == 8 and n % 40 == 0 then L.press("start", 5) end
  if scene.each then scene.each(n) end
  if scene.arm and not armed then  -- first the place, then the button route that opens the screen
    if not scene.arm() then return end
    armed, G.armed = n, n
    L.log("ARMED " .. SCENE .. " frame " .. n)
    if scene.on_arm then scene.on_arm() end
    for _, s in ipairs(scene.route or {}) do L.press(s[2], s[1]) end
  end
  if scene.arm and not L.route_done() then return end
  if scene.pages and n >= pageAt then  -- strip viewer: a shot, then the next buttons, which make the game draw again
    if page > 0 then L.shot(string.format("v%04d.png", page)) end
    page, G.on_the_way = page + 1, false
    if not G.all_viewed() then
      L.press(scene.pages[(page - 1) % #scene.pages + 1], 4)
      pageAt = n + (scene.period or 40)
    else
      scene.pages = nil
    end
  end
  if scene.want() then reached = reached or n else reached = nil end
  local ok = reached ~= nil and n - reached >= (scene.hold or 30)
  if ok ~= last then
    L.log((ok and "SCENE_OK " or "SCENE_FAIL ") .. SCENE .. " frame " .. n .. " mode " .. r16(MODE) .. " chapter " ..
          r16(CHAPTER) .. " pc " .. r16(PC) .. " map " .. r16(MAP_STATE) .. " text " .. tostring(id))
    last = ok
  end
  if ok then w8(PROOF, 1); done = true; L.stop() end
end)
