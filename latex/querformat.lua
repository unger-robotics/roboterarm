-- AMR-Filter: SVG-Abbildungen skalierbar setzen (BUILD-HINWEISE §10).
--
-- Jede Abbildung mit genau einem Bild auf .svg wird durch das Vektor-PDF
-- ersetzt, das make vorher mit rsvg-convert erzeugt (Regel images/%.pdf im
-- Makefile); hier wird nur die Endung getauscht. Kein Float: die Grafik steht
-- genau an ihrer Stelle im Text. Zwei Arten, gesteuert über die Attribute:
--
--   Querformatseite   ![…](images/x.svg)  ·  {width=100%}  ·  {.quer}
--     Eigene Seite im Querformat (pdflscape), Breite \linewidth, Höhe höchstens
--     0.8\textheight. Für breite Grafiken (Plan + Tabelle + Legende), deren
--     Beschriftung auf der Hochformat-Textbreite zu klein würde. Überschriften
--     direkt vor der Grafik wandern mit auf die Querformatseite; sonst bliebe
--     die Überschrift allein unten auf der Seite davor.
--
--   Im Text           {width=60%}  ·  {width=8cm}  ·  {.hoch}
--     An Ort und Stelle im Hochformat. Prozent = Anteil von \linewidth,
--     cm/mm/in/pt absolut, {.hoch} ohne width = volle Breite. Höhe höchstens
--     0.7\textheight. Bild und Unterschrift stehen in einer minipage und
--     werden nicht getrennt.
--
-- Dieselbe Breitenangabe wirkt in Obsidian; die SVG selbst braucht dafür eine
-- viewBox und keine festen width/height (sonst skaliert sie dort nicht).
--
--   Querformat für andere Blöcke   ::: quer … :::
--     Ein Fenced Div mit der Klasse quer (etwa um eine breite Tabelle) kommt
--     ebenfalls auf eine eigene Querformatseite, Überschriften direkt davor
--     wandern mit. Nur für Inhalte, die im Hochformat nicht in die Textbreite
--     passen (E10, 07.12.2026). Mit ::: {.quer .eng} sinkt dort \tabcolsep
--     auf 3pt: für Tabellen mit sehr vielen Spalten (z. B. eine FMEA mit
--     14 Spalten), deren schmale Zahlenspalten sonst überlaufen (13.12.2026).

if not FORMAT:match("latex") then return {} end

-- Der Pfad landet in rohem \includegraphics; --resource-path wirkt darauf nicht,
-- und lualatex läuft in einem Temp-Verzeichnis. Darum hier über den Resource-Path
-- (Makefile: --resource-path=<Ordner der Notiz>:.) auf einen absoluten Pfad auflösen.
local function aufloesen(pfad)
  if pandoc.path.is_absolute(pfad) then return pfad end
  local cwd = pandoc.system.get_working_directory()
  for _, dir in ipairs(PANDOC_STATE.resource_path or {}) do
    local kandidat = pandoc.path.join({ dir, pfad })
    if not pandoc.path.is_absolute(kandidat) then
      kandidat = pandoc.path.join({ cwd, kandidat })
    end
    local f = io.open(kandidat, "r")
    if f then f:close(); return pandoc.path.normalize(kandidat) end
  end
  return pfad
end

-- Alternativtext (§20): alt="…" am Bild, sonst <desc> der SVG, sonst die Bild-
-- unterschrift. Ohne Angabe schriebe LaTeX mit Tagging den Dateipfad ins PDF.
-- <desc> zählt nur am Anfang der SVG (davor höchstens <title>), nicht das einer
-- einzelnen Form.
local XML = { amp = "&", lt = "<", gt = ">", quot = '"', apos = "'" }

local function svg_beschreibung(src)
  local f = io.open(aufloesen(src), "r")
  if not f then return nil end
  local t = f:read("a"):gsub("<!%-%-.-%-%->", "")
  f:close()
  local rest = t:match("<svg[^>]*>(.*)")
  if not rest then return nil end
  local desc = rest:gsub("^%s*<title[^>]*>.-</title>", ""):match("^%s*<desc[^>]*>(.-)</desc>")
  return desc and desc:gsub("&#(%d+);", function(n) return utf8.char(tonumber(n)) end)
    :gsub("&(%a+);", XML)
end

