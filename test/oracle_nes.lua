-- oracle_nes.lua: Mesen2 (mesenh headless) reference for GQ2 (NES).
-- IMPORTANT: use FF1 own harness ~/ff1-work/harness/mesenh, NOT the shared
-- ~/emu/harness/mesenh. The shared build leaves the NES video-filter palette
-- uninitialised (it only sets the PCE palette in main.cpp), so takeScreenshot()
-- and getScreenBuffer() both return all-black NES frames. FF1 mesenh.cpp sets
-- nc.UserPalette = kNesPalette, so emu.takeScreenshot() yields real coloured PNGs.
-- Replays test/advance.input so recomp (--input) and Mesen get identical presses.
-- Usage: ~/ff1-work/harness/mesenh <home> <rom> test/oracle_nes.lua [timeout_s]
--   env: OUT=<dir> INPUT=<advance.input> SHOT_EVERY=60 END=3000
local out   = os.getenv("OUT") or "."
local inp   = os.getenv("INPUT") or "test/advance.input"
local every = tonumber(os.getenv("SHOT_EVERY") or "60")
local last  = tonumber(os.getenv("END") or "3000")
local logf  = io.open(out .. "/oracle_log.txt", "w")
local function log(...) logf:write(string.format(...) .. "\n"); logf:flush() end

local MAP = { A="a", B="b", UP="up", DOWN="down", LEFT="left", RIGHT="right", SELECT="select", START="start" }

local steps = {}
for line in io.lines(inp) do
  local p = line:gsub("^%s+", "")
  if p ~= "" and p:sub(1,1) ~= "#" then
    local fr, rest = p:match("^(%d+)%s+(.+)$")
    if fr then
      fr = tonumber(fr); rest = rest:gsub("%s+$", "")
      local port = 0
      local pr = rest:match("^(%d):")
      if pr then port = tonumber(pr) - 1; rest = rest:gsub("^%d:", "") end
      local held = {}
      if rest ~= "-" then
        for tok in rest:gmatch("[^+]+") do
          local k = MAP[tok:upper()]
          if k then held[k] = true else log("WARN unknown token %q frame %d", tok, fr) end
        end
      end
      steps[#steps+1] = { frame = fr, held = held, port = port }
    end
  end
end
table.sort(steps, function(a,b) return a.frame < b.frame end)
log("parsed %d input steps from %s", #steps, inp)

local function shot(frame)
  local fh = io.open(string.format("%s/m%05d.png", out, frame), "wb")
  fh:write(emu.takeScreenshot()); fh:close()
  local pal = {}
  for k = 0, 31 do pal[#pal+1] = string.format("%02x", emu.read(k, emu.memType.nesPaletteRam)) end
  log("frame %d shot m%05d.png pal %s", frame, frame, table.concat(pal, " "))
end

-- GOD=1: life = maximum life before every frame, as src/gq2_extras.c does. RAMLOG=1: ram.txt, one line a frame:
-- state $30, place $32/$34, camera $AA/$AC, life $38, lives $39, map screen $2D (compared by test/ramcmp.py).
local god, ramf = os.getenv("GOD") == "1", os.getenv("RAMLOG") == "1" and io.open(out .. "/ram.txt", "w")
local RAM = emu.memType.nesInternalRam
-- FULL="a-b,c-d": all 2 KB of memory of those frames go to full.txt (frame, then hex), for test/split.py.
local full, fullf = {}, nil
for a, b in (os.getenv("FULL") or ""):gmatch("(%d+)-(%d+)") do full[#full+1] = { tonumber(a), tonumber(b) } end
if #full > 0 then fullf = io.open(out .. "/full.txt", "w") end
local function dump_full(f)
  for _, x in ipairs(full) do if f >= x[1] and f <= x[2] then
    local t = {}; for k = 0, 2047 do t[k+1] = string.format("%02X", emu.read(k, RAM)) end
    fullf:write(f .. " " .. table.concat(t) .. "\n"); fullf:flush(); return
  end end
end
local function r(a) return emu.read(a, RAM) end
local function hold_life()
  local m, l = r(0x36), r(0x38)
  if god and l > 0 and m >= 1 and m <= 8 and l ~= m then emu.write(0x38, m, RAM) end
end
local cur = { [0] = {}, [1] = {} }
local si, frame = 1, 0
emu.addEventCallback(function() emu.setInput(cur[0], 0); emu.setInput(cur[1], 1) end, emu.eventType.inputPolled)
emu.addEventCallback(function()
  frame = frame + 1
  while si <= #steps and steps[si].frame <= frame do cur[steps[si].port] = steps[si].held; si = si + 1 end
  if ramf then ramf:write(string.format("%02X %02X %02X %02X %02X %02X %02X %02X\n", r(0x30), r(0x32), r(0x34), r(0xAA), r(0xAC), r(0x38), r(0x39), r(0x2D))) end
  if fullf then dump_full(frame) end
  hold_life()
  if frame % every == 0 or frame == last then shot(frame) end
  if frame >= last then if ramf then ramf:close() end log("done at frame %d", frame); emu.stop(0) end
end, emu.eventType.endFrame)
