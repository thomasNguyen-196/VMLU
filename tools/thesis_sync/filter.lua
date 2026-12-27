-- Thesis Markdown -> LaTeX for Open Prism (rebuilt 2026-11-30).
-- * Headings: drop the manual numbers ("Chương 5. ", "5.1. ", "5.2.1. ", "A.12. "); LaTeX numbers them.
-- * "*Bảng X.Y. Caption.*" right before a table becomes the table's caption.
-- * An image alone in a paragraph is a figure; the "*Hình X.Y. Caption.*" line after it becomes the caption and the
--   alt text; hinh/<name>.svg -> kltn/<name>.png at the full line width.
-- * <!-- note --> inside the text becomes \ghichu{note} (defined to print nothing).

local function strip_number(inlines)
  local first = inlines[1]
  if not first or first.t ~= "Str" then return inlines end
  local t = first.text
  if (t == "Chương" or t == "CHƯƠNG" or t == "Phụ") and inlines[3] and inlines[3].t == "Str" then
    -- "Chương 5. Title" / "CHƯƠNG 1. TITLE" / "Phụ lục A. Title"
    if (t == "Chương" or t == "CHƯƠNG") and inlines[3].text:match("^%d+%.$") then
      return pandoc.List({table.unpack(inlines, 5)})
    end
    if t == "Phụ" and inlines[3].text == "lục" and inlines[5] and inlines[5].t == "Str"
        and inlines[5].text:match("^[A-Z]%.$") then
      return pandoc.List({table.unpack(inlines, 7)})
    end
  end
  if t:match("^%d+%.[%d%.]*$") or t:match("^[A-Z]%.[%d%.]+$") then
    return pandoc.List({table.unpack(inlines, 3)})
  end
  return inlines
end

function Header(el)
  el.content = strip_number(el.content)
  return el
end

-- "*Bảng 5.1. Các card.*" -> ("Bảng", "Các card.") ; also "Hình". A trailing " {#tab:name}" after the caption
-- (15/12/2026, for the labels Chương 6 cites) becomes the table's or figure's \label.
local function caption_of(block, word)
  if block.t ~= "Para" or not block.content[1] or block.content[1].t ~= "Emph" then return nil end
  local id
  if #block.content == 3 and block.content[2].t == "Space" and block.content[3].t == "Str" then
    id = block.content[3].text:match("^{#([%w:%-]+)}$")
    if not id then return nil end
  elseif #block.content ~= 1 then
    return nil
  end
  local text = pandoc.utils.stringify(block.content[1])
  local rest = text:match("^" .. word .. " [%w]+%.%d+%.%s+(.*)$")
  return rest, id
end

local function figure_image(fig)
  local found
  fig:walk({Image = function(img) found = img end})
  return found
end

function RawInline(el)
  if el.format == "html" then
    local note = el.text:match("^<!%-%-%s*(.-)%s*%-%->$")
    if note then return pandoc.RawInline("latex", "\\ghichu{" .. note .. "}") end
  end
end

function Blocks(blocks)
  local out = pandoc.List()
  local i = 1
  while i <= #blocks do
    local b = blocks[i]
    local nxt = blocks[i + 1]
    local tcap, tid = caption_of(b, "Bảng")
    if tcap and nxt and nxt.t == "Table" then
      nxt.caption = {long = {pandoc.Plain(pandoc.Inlines(tcap))}}
      if tid then nxt.identifier = tid end
      out:insert(nxt)
      i = i + 2
    elseif b.t == "Figure" then
      local img = figure_image(b)
      local fcap, fid
      if nxt then fcap, fid = caption_of(nxt, "Hình") end
      if img and fcap then
        if fid then b.identifier = fid end
        img.src = img.src:gsub("^hinh/", "kltn/"):gsub("%.svg$", ".png")
        img.attributes["width"] = "100%"
        img.caption = pandoc.Inlines(fcap)
        b.content = {pandoc.Plain({img})}
        b.caption = {long = {pandoc.Plain(pandoc.Inlines(fcap))}}
        out:insert(b)
        i = i + 2
      else
        out:insert(b)
        i = i + 1
      end
    else
      out:insert(b)
      i = i + 1
    end
  end
  return out
end

-- "$$ formula \qquad (B.1)$$" alone in a paragraph -> equation* with \tag{B.1} (Phụ lục B). With " {#eq:name}" after
-- it, the typed number is dropped: LaTeX numbers the equation and \ref{eq:name} cites it.
function Para(el)
  local c = el.content
  local id = #c == 3 and c[2].t == "Space" and c[3].t == "Str" and c[3].text:match("^{#(eq:[%w:%-]+)}$")
  if (#c == 1 or id) and c[1].t == "Math" and c[1].mathtype == "DisplayMath" then
    local body, tag = c[1].text:match("^%s*(.-)%s*\\qquad%s*%(([%w]+%.%d+)%)%s*$")
    if body and id then
      return pandoc.RawBlock("latex", "\\begin{equation}\\label{" .. id .. "}\n  " .. body .. "\n\\end{equation}")
    elseif body then
      return pandoc.RawBlock("latex", "\\begin{equation*}\n  " .. body .. "\n  \\tag{" .. tag .. "}\n\\end{equation*}")
    end
  end
end