-- Der Text wird Zeichenkette, nicht Satz: Nur Zeichen mit Sonderbedeutung maskieren.
-- \textbackslash und \textasciitilde stünden wörtlich im PDF.
local MASKE = {
  ["\\"] = "\\csname @backslashchar\\endcsname{}", ["~"] = "\\string~", ["^"] = "\\string^",
  ["{"] = "\\{", ["}"] = "\\}", ["%"] = "\\%", ["#"] = "\\#", ["&"] = "\\&",
  ["_"] = "\\_", ["$"] = "\\$",
}

-- Bei einer Abbildung steht alt="…" nach dem Einlesen in img.caption, die
-- Unterschrift in fig.caption. Ohne alt sind beide gleich.
local function alternativtext(fig, img)
  local text = pandoc.utils.stringify(img.caption)
  local unterschrift = pandoc.utils.stringify(fig.caption.long)
  if text == "" or text == unterschrift then
    text = svg_beschreibung(img.src) or unterschrift
  end
  text = text:gsub("%s+", " "):gsub("^ ", ""):gsub(" $", "")
  return ",alt={" .. text:gsub("[\\~^{}%%#&_$]", MASKE) .. "}"
end

local function svg_zu_pdf(src)
  if src:match("^https?://") then return nil end
  local stamm = src:match("^(.*)%.[sS][vV][gG]$")
  return stamm and aufloesen(stamm .. ".pdf") or nil
end

local function latex(bloecke)
  return pandoc.write(pandoc.Pandoc(bloecke), "latex"):gsub("%s+$", "")
end

-- Einziges Bild einer Abbildung finden (pandoc 3: Figure > Plain > Image).
local function einziges_bild(fig)
  local bild, anzahl = nil, 0
  fig:walk({ Image = function(img) bild = img; anzahl = anzahl + 1 end })
  if anzahl == 1 then return bild end
  return nil
end

-- Abbildung mit genau einer lokalen SVG -> Bild und PDF-Pfad, sonst nil.
local function svg_figur(b)
  if b.t ~= "Figure" then return nil end
  local img = einziges_bild(b)
  if not img then return nil end
  local pdf = svg_zu_pdf(img.src)
  if not pdf then return nil end
  return img, pdf
end

local ABSOLUT = { cm = true, mm = true, ["in"] = true, pt = true }

-- width-Attribut -> LaTeX-Breite und (bei Prozent) Anteil; nil = keine Angabe.
local function breite(w)
  if not w then return nil end
  local zahl, einheit = w:match("^%s*([%d%.]+)%s*(%a*%%?)%s*$")
  zahl = tonumber(zahl)
  if not zahl or zahl <= 0 then return nil end
  if einheit == "%" then
    local anteil = math.min(zahl, 100) / 100
    return string.format("%.3f\\linewidth", anteil), anteil
  end
  if ABSOLUT[einheit] then return zahl .. einheit, nil end
  return nil
end

local function hat_klasse(fig, img, name)
  return img.classes:includes(name) or fig.classes:includes(name)
end

local function querformat(fig, img)
  if hat_klasse(fig, img, "quer") then return true end
  if hat_klasse(fig, img, "hoch") then return false end
  local b, anteil = breite(img.attributes.width)
  if b and (anteil == nil or anteil < 1) then return false end
  return true
end

local function unterschrift(fig, img)
  local caption = latex(fig.caption.long)
  if caption == "" then return "" end
  local id = fig.identifier ~= "" and fig.identifier or img.identifier
  local label = id ~= "" and ("\\label{" .. id .. "}") or ""
  return "\\captionof{figure}{" .. caption .. "}" .. label
end

-- Querformatseite; ueberschriften = Header-Blöcke, die mit auf die Seite gehen.
local function quer(fig, img, pdf, ueberschriften)
  local hoehe = (#ueberschriften > 0) and "0.7" or "0.8"
  local aus = pandoc.List({ pandoc.RawBlock("latex", "\\begin{landscape}") })
  aus:extend(ueberschriften)
  aus:insert(pandoc.RawBlock("latex", table.concat({
    "\\begin{AmrAbbildung}",
    "\\centering",
    "\\vspace*{\\fill}",
    "\\includegraphics[width=\\linewidth,height=" .. hoehe
      .. "\\textheight,keepaspectratio" .. alternativtext(fig, img) .. "]{" .. pdf .. "}",
    unterschrift(fig, img),
    "\\vspace*{\\fill}",
    "\\end{AmrAbbildung}",
    "\\end{landscape}",
  }, "\n")))
  return aus
end

-- Im Text. davor = Überschriften und Einleitungsabsatz direkt vor der Grafik
-- (nur oberste Ebene): Das Bild wird vorab in \AmrBildBox gemessen, und
-- \AmrBrauchtPlatz vor der Überschrift hält Überschrift, Einleitung und Bild
-- auf einer Seite. Ohne das bliebe die Überschrift allein zurück, weil die
-- minipage als Ganzes auf die nächste Seite wandert.
local function hoch(fig, img, pdf, davor)
  local b = breite(img.attributes.width) or "\\linewidth"
  local bild = "\\includegraphics[width=" .. b
    .. ",height=0.7\\textheight,keepaspectratio" .. alternativtext(fig, img) .. "]{" .. pdf .. "}"
  local zeilen = 3                      -- Unterschrift + Abstände
  for _, v in ipairs(davor) do
    zeilen = zeilen + ((v.t == "Header") and 3
      or math.ceil((utf8.len(pandoc.utils.stringify(v)) or 0) / 95) + 0.5)
  end
  local aus = pandoc.List({ pandoc.RawBlock("latex",
    "\\AmrBildMessen{" .. bild .. "}%\n"
    .. string.format("\\AmrBrauchtPlatz{\\dimexpr\\ht\\AmrBildBox+%.1f\\baselineskip\\relax}", zeilen)) })
  aus:extend(davor)
  aus:insert(pandoc.RawBlock("latex", table.concat({
    "\\par\\medskip",
    "\\begin{AmrAbbildung}",
    "\\noindent\\begin{minipage}{\\linewidth}",
    "\\centering",
    bild,
    unterschrift(fig, img),
    "\\end{minipage}\\par",
    "\\end{AmrAbbildung}",
    "\\medskip",
  }, "\n")))
  return aus
end

local function ist_einleitung(b)
  return (b.t == "Para" or b.t == "Plain")
     and pandoc.utils.stringify(b):match(":%s*$") ~= nil
end

-- 1. Durchlauf, oberste Ebene: Querformat-Grafiken nehmen die Überschriften
--    direkt davor mit.
local function quer_div(b, ueberschriften)
  local aus = pandoc.List({ pandoc.RawBlock("latex", "\\begin{landscape}") })
  aus:extend(ueberschriften)
  if b.classes:includes("eng") then
    aus:insert(pandoc.RawBlock("latex", "\\setlength{\\tabcolsep}{3pt}"))
  end
  aus:extend(b.content)
  aus:insert(pandoc.RawBlock("latex", "\\end{landscape}"))
  return aus
end

local function oberste_ebene(doc)
  local neu = pandoc.List()
  for _, b in ipairs(doc.blocks) do
    local img, pdf = svg_figur(b)
    if b.t == "Div" and b.classes:includes("quer") then
      local ueberschriften = pandoc.List()
      while #neu > 0 and neu[#neu].t == "Header" do
        ueberschriften:insert(1, neu:remove())
      end
      neu:extend(quer_div(b, ueberschriften))
    elseif not img then
      neu:insert(b)
    elseif querformat(b, img) then
      local ueberschriften = pandoc.List()
      while #neu > 0 and neu[#neu].t == "Header" do
        ueberschriften:insert(1, neu:remove())
      end
      neu:extend(quer(b, img, pdf, ueberschriften))
    else
      -- rückwärts: höchstens ein Einleitungsabsatz direkt davor, dann Überschriften
      local davor = pandoc.List()
      while #neu > 0 do
        local v = neu[#neu]
        if not (v.t == "Header" or (#davor == 0 and ist_einleitung(v))) then break end
        davor:insert(1, neu:remove())
      end
      neu:extend(hoch(b, img, pdf, davor))
    end
  end
  doc.blocks = neu
  return doc
end

-- 2. Durchlauf: verschachtelte Grafiken (in Listen, Kästen …), ohne Überschriften.
local function verschachtelt(fig)
  local img, pdf = svg_figur(fig)
  if not img then return nil end
  if querformat(fig, img) then return quer(fig, img, pdf, pandoc.List()) end
  return hoch(fig, img, pdf, pandoc.List())
end

-- Übrige Bilder setzt pandoc selbst, mit alt="…" oder der Unterschrift als
-- Alternativtext. Fehlt beides, bliebe auch dort nur der Dateipfad.
local function ohne_alternativtext(img)
  if (img.attributes.alt or "") == "" and pandoc.utils.stringify(img.caption) == "" then
    io.stderr:write("WARN: Bild ohne Alternativtext: " .. img.src .. "\n")
  end
end

return {
  { Pandoc = oberste_ebene },
  { Figure = verschachtelt },
  { Image = ohne_alternativtext },
}
