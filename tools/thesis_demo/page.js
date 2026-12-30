"use strict";
const D = JSON.parse(document.getElementById("data").textContent);
const X = D.examples;
const NAME = { qwen: "Qwen3.5-9B", mimo: "MiMo-V2.6-Flash", muse: "Muse Spark 1.3", mimo25: "MiMo V2.5" };
const CHAPTERS = ["Mở đầu", "Tổng quan", "Cơ sở lý thuyết", "Phương pháp", "Thực nghiệm và kết quả",
  "Agent và harness", "Harness Learning", "Kết luận và hướng phát triển"];

const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
let live = false;

/* ---------------------------------------------------------------- helpers */
const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const vn = (v, d = 1) => {
  const [a, b] = Math.abs(v).toFixed(d).split(".");
  return (v < 0 && Number(Math.abs(v).toFixed(d)) !== 0 ? "−" : "") + a.replace(/\B(?=(\d{3})+(?!\d))/g, ".") + (b ? "," + b : "");
};
const sg = (v, d = 2) => (Number(Math.abs(v).toFixed(d)) === 0 ? "" : v > 0 ? "+" : "") + vn(v, d);
const tip = t => `data-tip="${esc(t)}"`;
const go = (code, text) => `<button class="go" type="button" data-go="${code}">${text || "Xem slide " + code}</button>`;
const make = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html !== undefined) e.innerHTML = html; return e; };
/* A bar to the left or right of zero. */
const dv = (label, cls, v, max, text) => `<div class="hb"><span>${label}</span><div class="dv ${cls}" ${tip(`${label}: ${text}`)}><i style="${v < 0 ? "right" : "left"}:50%;width:${36 * Math.abs(v) / max}%"></i><b style="${v < 0 ? "right" : "left"}:calc(50% + ${36 * Math.abs(v) / max}% + .4rem)">${text}</b></div></div>`;
/* Boxes joined by arrows; "!" marks the box that differs, "?" a result. */
const pipe = items => `<div class="pipe">${items.map(t => `<span class="${t[0] === "!" ? "hot" : t[0] === "?" ? "res" : ""}">${t.replace(/^[!?]/, "")}</span>`).join("<i></i>")}</div>`;
const tile = (k, title, chart, code) => `<section class="tile"><div class="tile-top"><h3><span class="k">${k}</span>${title}</h3>${go(code, "Slide " + code)}</div><div class="bars" style="--lab:8.4rem">${chart}</div></section>`;

/* One of several options. A thumb slides to the chosen one. */
function choice(label, options, value, onPick, cls = "choice") {
  const box = make("div", cls, cls === "choice" ? `<span class="choice-name">${label}</span>` : ""), rail = make("div", "rail");
  rail.setAttribute("role", "group"); rail.setAttribute("aria-label", label); box.append(rail);
  box.set = key => {
    [...rail.children].forEach((b, i) => b.setAttribute("aria-pressed", options[i][0] === key));
    thumb(rail); onPick(key); box.heard?.(key);
  };
  options.forEach(([key, text]) => {
    const b = make("button", "", `<span>${esc(text)}</span>`); b.type = "button"; b.setAttribute("aria-pressed", key === value);
    b.addEventListener("click", () => box.set(key)); rail.append(b);
  });
  return box;
}
function thumb(rail) {
  const b = rail.querySelector('[aria-pressed="true"]'); if (!b || !b.offsetWidth) return;
  for (const [k, v] of [["x", b.offsetLeft], ["y", b.offsetTop], ["w", b.offsetWidth], ["h", b.offsetHeight]]) rail.style.setProperty("--" + k, v + "px");
}
const bar = (label, cls, v, text, t) => `<div class="hb"><span>${label}</span><div class="hb-track ${cls}" style="--v:${v}" ${tip(t || label + ": " + text)}>
  <i class="hb-fill"></i><b class="hb-val">${text}</b></div></div>`;
const at = (v, lo, hi) => (100 * (v - lo) / (hi - lo)).toFixed(2) + "%";
function dumbbell(r, model, lo, hi, d = 1) {
  const a = Math.min(r.before, r.after), b = Math.max(r.before, r.after);
  const cot = r.cot === undefined ? "" : `<i class="pt dia" style="left:${at(r.cot, lo, hi)}" ${tip(`CoT cho mọi câu: ${vn(r.cot, d)}`)}></i>`;
  return `<div class="db ${model}"><span>${r.name}</span><div class="db-track"><i class="db-line" style="left:${at(a, lo, hi)};width:${(100 * (b - a) / (hi - lo)).toFixed(2)}%"></i>${cot}
    <i class="pt ring" style="left:${at(r.before, lo, hi)}" ${tip(`${r.name}, hỏi thẳng: ${vn(r.before, d)}`)}></i>
    <i class="pt" style="left:${at(r.after, lo, hi)}" ${tip(`${r.name}, ${r.afterName || "sau"}: ${vn(r.after, d)}`)}></i></div>
    <span class="out">${vn(r.before, d)} → ${r.met === false ? vn(r.after, d) : `<b>${vn(r.after, d)}</b>`} <span class="quiet">(${sg(r.after - r.before, d)})</span>${r.small ? `<small>${r.small}</small>` : ""}</span></div>`;
}
const axis = (ticks, lo, hi) => `<div class="db-axis"><span></span><div>${ticks.map(t => `<span style="left:${at(t, lo, hi)}">${t}</span>`).join("")}</div><span></span></div>`;
const letters = s => s.split(". ")[0];
/* Models compared by position: one row per case, one shared scale, first and second place called out.
   Equal printed scores share a rank. With `joined`, a line follows each model from row to row. */
function rankBoard({ keys, lo, hi, step: gap, heads, unit, joined }) {
  const el = make("div", "rank" + (joined ? " joined" : "")), who = make("div", "rank-who"), board = make("div", "board"), ROW = 3.2; el.append(who, board);
  const ranks = v => { const p = keys.map(k => Number(v[k].toFixed(1))); return Object.fromEntries(keys.map((k, i) => [k, 1 + p.filter(x => x > p[i]).length])); };
  const dodge = (v, R) => { /* the leader sits on the line; the others move up or down just enough not to cover its number */
    const put = [], out = {}, size = k => [.74, .62, .42][Math.min(R[k], 3) - 1], tries = [0]; for (let d = .1; d <= 1.25; d += .1) tries.push(d, -d);
    [...keys].sort((a, b) => R[a] - R[b]).forEach(k => {
      const x = v[k] * 25 / (hi - lo), room = y => Math.min(9, ...put.map(o => Math.hypot(x - o.x, y - o.y) - (size(k) + o.r - .08)));
      const y = tries.find(d => room(d) >= 0) ?? tries.reduce((a, b) => room(b) > room(a) ? b : a); put.push({ x, y, r: size(k) }); out[k] = y;
    });
    return out;
  };
  const chip = (k, v) => `<span class="rk ${k}"><i class="sw disc"></i>${NAME[k]} <b>${vn(v)}</b></span>`, ticks = Array.from({ length: (hi - lo) / gap + 1 }, (_, i) => lo + i * gap);
  el.draw = rows => {
    const R = rows.map(x => ranks(x.v)), Y = rows.map((x, i) => dodge(x.v, R[i])), count = (k, n) => R.filter(x => x[k] === n).length;
    morph(who, keys.map(k => `<button type="button" class="rk ${k}" data-m="${k}" aria-pressed="${el.dataset.focus === k}" ${tip(`Bấm để làm nổi ${NAME[k]} ở mọi hàng`)}><i class="sw disc"></i><b>${NAME[k]}</b>${unit ? ` nhất ${count(k, 1)} ${unit}, nhì ${count(k, 2)} ${unit}` : ""}</button>`).join(""));
    const line = k => rows.map((x, i) => `${i ? "L" : "M"}${(100 * (x.v[k] - lo) / (hi - lo)).toFixed(2)} ${((i + .5) * ROW + Y[i][k]).toFixed(2)}`).join("");
    morph(board, `${joined ? `<svg class="bd-links" viewBox="0 0 100 ${rows.length * ROW}" preserveAspectRatio="none" style="height:${rows.length * ROW}rem" aria-hidden="true">${keys.map(k => `<path class="move ${k}" d="${line(k)}" style="d:path('${line(k)}')"/>`).join("")}</svg>` : ""}
      <div class="bd head"><span></span><div class="bd-scale">${ticks.map(t => `<span style="left:${at(t, lo, hi)}">${t}</span>`).join("")}</div>${heads.map(h => `<span>${h}</span>`).join("")}</div>${rows.map((x, i) => {
      const n = R[i], v = keys.map(k => x.v[k]), a = Math.min(...v), b = Math.max(...v), list = f => keys.filter(k => f(n[k])).sort((p, q) => x.v[q] - x.v[p]).map(k => chip(k, x.v[k])).join("");
      return `<div class="bd"><span class="bd-name"><b>${x.name}</b>${x.sub ? `<small>${x.sub}</small>` : ""}</span><div class="bd-track" style="--ticks:${ticks.length - 1}">${joined ? "" : `<i class="bd-range" style="left:${at(a, lo, hi)};width:${(100 * (b - a) / (hi - lo)).toFixed(2)}%"></i>`}${keys.map(k => `<i class="bd-dot ${k} r${Math.min(n[k], 3)}" style="left:${at(x.v[k], lo, hi)};--dy:${Y[i][k].toFixed(2)}rem" ${tip(`${NAME[k]}, ${x.name}: ${vn(x.v[k])}%, hạng ${n[k]}`)}>${n[k] < 3 ? n[k] : ""}</i>`).join("")}</div><div class="bd-top one">${list(q => q === 1)}</div><div class="bd-top">${list(q => q === 2)}</div><div class="bd-rest">${list(q => q > 2)}</div></div>`;
    }).join("")}`);
  };
  who.addEventListener("click", e => { const b = e.target.closest("[data-m]"); if (!b) return; if (el.dataset.focus === b.dataset.m) delete el.dataset.focus; else el.dataset.focus = b.dataset.m; who.querySelectorAll("[data-m]").forEach(x => x.setAttribute("aria-pressed", x.dataset.m === el.dataset.focus)); });
  return el;
}
const K = Object.fromEntries(["paper", "rule", "strong", "muted", "baseline", "qwen", "mimo", "grpo", "form-ink"].map(n => [n.replace("form-", ""), `var(--${n})`]));

/* Rewrites only what changed, so bars, points and labels move to their new value instead of being redrawn. */
function morph(host, html) {
  const t = document.createElement("div"); t.innerHTML = html; sync(host, t);
}
function sync(a, b) {
  const old = [...a.childNodes], fresh = [...b.childNodes];
  fresh.forEach((n, i) => {
    const o = old[i];
    if (!o) a.append(n);
    else if (o.nodeName !== n.nodeName) o.replaceWith(n);
    else if (n.nodeType === 3) { if (o.data !== n.data) o.data = n.data; }
    else {
      for (const { name } of [...o.attributes]) if (!n.hasAttribute(name)) o.removeAttribute(name);
      for (const { name, value } of n.attributes) if (o.getAttribute(name) !== value) o.setAttribute(name, value);
      sync(o, n);
    }
  });
  old.slice(fresh.length).forEach(n => n.remove());
}
/* The presenter's path through one slide: the arrow key applies these states in turn before it leaves the slide. */
const beats = (body, list) => { body.beats = list; body.at = 0; };
const mark = (body, i) => { body.at = i; if (live) dock(); };
const tell = (body, ctl, keys) => { beats(body, keys.map(k => () => ctl.set(k))); ctl.heard = k => { const i = keys.indexOf(k); if (i >= 0) mark(body, i); }; };

/* ---------------------------------------------------------------- content shared by two steps */
const QUESTIONS = [
  ["CH1", "Chẩn đoán", "Những câu trả lời chưa đạt mắc lỗi gì, và bao nhiêu phần đến từ cách đo thay vì từ năng lực của mô hình?",
    "Hơn một nửa số câu đọc hiểu bị so khớp chữ (EM) chấm sai vẫn đúng nghĩa.", "4C"],
  ["CH2", "Phục hồi", "Suy luận từng bước và văn bản truy xuất sửa đúng bao nhiêu câu, làm sai bao nhiêu câu, với chi phí nào?",
    "Can thiệp có ích hay không tùy vào thứ mà câu hỏi còn thiếu.", "4D"],
  ["CH3", "Điều phối", "Chỉ hỏi lại những câu mô hình chưa chắc có hơn một cách hỏi cố định không, và tốn thêm bao nhiêu?",
    "Vòng tự sửa hơn hỏi thẳng, nhưng tốn nhiều token hơn CoT cho mọi câu.", "4H"],
  ["CH4", "Agent và harness", "Khi mô hình tự tra văn bản luật bằng công cụ, kết quả có phụ thuộc vào harness không?",
    "Kết quả của agent phụ thuộc vào harness, và mức phụ thuộc đổi theo mô hình và cách chấm.", "5C"],
  ["CH5", "Tự sửa harness", "Một mô hình nhỏ cỡ 9B có tự sinh được bản sửa harness vượt mức nhiễu giữa các lần chạy không?",
    "Bản vá dễ áp dụng hơn sau huấn luyện, nhưng điểm chưa vượt ngưỡng nhiễu.", "6C"],
];

/* ---------------------------------------------------------------- the steps */
const STEPS = [];
const step = (ch, title, lede, source, build) => STEPS.push({ ch, title, lede, source, build });

/* 0 */
step(0, "Mở đầu", "", "", body => {
  const q = X.loop.find(i => i.id === "49-0004");
  const cover = make("div", "cover", `<div><h1>Khảo sát và đánh giá khoảng trống tri thức tiếng Việt trên các mô hình ngôn ngữ lớn</h1>
    <p class="sub">Tối ưu hóa bằng lớp điều phối và tăng cường suy luận</p>
    <dl class="who"><dt>Sinh viên</dt><dd>Nguyễn Thanh Tùng<br>Nguyễn Quang Tùng</dd><dt>Giảng viên hướng dẫn</dt><dd>PGS. TS. Lê Kim Hùng</dd>
    <dt>Đơn vị</dt><dd>Trường Đại học Công nghệ Thông tin, <span style="white-space:nowrap">ĐHQG-HCM</span><br>Khoa Mạng máy tính và Truyền thông</dd></dl>
    </div>`);
  const card = make("div", "paper", `<p class="quiet" style="margin-bottom:.6rem">Một câu thật trong VMLU. Bạn chọn đáp án nào?</p><p class="q">${esc(q.question)}</p>`);
  const opts = make("div", "opts");
  const reveal = make("div", "reveal"); reveal.hidden = true;
  q.options.forEach(o => {
    const b = make("button", "opt", `<span class="o">${letters(o)}</span><span>${esc(o.slice(3))}</span>`); b.type = "button";
    b.addEventListener("click", () => { mark(body, 1); answer(b, o); });
    opts.append(b);
  });
  function answer(b, o) {
      opts.querySelectorAll(".opt").forEach(e => { e.classList.toggle("mine", e === b); e.querySelector(".mark")?.remove(); });
      const right = opts.children["ABC".indexOf(q.gold)];
      right.lastElementChild.insertAdjacentHTML("beforeend", '<span class="mark good">✓ đáp án chuẩn</span>');
      reveal.innerHTML = `<ol>${!o ? "" : `<li><span>Bạn</span><span>${letters(o) === q.gold ? '<b class="good">✓ Đúng</b>' : '<b class="bad">✗ Chưa đúng</b>'}, chọn ${letters(o)}</span></li>`}
        <li><span>Qwen, hỏi thẳng</span><span><b class="bad">✗ Chọn ${q.direct}</b>, xác suất ${vn(100 * q.confidence)}%, nên bị coi là chưa chắc</span></li>
        <li><span>Qwen, vòng tự sửa</span><span><b class="good">✓ Chọn ${q.final}</b> sau ba lần suy luận từng bước: ${q.cot.join(", ")}</span></li></ol>
        `;
      reveal.hidden = false;
  }
  beats(body, [() => { reveal.hidden = true; opts.querySelectorAll(".opt").forEach(e => { e.classList.remove("mine"); e.querySelector(".mark")?.remove(); }); }, () => answer()]);
  card.append(opts, reveal); cover.append(card); body.append(cover);
});

/* 1 */
step(1, "Một điểm số không cho biết vì sao câu trả lời sai và sửa bằng cách nào",
  "Qwen3.5-9B đạt 67,1% trên VMLU valid khi chỉ hỏi thẳng. Con số này đủ để xếp hạng, nhưng có bốn khó khăn khi muốn tìm nguyên nhân. Khóa luận có bằng chứng cho từng khó khăn.",
  "Mục 1.1 và 1.2", body => {
    body.append(make("div", "tiles two-up",
      tile("1", "So khớp chữ dễ chấm sai câu đúng nghĩa", `<p>590 câu đọc hiểu bị EM chấm sai</p><div class="split"><i class="good-bg" style="flex:345" ${tip("345 câu vẫn đúng nghĩa")}>345 câu vẫn đúng nghĩa</i><i style="flex:245" ${tip("245 câu sai thật")}>245 câu sai</i></div>`, "4C")
      + tile("2", "Đáp án chuẩn có thể sai hoặc lỗi thời", `<p>60 câu rà soát thủ công, 8 câu có đáp án chuẩn đáng nghi</p><div class="skillset">${'<i class="sus"></i>'.repeat(8)}${"<i></i>".repeat(52)}</div>`, "4C")
      + tile("3", "Mô hình nhỏ thiếu kiến thức chuyên ngành", `<p>Qwen trên 134 câu Legal MC, độ chính xác %</p>${bar("Chỉ có câu hỏi", "", 85.1, "85,1")}${bar("Kèm điều luật đúng", "qwen", 92.9, "92,9")}`, "4F")
      + tile("4", "Kết quả phụ thuộc điều kiện chạy", `<p>Chỉ đổi harness từ dsh sang omp, điểm trắc nghiệm luật thay đổi</p>${dv("Qwen", "qwen", -8.94, 10, "−8,94")}${dv("MiMo", "mimo", 5.69, 10, "+5,69")}`, "5C")));
    body.append(make("p", "say", "Câu hỏi thực tế với mô hình nhỏ chạy trên hạ tầng hạn chế: <b>tăng cường suy luận khi nào có ích, khi nào có hại, và chi phí ra sao?</b>"));
  });
step(1, "Năm câu hỏi nghiên cứu, từ chẩn đoán lỗi đến tự sửa harness",
  "Chọn một câu hỏi để xem nội dung và câu trả lời ngắn. CH2 mở ra hai hướng: suy luận từng bước dẫn tới CH3, văn bản pháp luật dẫn tới CH4.",
  "Mục 1.4", body => {
    const where = ["Chương 4", "Chương 4", "Chương 4", "Chương 5", "Chương 6"], flow = make("div", "flow five"), pane = make("div", "answer");
    const pick = i => {
      flow.querySelectorAll(".node").forEach((e, k) => e.setAttribute("aria-pressed", k === i));
      const [, , q, a, c] = QUESTIONS[i]; mark(body, i); pane.innerHTML = `<p class="ask">${q}</p><p class="reply"><b>${a}</b></p>${go(c)}`;
    };
    QUESTIONS.forEach((x, i) => { const b = make("button", "node", `<span>${where[i]}</span><em>${x[0]}</em><strong>${x[1]}</strong>`); b.type = "button"; b.addEventListener("click", () => pick(i)); flow.append(b); });
    body.append(flow, pane); beats(body, QUESTIONS.map((x, i) => () => pick(i))); pick(0);
  });
/* 2 */
step(2, "Các khái niệm cần nắm trước khi xem kết quả",
  "Khóa luận chỉ thay đổi cách hỏi và phần mềm bao quanh mô hình; trọng số của mô hình trả lời được giữ nguyên.",
  "Mục 2.1, 2.4–2.6 và 3.5", body => {
    const defs = [
      [["Câu hỏi", "!“Chỉ đưa ra chữ cái”", "Mô hình", "?B"], "Hỏi thẳng", "Chỉ yêu cầu đáp án: một chữ cái ở trắc nghiệm, một cụm từ hoặc con số ngắn ở đọc hiểu. Đây là mốc so sánh của mọi thí nghiệm.", "Câu lệnh", "Chỉ đưa ra chữ cái đứng trước câu trả lời đúng (A, B, C, D hoặc E) của câu hỏi trắc nghiệm sau: …"],
      [["Câu hỏi", "!“Phân rã thành các bước nhỏ”", "Mô hình", "Bước 1, bước 2, …", "?Đáp án: B"], "CoT, suy luận từng bước", "Giữ nguyên câu hỏi, chỉ thêm chỉ dẫn suy luận từng bước rồi ghi đáp án ở dòng cuối. CoT là một chỉ dẫn trong câu lệnh, không phải chế độ suy nghĩ của mô hình.", "Câu lệnh", "Trả lời câu hỏi trắc nghiệm sau. Hãy phân rã bài toán thành các bước nhỏ, kiểm tra từng bước dựa trên thông tin đã cho trong đề, rồi kết luận. Dòng cuối cùng của câu trả lời phải đúng một dòng có dạng “Đáp án: X”…"],
      [["Hỏi thẳng", "!Chưa chắc", "CoT một lần", "!Vẫn lệch", "CoT thêm hai lần", "?Lấy đa số"], "Vòng tự sửa", "Hỏi thẳng trước. Nếu mô hình chưa chắc thì hỏi CoT một lần. Nếu các câu trả lời vẫn lệch nhau thì hỏi CoT thêm hai lần và lấy đa số.", "Thế nào là chắc", "Với trắc nghiệm của Qwen: xác suất của chữ cái được chọn từ 0,80 trở lên. Với MiMo và câu đọc hiểu: hai lần hỏi thẳng cho cùng một đáp án."],
      [["Câu hỏi", "!BM25 xếp hạng văn bản", "Đoạn xếp đầu và câu hỏi", "Mô hình", "?B"], "Truy xuất BM25", "Xếp hạng các đoạn văn bản theo mức trùng từ với câu hỏi, rồi đặt những đoạn xếp đầu trước câu hỏi. Mô hình trả lời với phần văn bản đó.", "Mốc đối chiếu", "Đặt đúng điều luật quyết định đáp án trước câu hỏi. Điều luật này do một agent đã biết đáp án chọn, nên chỉ dùng làm mức trần."],
      [["Câu hỏi", "!Harness: chỉ dẫn và công cụ", "Mô hình gọi glob, grep, read", "Văn bản tìm được", "?B"], "Agent và harness", "Agent là mô hình tự gọi công cụ để tìm và đọc tệp. Harness là phần mềm bao quanh mô hình: nó quyết định mô hình thấy gì và nhận chỉ dẫn gì.", "Hai harness được so", "DeepSeek Harness (dsh) và Oh My Pi (omp), cùng ba công cụ glob, grep và read trên cùng một thư mục."],
      [["Câu hỏi, đáp án chuẩn, câu trả lời", "!Giám khảo đọc", "?Đúng, đúng một phần hoặc sai"], "Chấm theo nghĩa", "Claude Opus 5.6 đọc câu hỏi, đáp án chuẩn và câu trả lời, rồi xếp đúng, đúng một phần hoặc sai. Chỉ mức đúng được tính điểm. Giám khảo không biết câu trả lời đến từ mô hình hay cách hỏi nào.", "Lưu ý", "Cách chấm này được chọn sau khi đã có kết quả theo thước đo đăng ký, nên mọi kiểm định trên điểm theo nghĩa đều là thăm dò."],
      [["p gốc của từng phép so", "!Nâng theo số phép so", "p sau Holm", "?Nhỏ hơn 0,05: có ý nghĩa"], "p sau Holm", "p gốc cho biết một chênh lệch lớn như vậy dễ xảy ra đến mức nào nếu hai cách thật ra như nhau. Khi so nhiều phép cùng lúc, dễ gặp một kết quả đẹp do may rủi, nên hiệu chỉnh Holm nâng p lên.", "Cách kết luận", "Khóa luận báo p gốc, rồi p sau Holm, rồi kết luận. Một chênh lệch có ý nghĩa thống kê khi p sau Holm nhỏ hơn 0,05."],
    ];
    const two = make("div", "two"), pane = make("div", "def");
    const show = i => { const [flow, t, d, k, e] = defs[i]; pane.innerHTML = `<h3>${t}</h3>${pipe(flow)}<p>${d}</p><div class="eg"><b>${k}</b>${e}</div>`; };
    two.append(choice("Khái niệm", defs.map((d, i) => [i, d[1]]), 0, show, "pick"), pane); show(0); body.append(two);
  });
step(2, "Bốn khoảng trống của các nghiên cứu trước dẫn tới các câu hỏi của khóa luận",
  "Mỗi hàng đi từ điều đã có, tới phần còn thiếu, tới việc khóa luận làm.", "Mục 2.7", body => {
    const gaps = [
      ["Chưa có khung nối từng câu sai với nguyên nhân và cách sửa trên benchmark tiếng Việt", "Các benchmark tiếng Việt đã phủ nhiều miền nhưng chỉ báo điểm ở mức bộ dữ liệu.", "Lưu kết quả từng câu của mọi lượt chạy, rà soát thủ công 60 câu.", "CH1", "4C"],
      ["Chưa ai đo trên tiếng Việt xem so khớp chữ làm mất bao nhiêu điểm", "Nhóm tác giả VMLU đã dùng mô hình lớn làm giám khảo thay cho so khớp chữ ở phần đọc hiểu.", "Chấm theo nghĩa toàn bộ câu đọc hiểu rồi so với EM trên cùng câu trả lời.", "CH1", "4B"],
      ["Tác động của can thiệp chưa được so với mức dao động khi hỏi lại y nguyên; chưa ai chỉ đổi harness mà giữ nguyên mô hình và công cụ", "Người ta đã biết hai lượt chạy giống hệt nhau vẫn cho kết quả khác nhau, và agent nhạy với giao diện công cụ.", "Đo đồng thời phần sửa đúng, phần làm sai, chi phí, và đặt cạnh mức dao động. So hai harness trên cùng câu hỏi.", "CH2, CH4", "4E"],
      ["Điều phối theo độ chắc chưa được so với cách hỏi cố định tốt nhất", "Các hệ như Adaptive-RAG chủ yếu được đánh giá trên tiếng Anh và so với từng chiến lược đơn lẻ.", "Đánh giá vòng tự sửa trên câu chưa dùng để thiết kế, tính đủ chi phí token.", "CH3", "4H"],
    ];
    body.append(make("div", "chain", `<p>Đã có</p><p>Còn thiếu</p><p>Khóa luận làm thêm</p>` + gaps.map(([miss, had, now, ch, c]) => `<div>${had}</div><div class="hot">${miss}</div><div>${now}<br><span class="k">${ch}</span> ${go(c)}</div>`).join("")));
  });

/* 3 */
step(3, "Hơn 68 nghìn câu trả lời, đi theo một quy trình sáu bước",
  "Các bước xếp theo thứ tự trình bày: kết quả về CoT dẫn tới vòng tự sửa, kết quả về bằng chứng pháp luật dẫn tới phần agent. Chọn một bước để xem số câu hỏi và số câu trả lời.",
  "Mục 3.1, Hình 3.1. Bước tự sửa harness (CH5) thuộc Phần B và không nằm trong 68 nghìn câu này.", body => {
    const nodes = [
      ["Mốc", "Đánh giá cơ sở", 8172, "2.043 câu của sáu bộ × 4 mô hình. Mỗi mô hình được hỏi thẳng một lượt, không dùng công cụ.", "4A"],
      ["CH1", "Tách lỗi mô hình và lỗi cách đo", 432, "Chấm theo nghĩa các câu đọc hiểu, đo dao động khi hỏi lại, và rà soát thủ công 60 câu. Đợt hỏi lại 60 câu này có 432 câu trả lời.", "4B"],
      ["CH2", "CoT so với hỏi thẳng", 4956, "1.239 câu của tập thiết kế × 2 cách hỏi × 2 lượt, trên Qwen. Phần của MiMo lấy lại từ thí nghiệm vòng tự sửa nên không đếm thêm.", "4D"],
      ["CH2", "Bằng chứng pháp luật", 1388, "134 câu Legal MC, hỏi kèm điều luật đúng, kèm đoạn luật do BM25 tìm, hoặc để Qwen tự chọn đoạn luật.", "4F"],
      ["CH3", "Vòng tự sửa", 24958, "(603 câu mới + 2.043 câu của sáu bộ + 9.833 câu VMLU test) × 2 mô hình. Mỗi câu hỏi chỉ tính một câu trả lời cuối cho mỗi mô hình.", "4H"],
      ["CH4", "Agent trong hai harness", 28980, "646 câu luật và 400 câu Reading-400, ba mô hình, 2 đến 4 lượt mỗi nhánh.", "5A"],
    ];
    const total = nodes.reduce((s, n) => s + n[2], 0);
    const flow = make("div", "flow"), share = make("div", "share"), say = make("p", "say");
    const pick = i => {
      flow.querySelectorAll(".node").forEach((e, k) => e.setAttribute("aria-pressed", k === i));
      share.querySelectorAll("i").forEach((e, k) => e.classList.toggle("on", k === i));
      const n = nodes[i]; say.innerHTML = `<b>${n[1]}: ${vn(n[2], 0)} câu trả lời, ${vn(100 * n[2] / total)}% tổng số.</b> ${n[3]} ${go(n[4])}`;
    };
    nodes.forEach((n, i) => {
      const b = make("button", "node", `<span>${n[0]}</span><strong>${n[1]}</strong><em>${vn(n[2], 0)}</em><small>câu trả lời</small>`); b.type = "button";
      b.addEventListener("click", () => pick(i)); flow.append(b);
      share.append(make("i")); share.lastChild.style.flex = n[2]; share.lastChild.dataset.tip = `${n[1]}: ${vn(n[2], 0)} câu trả lời`;
    });
    const low = make("div", "cols low"); low.append(say, make("ul", "points", `<li>Trước lượt gọi đầu tiên, mỗi điều kiện chạy được ghi vào một thẻ đo lường: mô hình, câu lệnh, bộ chấm, phép so sánh chính và quy tắc kết luận.</li>
      <li>Vòng tự sửa được khóa quy tắc trước khi đánh giá đúng một lần trên dữ liệu chưa dùng khi thiết kế.</li>
      <li>Chỉ lượt lỗi kỹ thuật mới được gửi lại. Lượt đã xong được giữ nguyên, kể cả khi không trích được đáp án.</li>`));
    body.append(flow, share, low); pick(0);
  });
step(3, "Chẩn đoán trên dữ liệu có đáp án, đánh giá cuối trên dữ liệu chưa dùng",
  "Chọn một thí nghiệm để xem nó lấy câu hỏi từ bộ nào. Đường càng dày thì càng nhiều câu.", "Mục 3.3, 3.4 và 5.2.1", body => {
    const S = [["VMLU valid", "trắc nghiệm, 58 môn"], ["Legal MC", "trắc nghiệm pháp luật"], ["Legal NLI", "suy luận pháp luật"], ["Vi-SQuAD", "đọc hiểu trích đoạn"], ["Vi-DROP", "đọc hiểu, đếm và tính"],
      ["ViBidLQA", "hỏi đáp Luật Đấu thầu"], ["Câu luật VMLU", "trắc nghiệm"], ["VMLU dev và VM14K", "chưa dùng khi thiết kế"], ["VMLU test", "chưa dùng khi thiết kế"]];
    const E = [["base", "Đánh giá cơ sở", "4 mô hình", [744, 146, 150, 200, 200, 603, 0, 0, 0]], ["cot", "CoT so với hỏi thẳng", "Qwen và MiMo", [0, 134, 138, 188, 188, 591, 0, 0, 0]], ["law", "Bằng chứng pháp luật", "Qwen", [0, 134, 0, 0, 0, 0, 0, 0, 0]],
      ["loop", "Vòng tự sửa", "Qwen và MiMo", [744, 146, 150, 200, 200, 603, 0, 603, 9833]], ["agent", "Agent trong hai harness", "Qwen, MiMo và Muse", [0, 134, 0, 200, 200, 400, 112, 0, 0]]];
    const ly = i => 28 + i * 47, ry = i => 60 + i * 80, host = make("div", "scroll graph");
    const pick = key => {
      const links = E.flatMap(([k, name, , ns], j) => ns.map((n, i) => n && { on: key === "all" || key === k, d: `<path d="M300,${ly(i)} C500,${ly(i)} 500,${ry(j)} 690,${ry(j)}" stroke-width="${(1.5 + Math.sqrt(n) / 11).toFixed(1)}" ${tip(`${S[i][0]} vào ${name}: ${vn(n, 0)} câu`)}/>` })).filter(Boolean);
      const sel = E.find(e => e[0] === key);
      host.innerHTML = `<svg viewBox="70 4 850 422" role="img" aria-label="Bộ dữ liệu đi vào từng thí nghiệm"><g class="off">${links.filter(l => !l.on).map(l => l.d).join("")}</g><g class="${key === "all" ? "all" : "on"}">${links.filter(l => l.on).map(l => l.d).join("")}</g>
        ${S.map(([n, t], i) => { const c = sel ? sel[3][i] : -1; return `<g class="${c === 0 ? "dim" : ""}${i > 6 ? " fresh" : ""}"><text class="v" x="222" y="${ly(i) - 1}" text-anchor="end">${n}</text><text x="222" y="${ly(i) + 15}" text-anchor="end">${t}</text>${c > 0 ? `<text class="c" x="286" y="${ly(i) + 6}" text-anchor="end">${vn(c, 0)}</text>` : ""}<circle cx="300" cy="${ly(i)}" r="4"/></g>`; }).join("")}
        ${E.map(([k, n, m, ns], j) => `<g class="exp${key === "all" || key === k ? "" : " dim"}" data-exp="${k}"><circle cx="690" cy="${ry(j)}" r="5"/><text class="v" x="706" y="${ry(j) - 2}">${n}</text><text x="706" y="${ry(j) + 15}">${vn(ns.reduce((a, b) => a + b, 0), 0)} câu; ${m}</text></g>`).join("")}</svg>`;
    };
    const ctl = choice("Thí nghiệm", [["all", "Tất cả"], ["base", "Đánh giá cơ sở"], ["cot", "CoT"], ["law", "Bằng chứng luật"], ["loop", "Vòng tự sửa"], ["agent", "Agent"]], "all", pick);
    host.addEventListener("click", e => { const g = e.target.closest("[data-exp]"); if (g) ctl.querySelectorAll("button")[1 + E.findIndex(x => x[0] === g.dataset.exp)].click(); });
    const row = make("div", "beside"); row.append(host); body.append(ctl, row); tell(body, ctl, ["all", "loop"]); pick("all");
    row.append(make("div", "roles", [["qwen", "Qwen3.5-9B", "Mô hình chính, bản Q4_K_M, chạy không suy nghĩ vì endpoint không cho bật"], ["mimo", "MiMo-V2.6-Flash", "Đối chiếu, MoE khoảng 310 tỷ tham số, có suy nghĩ ẩn"], ["muse", "Muse Spark 1.3", "Đối chứng ở đánh giá cơ sở và phần agent"], ["mimo25", "MiMo V2.5", "Chỉ ở đánh giá cơ sở"], ["ink", "Claude Opus 5.6", "Giám khảo chấm đọc hiểu, không trả lời câu hỏi"]]
      .map(([c, n, t]) => `<div class="${c}"><b>${n}</b><span>${t}</span></div>`).join("")));
  });
step(3, "Vòng tự sửa chỉ hỏi lại khi mô hình chưa chắc",
  "Chọn một câu thật trong VMLU dev rồi cho Qwen3.5-9B trả lời từng bước. Xác suất, đáp án và lập luận là bản ghi của lượt chạy, không chạy lại mô hình.",
  "Mục 3.9, Hình 3.2. Năm câu được chọn để minh họa năm tình huống, không đại diện cho tỉ lệ thật; tỉ lệ thật ở slide 4H.", body => {
    const cases = [["22-0004", "Chắc và đúng"], ["25-0003", "Chưa chắc, CoT đồng ý"], ["49-0004", "Sửa đúng"], ["46-0001", "Làm sai"], ["49-0002", "Chắc nhưng sai"]];
    const why = {
      "22-0004": "Xác suất vượt ngưỡng nên vòng dừng ngay ở bước 1 và gần như không tốn thêm token.",
      "25-0003": "Mô hình chưa chắc, nhưng CoT cho cùng đáp án nên vòng giữ đáp án ban đầu.",
      "49-0004": "CoT lệch với hỏi thẳng, nên vòng hỏi thêm hai lần rồi lấy đa số. Đáp án sai được sửa đúng.",
      "46-0001": "Đáp án ban đầu đúng nhưng chưa chắc; hai trong ba lần CoT lập luận sai. Vòng tự sửa làm sai 21 câu như vậy trong 603 câu mới của Qwen, và sửa đúng 65 câu.",
      "49-0002": "Mô hình sai mà vẫn rất chắc, nên vòng không hỏi lại. Đây là giới hạn của việc dựa vào độ chắc.",
    };
    const box = make("div", "replay grow"); let item, shown, open;
    const to = k => { shown = k; open = undefined; draw(); };
    const draw = () => {
      const i = item, last = shown >= i.rounds, done = last;
      mark(body, shown);
      const probs = i.options.map(o => {
        const l = letters(o), p = 100 * (i.probs[l] || 0), mark = done && l === i.gold ? '<span class="mark good">✓ đáp án chuẩn</span>' : "";
        return `<div class="opt prob${shown && l === i.direct ? " mine" : ""}"><span class="o">${l}</span><span>${esc(o.slice(3))}${mark}</span>${shown ? `<span class="pbar" ${tip(`Xác suất của ${l}: ${vn(p)}%. Vạch đứt là ngưỡng 80%.`)}><i style="width:${p}%"></i><b></b><span>${vn(p)}%</span></span>` : "<span></span>"}</div>`;
      }).join("");
      const think = k => `<button class="go think" type="button" data-k="${k}" aria-pressed="${open === k}">${open === k ? "Đóng" : "Xem"} lập luận lần ${k + 1}</button> `;
      const rung = (n, head, live, text) => `<li class="rung ${live ? "live" : "wait"}"><h3>Bước ${n}. ${head}</h3>${live ? text : `<p>${shown >= i.rounds ? "Không cần tới." : "Chưa tới."}</p>`}</li>`;
      const sure = i.confidence >= .8;
      const total = i.tokens.slice(0, i.rounds === 1 ? 1 : i.rounds === 2 ? 2 : 4).reduce((a, b) => a + b, 0);
      box.innerHTML = `<div><div class="paper"><p class="q">${esc(i.question)}</p><div class="opts">${probs}</div></div><div class="btns"></div>${open === undefined ? "" : `<h3 class="cot-head">Lập luận lần ${open + 1}, chọn ${i.cot[open]}</h3><pre class="cot" tabindex="0">${esc(i.cot_text[open])}</pre>`}</div>
        <ol class="ladder">${rung(1, "Hỏi thẳng và đọc xác suất", shown >= 1, `<p>Chọn ${i.direct} với xác suất ${vn(100 * i.confidence)}%. ${sure ? "Đủ chắc, vòng dừng ở đây." : "Dưới 80%, nên hỏi lại."}</p>`)}
        ${rung(2, "Hỏi CoT một lần", shown >= 2, `<p>CoT chọn ${i.cot[0]}. ${i.cot[0] === i.direct ? "Trùng với hỏi thẳng, giữ đáp án này." : `Lệch với hỏi thẳng (${i.direct}), nên hỏi tiếp.`}</p>${think(0)}`)}
        ${rung(3, "Hỏi CoT thêm hai lần, lấy đa số", shown >= 3, `<p>Ba lần CoT: ${i.cot.join(", ")}. Đa số là ${i.final}.</p>${think(1)}${think(2)}`)}</ol>`;
      const btns = box.querySelector(".btns"), b = make("button", "act" + (done ? " plain" : ""), !shown ? "Cho Qwen trả lời" : done ? "Xem lại từ đầu" : "Hỏi tiếp"); b.type = "button";
      b.addEventListener("click", () => { to(done ? 0 : shown + 1); box.querySelector(".btns .act").focus({ preventScroll: true }); });
      btns.append(b);
      box.querySelectorAll(".think").forEach(t => t.addEventListener("click", () => { const k = Number(t.dataset.k); open = open === k ? undefined : k; draw(); box.querySelector(`[data-k="${k}"]`).focus({ preventScroll: true }); }));
      if (done) {
        const ok = i.final === i.gold, li = make("li", `verdict ${ok ? "ok" : "no"}`, `<p><b class="${ok ? "good" : "bad"}">${ok ? "✓ Đúng" : "✗ Sai"}</b>: đáp án cuối ${i.final}, đáp án chuẩn ${i.gold}. Tốn ${vn(total, 0)} token; chỉ hỏi thẳng tốn ${i.tokens[0]}.</p><p>${why[i.id]}</p>`);
        box.querySelector(".ladder").append(li);
      }
    };
    const pick = id => { item = X.loop.find(e => e.id === id); beats(body, Array.from({ length: item.rounds + 1 }, (_, k) => () => to(k))); to(0); };
    body.append(choice("Tình huống", cases, "49-0004", pick), box); pick("49-0004");
  });

/* 4 */
step(4, "Không mô hình nào dẫn đầu ở mọi bộ; Qwen còn khoảng trống lớn nhất ở Vi-DROP",
  "Bốn mô hình được hỏi thẳng cùng 2.043 câu. Trắc nghiệm tính độ chính xác, đọc hiểu tính tỉ lệ đúng theo nghĩa.",
  "Mục 4.1, Hình 4.1 và 4.2. Hạng xếp theo điểm đo được, chưa kiểm định chênh lệch giữa các mô hình", body => {
    const keys = ["qwen", "mimo", "muse", "mimo25"], host = make("div"), say = make("div");
    const rank = rankBoard({ keys, lo: 50, hi: 100, step: 10, heads: ["Hạng nhất", "Hạng nhì", "Còn lại"], unit: "bộ" });
    const notes = {
      score: `<ul class="points"><li><b>Mỗi mô hình đều đứng nhất ở ít nhất một bộ;</b> Qwen đứng nhất ở Legal NLI với 92,7%.</li><li><b>Qwen còn nhiều khoảng trống nhất,</b> rõ nhất ở Vi-DROP: 60,5% so với 90,5–94,5% của ba mô hình có suy nghĩ ẩn. Vì vậy các mục sau dùng Qwen làm mô hình chính.</li></ul>`,
      format: `<ul class="points"><li>Tỉ lệ câu trả lời đúng định dạng câu lệnh yêu cầu: một chữ cái ở trắc nghiệm, một dòng ngắn ở đọc hiểu.</li><li><b>Sai định dạng không đồng nghĩa với sai đáp án:</b> ở Vi-DROP, hai mô hình MiMo chỉ tuân thủ 52,5–63,0% vì hay viết thêm phép tính, nhưng vẫn trả lời đúng hơn 90% số câu.</li></ul>`,
    };
    const shuffle = `<div class="stackrows"><div><h3>Trước và sau khi tráo thứ tự lựa chọn của 146 câu Legal MC</h3><div class="bars" style="--lab:7rem">${bar("Thứ tự gốc", "qwen", 89.04, "89,0")}${bar("Sau khi tráo", "qwen", 89.04, "89,0")}</div></div>
      <div><h3>Qwen chọn theo nội dung hay theo chữ cái?</h3><div class="bars" style="--lab:11rem">${bar("Vẫn chọn cùng nội dung", "qwen", 100 * 126 / 146, "126 câu")}${bar("Giữ chữ cái, đổi nội dung", "", 100 * 4 / 146, "4 câu")}</div></div></div>`, shuffleNote = `<ul class="points"><li>Ở Legal MC, 62% đáp án chuẩn là A, nên một mô hình quen chọn A có thể đạt điểm cao mà không hiểu câu hỏi.</li><li>Điểm giữ nguyên sau khi tráo (p gốc 1,0, không có ý nghĩa), nên điểm Legal MC của Qwen không do thiên vị chữ cái. Thí nghiệm chỉ phát hiện được chênh lệch từ khoảng 5,5 điểm trở lên.</li></ul>`;
    const pick = m => {
      if (m === "shuffle") { host.innerHTML = shuffle; say.innerHTML = shuffleNote; return; }
      if (!rank.isConnected) host.replaceChildren(rank);
      rank.draw(D.baseline.sets.map(s => ({ name: s.name, sub: `${s.n} câu`, v: s[m] })));
      say.innerHTML = notes[m];
    };
    const c = choice("Xem", [["score", "Điểm, %"], ["format", "Đúng định dạng, %"], ["shuffle", "Thiên vị vị trí đáp án"]], "score", pick);
    body.append(c, host, say); tell(body, c, ["score", "format", "shuffle"]); pick("score");
  });
step(4, "Thử làm giám khảo: so khớp chữ và chấm theo nghĩa cho hai kết quả khác nhau",
  "Sáu câu trả lời thật của Qwen, đều bị EM chấm sai. Bạn chấm trước, rồi so với giám khảo và hai thước đo đếm chữ.",
  "Mục 3.5.3 và 4.2. Sáu câu được chọn để minh họa; tỉ lệ trên cả 967 câu ở slide 4C.", body => {
    const SET = { "vi-drop-200": "Vi-DROP", "bidlqa-test": "ViBidLQA", "vi-squad-200": "Vi-SQuAD" };
    const LABEL = { correct: ["Đúng", "good", "✓"], partial: ["Đúng một phần, không tính điểm", "bad", "✗"], incorrect: ["Sai", "bad", "✗"] };
    const box = make("div", "judge"), said = {}; let i = 0;
    const draw = () => {
      const q = X.judge[i], mine = said[i];
      box.innerHTML = `<div class="paper"><p class="quiet" style="margin-bottom:.5rem">Câu ${i + 1} trên ${X.judge.length}, bộ ${SET[q.dataset]}</p><p class="q">${esc(q.question)}</p>
        <dl class="ans"><dt>Đáp án chuẩn</dt><dd>${esc(q.gold)}</dd><dt>Qwen trả lời</dt><dd>${esc(q.answer)}</dd></dl></div><div></div>`;
      const right = box.lastChild;
      if (!mine) {
        right.append(make("h3", "", "Bạn chấm câu này thế nào?"));
        const btns = make("div", "btns"); btns.style.marginTop = 0;
        [["correct", "Đúng"], ["partial", "Đúng một phần"], ["incorrect", "Sai"]].forEach(([k, t]) => {
          const b = make("button", "act plain", t); b.type = "button"; b.addEventListener("click", () => { said[i] = k; draw(); }); btns.append(b);
        });
        right.append(btns); return;
      }
      const l = LABEL[q.label], same = Object.entries(said).filter(([k, v]) => X.judge[k].label === v).length;
      right.innerHTML = `<div class="scores"><div class="score"><span>EM, khớp chính xác</span><b class="bad">✗ 0 điểm</b></div>
        <div class="score"><span>Token-F1, trùng chữ</span><b>${q.f1} trên 100</b></div><div class="score"><span>Chấm theo nghĩa</span><b class="${l[1]}">${l[2]} ${l[0]}</b></div></div>
        <p class="say">${mine === q.label ? "Bạn chấm giống giám khảo." : "Bạn chấm khác giám khảo."} ${{ "8250": "Chỉ thừa hai chữ “phiên bản” mà EM cho 0 điểm và F1 mất một nửa.", "7429": "Trả lời ngược hẳn, nhưng F1 vẫn cho 50 điểm vì trùng chữ “hơn”.", "BIDLQA-T-0158": "Nêu đúng điều luật, viết thêm tên điều.", "301": "Hỏi cao hay thấp hơn, mô hình lại đưa một con số.", "2805": "Đúng ngày, chỉ thêm ngày theo lịch Julius.", "BIDLQA-T-0167": "Thiếu yếu tố “giá trị”, nhưng F1 vẫn cho 88 điểm." }[q.id]}</p>
        <p class="say quiet">Đã chấm ${Object.keys(said).length} câu, khớp giám khảo ${same} câu.</p>`;
      const btns = make("div", "btns"), b = make("button", "act", i + 1 < X.judge.length ? "Câu tiếp theo" : "Chấm lại từ đầu"); b.type = "button";
      b.addEventListener("click", () => { if (i + 1 < X.judge.length) i++; else { i = 0; Object.keys(said).forEach(k => delete said[k]); } draw(); });
      btns.append(b); right.append(btns);
    };
    body.append(box); draw();
  });
step(4, "58% số câu đọc hiểu bị EM chấm sai vẫn đúng nghĩa",
  "Mỗi ô tròn là một trong 967 câu đọc hiểu mà Qwen được hỏi thẳng. Đổi cách chấm để thấy 345 câu chuyển từ sai sang đúng.",
  "Mục 4.2. Điểm theo nghĩa do AI chấm, chưa có nhãn của người chấm để đối chiếu. 60 câu rà soát được chọn có chủ đích, nên 8/60 không phải tỉ lệ đáp án sai của benchmark.", body => {
    const m = D.meaning, big = make("p", "big"), key = make("ul", "key"), fields = make("div", "fields");
    const sets = [["Vi-SQuAD", "squad", 188, 148, 34], ["Vi-DROP", "drop", 188, 83, 23], ["ViBidLQA", "bidlqa", 591, 146, 288]];
    fields.innerHTML = sets.map(([n, k, all, em, lost]) => `<div style="flex:${all}"><div class="field-top"><h3>${n}<small>${all} câu</small></h3><p class="pct" data-k="${k}"></p></div><div class="field" role="img" aria-label="${n}: ${em} câu khớp chữ, ${lost} câu đúng nghĩa nhưng khác chữ, ${all - em - lost} câu sai">${'<i class="a"></i>'.repeat(em)}${'<i class="b"></i>'.repeat(lost)}${"<i></i>".repeat(all - em - lost)}</div></div>`).join("");
    const pick = v => {
      const by = v === "meaning"; fields.classList.toggle("meaning", by);
      big.innerHTML = `<b>${by ? "74,7%" : "39,0%"}</b><span>${by ? "trong 967 câu trả lời đúng theo nghĩa" : "trong 967 câu trả lời trùng khớp đáp án chuẩn"}</span>`;
      fields.querySelectorAll(".pct").forEach(e => { e.textContent = vn(m.by_set[v][e.dataset.k]) + "%"; });
      const ring = c => `<i class="sw" style="border-radius:50%;background:${c};border:1.5px solid ${c === "var(--paper)" ? "var(--bad)" : "var(--good)"}"></i>`;
      key.innerHTML = `<li>${ring("var(--good)")}EM chấm đúng: ${m.em_right}</li><li>${ring(by ? "var(--good-soft)" : "var(--paper)")}EM chấm sai, đúng nghĩa: ${m.lost}</li><li>${ring("var(--paper)")}Sai theo cả hai cách: ${m.wrong}</li>`;
    };
    const top = make("div", "topline"); const c = choice("Cách chấm", [["em", "So khớp chữ (EM)"], ["meaning", "Theo nghĩa"]], "em", pick); top.append(c, big, key); body.append(top, fields); tell(body, c, ["em", "meaning"]); pick("em");
    fields.querySelectorAll(".field").forEach(f => [...f.children].forEach((e, i) => { e.style.transitionDelay = `${Math.min(900, i * 2.2)}ms`; }));
    const small = (t, v, text) => `<div class="hb"><span>${t}</span><div class="hb-track" style="--v:${v}" ${tip(`${t}: ${text}`)}><i class="hb-fill"></i><b class="hb-val">${text}</b></div></div>`;
    body.append(make("div", "tiles three-up", `<section class="tile"><h3>Câu đổi kết quả khi hỏi lại y nguyên</h3><div class="bars" style="--lab:5.6rem">${small("Đọc hiểu", 12 * 5, "12,0%")}${small("Trắc nghiệm", 10.3 * 5, "10,3%")}</div></section>
      <section class="tile"><h3>60 câu rà soát, 8 đáp án đáng nghi</h3><div class="skillset">${'<i class="sus"></i>'.repeat(8)}${"<i></i>".repeat(52)}</div></section>
      <section class="tile"><h3>Giám khảo đọc lại 240 câu</h3><div class="bars" style="--lab:5.6rem">${small("Nhãn khớp", 98.8, "98,8%")}${small("Kappa", 95, "0,95")}</div></section>`));
  });
step(4, "CoT giúp Qwen rõ nhất ở câu cần tính toán, và không đổi kết quả của MiMo",
  "So hỏi thẳng với suy luận từng bước trên 1.239 câu của tập thiết kế. Điểm là trung bình hai lượt; số câu đổi kết quả đếm ở lượt 1.",
  "Mục 4.3, Hình 4.3. Kiểm định đọc hiểu theo nghĩa là thăm dò. Phần của MiMo lấy lại từ thí nghiệm vòng tự sửa.", body => {
    const host = make("div");
    const notes = {
      qwen: `<li><b>Vi-DROP:</b> từ 59,0% lên 89,9%; p gốc và p sau Holm nhỏ hơn 0,001, có ý nghĩa.</li><li><b>ViBidLQA:</b> hơn 3,0 điểm; p gốc 0,043, p sau Holm 0,087, không có ý nghĩa.</li><li><b>Trắc nghiệm luật:</b> CoT không giúp, vì điều còn thiếu là văn bản luật chứ không phải suy luận. ${go("4F", "Kiểm tra ở slide 4F")}</li><li><b>Chi phí:</b> 391 so với 6 token đầu ra ở Vi-DROP, 1.065 so với 2 ở Legal MC.</li>`,
      mimo: `<li><b>Đọc hiểu:</b> trên 967 câu, hỏi thẳng đúng 90,8% và CoT đúng 90,5%; p sau Holm của ba bộ đều từ 0,37 trở lên, không có ý nghĩa.</li><li><b>Giả thuyết:</b> MiMo có suy nghĩ ẩn nên đã tự suy luận khi được hỏi thẳng. Ở Vi-DROP, hỏi thẳng đã đúng 92,8%.</li>`,
    };
    const pick = m => {
      const rows = D.design[m], top = 70;
      morph(host, `<div class="cols"><div><h3>Điểm, % <small>và số câu của từng bộ</small></h3><ul class="key"><li><i class="sw ring ${m}"></i>Hỏi thẳng</li><li><i class="sw disc ${m}"></i>CoT</li></ul>
        <div style="--ticks:5;--lab:6.6rem">${rows.map(r => dumbbell({ ...r, name: `${r.name} <small>${r.n}</small>`, afterName: "CoT", met: m === "qwen" && r.name === "Vi-DROP" }, m, 50, 100)).join("")}${axis([50, 60, 70, 80, 90, 100], 50, 100)}</div></div>
        <div><h3>Số câu CoT làm đổi kết quả</h3><div class="flip head"><span></span><span class="l">✗ làm sai</span><span class="r">✓ sửa đúng</span></div>${
        rows.map(r => `<div class="flip" ${tip(`${r.name}: sửa đúng ${r.fixed} câu, làm sai ${r.broken} câu`)}><span>${r.name}</span><span class="l">${r.broken}<i style="width:${.82 * 100 * r.broken / top}%"></i></span><span class="r"><i style="width:${.82 * 100 * r.fixed / top}%"></i>${r.fixed}</span></div>`).join("")}</div></div>
        <ul class="points">${notes[m]}</ul>`);
    };
    const c = choice("Mô hình", [["qwen", NAME.qwen], ["mimo", NAME.mimo]], "qwen", pick);
    body.append(c, host); tell(body, c, ["qwen", "mimo"]); pick("qwen");
  });
step(4, "Phần CoT sửa đúng vượt xa mức may mắn khi chỉ hỏi lại",
  "Ở temperature 1,0, hỏi lại y nguyên cũng có thể đổi sai thành đúng. Vì vậy phải so CoT với chính việc hỏi lại, không chỉ với lượt đầu.",
  "Mục 4.3, 967 câu đọc hiểu của Qwen, chấm theo nghĩa", body => {
    const g = (title, n, a, b, word, note) => `<div><h3>${title}</h3><div class="bars" style="--lab:9rem">${bar("Hỏi bằng CoT", "qwen", 100 * a / n, `${a} câu`, `CoT ${word} ${a} trong ${n} câu, ${vn(100 * a / n)}%`)}${bar("Hỏi lại y nguyên", "", 100 * b / n, `${b} câu`, `Hỏi lại ${word} ${b} trong ${n} câu, ${vn(100 * b / n)}%`)}</div><p class="say">${note}</p></div>`;
    body.append(make("div", "cols", g("245 câu lượt đầu trả lời sai: bao nhiêu câu được sửa đúng?", 245, 131, 59, "sửa đúng", "Chênh lệch có ý nghĩa, p gốc nhỏ hơn 0,001. Hơn một nửa số câu sai được CoT sửa; nếu chỉ hỏi lại, con số này là một phần tư.")
      + g("722 câu lượt đầu trả lời đúng: bao nhiêu câu bị làm sai?", 722, 63, 57, "làm sai", "Hai mức gần nhau, p gốc 0,58, không có ý nghĩa. CoT chưa cho thấy tác hại lớn hơn dao động thường.")));
    body.append(make("ul", "points", `<li><b>Lợi ích lặp lại được:</b> 74 câu CoT đúng ở cả hai lượt còn hỏi thẳng sai ở cả hai; chiều ngược lại chỉ có 16 câu.</li><li><b>Riêng ViBidLQA,</b> số câu CoT làm sai (56) gần bằng số câu sửa đúng (61). Phần sai thêm nằm ở câu hỏi “điều nào, khoản nào”, nơi CoT hay trả lời nội dung thay vì số điều.</li>`));
  });
step(4, "Đúng điều luật nâng Qwen từ 85,1% lên 92,9%; đoạn BM25 gần như không giúp",
  "Thí nghiệm kiểm tra điều Legal MC còn thiếu có phải là văn bản luật không, và truy xuất từ khóa có lấy được phần thiếu đó không.",
  "Mục 4.4, Bảng 4.2. Điều luật đúng do một agent đã biết đáp án chọn, nên đây là mức trần.", body => {
    const host = make("div"), points = make("ul", "points", `<li><b>Có đúng điều luật vẫn chưa đủ:</b> ở nhóm từng sai, 8 trong 46 lượt vẫn sai, thường vì phải ghép nhiều điều luật hoặc vì câu hỏi không khớp hẳn với luật.</li><li>Để Qwen tự chọn tối đa hai trong mười kết quả đầu của BM25 cũng không giúp: 86,2% so với 86,6%.</li>`);
    const pick = s => {
      if (s === "item") { host.replaceChildren(demo); return; }
      const e = D.evidence[s];
      const pair = (t, v, name, test) => `<div><h3>${t}</h3><div class="bars" style="--lab:9rem">${bar("Hỏi thẳng", "", v[0], vn(v[0]))}${bar(name, "qwen", v[1], vn(v[1]))}</div><p class="say">${test}</p></div>`;
      if (demo.isConnected || !host.firstChild) host.replaceChildren(two); morph(two, `<div class="cols">${pair("Kèm điều luật đúng", e.oracle, "Kèm điều luật đúng", e.oracle_test)}${pair("Kèm hai đoạn luật BM25 xếp đầu", e.bm25, "Kèm đoạn BM25", e.bm25_test)}</div>`); host.append(points);
    };
    const q = X.legal, demo = make("div", "replay"), two = make("div");
    const card = make("div", "paper"), side = make("div");
    const law = w => {
      const said = w ? q.with_law : q.direct;
      card.innerHTML = `<p class="q">${esc(q.question)}</p><div class="opts">${q.options.map(o => `<div class="opt${said.includes(letters(o)) ? " mine" : ""}"><span class="o">${letters(o)}</span><span>${esc(o.slice(3))}${letters(o) === q.gold ? '<span class="mark good">✓ đáp án chuẩn</span>' : ""}</span></div>`).join("")}</div>`;
      const ok = said.every(l => l === q.gold);
      pane.innerHTML = `<div class="verdict ${ok ? "ok" : "no"}"><p><b class="${ok ? "good" : "bad"}">${ok ? "✓ Đúng" : "✗ Sai"} cả hai lượt</b>: Qwen chọn ${said.join(" rồi ")}.</p></div>${w ? `<div class="thoughts"><pre style="max-height:19rem">${esc(q.evidence)}</pre></div>` : '<p class="say">Đề bài không kèm văn bản luật nào. Mô hình phải tự nhớ Điều 32 của Luật Phòng, chống ma túy 2021.</p>'}`;
    };
    const pane = make("div"); side.append(choice("Đề bài", [[0, "Chỉ có câu hỏi"], [1, "Kèm Điều 32"]], 0, law), pane);
    demo.append(card, side); law(0);
    const c = choice("Xem", [["all", "Cả bộ, 134 câu"], ["wrong", "23 câu từng trả lời sai"], ["item", "Một câu thật"]], "all", pick);
    body.append(c, host); tell(body, c, ["all", "wrong", "item"]); pick("all");
  });
step(4, "Ngưỡng 0,80: chỉ hỏi lại 45,9% số câu mà gần bằng CoT cho mọi câu",
  "Kéo ngưỡng để xem đánh đổi trên 660 câu VMLU valid dùng để thiết kế. Câu có xác suất dưới ngưỡng được hỏi lại bằng một lần CoT.",
  "Mục 3.9. Đường cong tính lại từ dữ liệu thiết kế bằng đúng quy tắc đã đăng ký; ngưỡng được khóa trước khi đánh giá trên câu mới. Hỏi thẳng ở đây chạy ở temperature 0.", body => {
    const T = X.threshold, W = 640, H = 300, L = 40, R = 14, B = 34, lo = 68, hi = 82;
    const sx = t => L + t * (W - L - R), sy = v => H - B - (v - lo) / (hi - lo) * (H - B - 12);
    const grid = [70, 74, 78, 82].map(v => `<line x1="${L}" x2="${W - R}" y1="${sy(v)}" y2="${sy(v)}" stroke="${K.rule}"/><text x="${L - 8}" y="${sy(v) + 4}" text-anchor="end">${v}</text>`).join("");
    const ticks = [0, .2, .4, .6, .8, 1].map(t => `<text x="${sx(t)}" y="${H - 12}" text-anchor="middle">${vn(t, 1)}</text>`).join("");
    const cot = T.chosen.always_s_accuracy;
    const box = make("div", "duo"), plot = make("div", "plot", `<svg viewBox="0 0 ${W} ${H + 16}" role="img" aria-label="Độ chính xác theo ngưỡng">${grid}${ticks}
      <text x="${W - R}" y="${H + 10}" text-anchor="end">Ngưỡng xác suất</text>
      <line x1="${L}" x2="${W - R}" y1="${sy(cot)}" y2="${sy(cot)}" stroke="${K.strong}" stroke-dasharray="6 5"/><text x="${L + 6}" y="${sy(cot) - 8}">CoT cho mọi câu: ${vn(cot)}%</text>
      <polyline fill="none" stroke="${K.qwen}" stroke-width="2.5" stroke-linejoin="round" points="${T.points.map(p => `${sx(p.t)},${sy(p.accuracy)}`).join(" ")}"/>
      <line id="tline" y1="12" y2="${H - B}" stroke="${K.ink}" stroke-width="1.5"/><circle id="tdot" r="7" fill="${K.qwen}" stroke="${K.paper}" stroke-width="2"/><text id="tval" class="v" text-anchor="middle"></text></svg>`);
    const side = make("div"), read = make("div", "read"), range = make("input"), note = make("p", "say");
    Object.assign(range, { type: "range", min: 0, max: 1, step: .05, value: .8 }); range.setAttribute("aria-label", "Ngưỡng xác suất");
    const draw = () => {
      const p = T.points[Math.round(range.value * 20)], x = sx(p.t), y = sy(p.accuracy), q = s => plot.querySelector(s);
      q("#tline").setAttribute("x1", x); q("#tline").setAttribute("x2", x); q("#tdot").setAttribute("cx", x); q("#tdot").setAttribute("cy", y);
      q("#tval").setAttribute("x", Math.min(Math.max(x, 70), W - 40)); q("#tval").setAttribute("y", y + 30); q("#tval").textContent = vn(p.accuracy) + "%";
      range.setAttribute("aria-valuetext", vn(p.t, 2));
      const asked = Math.round(p.asked * 6.6), side = n => `<i style="width:${.8 * n}%"></i>`;
      read.innerHTML = `<p class="big"><b>${vn(p.accuracy)}%</b><span>độ chính xác, ở ngưỡng ${vn(p.t, 2)}</span></p>
        <h3>660 câu: ${vn(p.asked)}% phải hỏi lại</h3><div class="split two"><i style="flex:${660 - asked}">${660 - asked > 90 ? `giữ ${660 - asked}` : ""}</i><i class="ink-bg" style="flex:${asked}">${asked > 90 ? `hỏi lại ${asked}` : ""}</i></div>
        <h3>CoT đổi kết quả ở những câu hỏi lại</h3><div class="flip" style="grid-template-columns:3fr 7fr"><span class="l">✗ ${p.broken}${side(1.9 * p.broken)}</span><span class="r">${side(.82 * p.fixed)}✓ ${p.fixed}</span></div>`;
      const gap = cot - p.accuracy;
      note.innerHTML = p.t === .8 ? "<b>Ngưỡng đã đăng ký.</b> Đây là mức nhỏ nhất mà kết quả không kém CoT cho mọi câu quá 1 điểm." : gap > 1 ? `Kém CoT cho mọi câu ${vn(gap)} điểm, quá mức 1 điểm mà quy tắc cho phép.` : "Đạt yêu cầu về điểm, nhưng phải hỏi lại nhiều câu hơn ngưỡng 0,80.";
    };
    range.addEventListener("input", draw); side.append(range, read, note); box.append(plot, side); body.append(box); draw();
    /* On arrival the marker runs along the curve to the registered threshold. */
    body.enter = () => { let v = 0; const run = () => { range.value = v; draw(); if (v < .8) { v = Math.min(.8, v + .05); setTimeout(run, 45); } }; if (!calm) run(); };
  });
step(4, "Trên 603 câu mới, vòng tự sửa nâng Qwen 7,3 điểm nhưng tốn hơn CoT cho mọi câu",
  "Câu mới lấy từ VMLU dev và VM14K, chưa dùng khi thiết kế. Trục ngang là số token trung bình mỗi câu, thang log.",
  "Mục 4.5.1, Hình 4.4 và Bảng 4.3. Bảng chia theo độ chắc là phân tích thăm dò.", body => {
    const host = make("div"), W = 640, H = 300, L = 40, R = 60, B = 40, lo = 66, hi = 82, names = ["Hỏi thẳng", "Vòng tự sửa", "CoT cho mọi câu", "Bỏ phiếu ba lần CoT"];
    const sx = t => L + Math.log(t / 80) / Math.log(6000 / 80) * (W - L - R), sy = v => H - B - (v - lo) / (hi - lo) * (H - B - 14);
    const notes = {
      qwen: `<li><b>Sửa đúng 65 câu, làm sai 21 câu;</b> p gốc và p sau Holm nhỏ hơn 0,0001, có ý nghĩa.</li><li><b>Tiêu chí đã đăng ký không đạt:</b> vòng tự sửa hơn CoT cho mọi câu 2,3 điểm nhưng tốn hơn 27% token, 1.334 so với 1.049.</li><li>Gần bằng bỏ phiếu ba lần CoT mà chỉ dùng khoảng 43% số token.</li>`,
      mimo: `<li><b>Tăng 2,2 điểm;</b> p gốc và p sau Holm 0,079, không có ý nghĩa.</li><li><b>Tiêu chí đã đăng ký không đạt:</b> không hơn CoT cho mọi câu mà vẫn tốn 1.390 so với 1.137 token.</li><li>Chỉ 18% số câu của MiMo là chưa chắc, so với 49% ở Qwen, nên có ít câu để sửa hơn.</li>`,
    };
    const pick = m => {
      const c = K[m], p = D.new603[m], conf = D.confidence[m];
      const place = { qwen: [[-4, 28, "start"], [0, -18, "end"], [-6, 30, "middle"], [10, 30, "middle"]], mimo: [[-4, 28, "start"], [6, 30, "start"], [-4, -18, "end"], [0, -18, "middle"]] }[m];
      const dots = p.map(([v, t], i) => {
        const x = 0, y = 0, fill = i === 0 || i === 3 ? K.paper : i === 1 ? c : K.strong, stroke = i < 2 ? c : K.strong;
        const shape = i < 2 ? `<circle cx="${x}" cy="${y}" r="7" fill="${fill}" stroke="${stroke}" stroke-width="2.5"/>` : `<rect x="${x - 6}" y="${y - 6}" width="12" height="12" transform="rotate(45 ${x} ${y})" fill="${fill}" stroke="${stroke}" stroke-width="2.5"/>`;
        const [dx, dy, anchor] = place[i];
        return `<g class="move" style="transform:translate(${sx(t).toFixed(1)}px,${sy(v).toFixed(1)}px)" ${tip(`${names[i]}: ${vn(v)}%, ${vn(t, 0)} token mỗi câu`)}><circle cx="${x}" cy="${y}" r="16" fill="transparent"/>${shape}<text class="v" x="${x + dx}" y="${y + dy}" text-anchor="${anchor}">${names[i]} ${vn(v)}%<tspan class="t" x="${x + dx}" dy="${dy < 0 ? -20 : 18}">${vn(t, 0)} token</tspan></text></g>`;
      }).join("");
      const grid = [66, 70, 74, 78, 82].map(v => `<line x1="${L}" x2="${W - R + 40}" y1="${sy(v)}" y2="${sy(v)}" stroke="${K.rule}"/><text x="${L - 8}" y="${sy(v) + 4}" text-anchor="end">${v}</text>`).join("")
        + [100, 300, 1000, 3000].map(t => `<text x="${sx(t)}" y="${H - B + 20}" text-anchor="middle">${vn(t, 0)}</text>`).join("");
      morph(host, `<div class="duo"><div class="plot"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Độ chính xác và số token của bốn cách hỏi">${grid}
        <path class="move" style="d:path('M${sx(p[0][1]).toFixed(1)} ${sy(p[0][0]).toFixed(1)}L${sx(p[1][1]).toFixed(1)} ${sy(p[1][0]).toFixed(1)}')" d="M${sx(p[0][1]).toFixed(1)} ${sy(p[0][0]).toFixed(1)}L${sx(p[1][1]).toFixed(1)} ${sy(p[1][0]).toFixed(1)}" stroke="${c}" stroke-width="2" fill="none"/>${dots}<text x="${W - R + 40}" y="${H - B + 20}" text-anchor="end">Token mỗi câu</text></svg></div>
        <div><h3>CoT chỉ giúp ở nhóm câu chưa chắc</h3><div class="bars" style="--lab:10.4rem">${[["sure", "Đủ chắc"], ["unsure", "Chưa chắc"]].map(([k, t]) =>
        `<p class="num" style="margin-top:.5rem">${t}: ${conf[k].n} câu</p>${bar("Hỏi thẳng đúng", "", conf[k].direct, vn(conf[k].direct))}${bar("CoT một lần đúng", m, conf[k].cot, vn(conf[k].cot))}`).join("")}</div></div></div>
        <ul class="points">${notes[m]}</ul>`);
    };
    const c = choice("Mô hình", [["qwen", NAME.qwen], ["mimo", NAME.mimo]], "qwen", pick);
    body.append(c, host); tell(body, c, ["qwen", "mimo"]); pick("qwen");
  });
step(4, "Trên sáu bộ quen thuộc, vòng tự sửa hơn hỏi thẳng ở 4 trong 12 phép so",
  "Mỗi phép so là một cặp mô hình và bộ dữ liệu, hiệu chỉnh Holm trên cả 12. Ô tô đậm là phép so có ý nghĩa thống kê; chọn một ô để xem chi tiết của mô hình đó.",
  "Mục 4.5.2, Hình 4.5. Sáu phép so đọc hiểu được chấm theo nghĩa nên chỉ là thăm dò.", body => {
    const host = make("div"), grid = make("div", "cells"), fmt = p => p < .0001 ? "<0,0001" : vn(p, p < .01 ? 4 : 3);
    const notes = {
      qwen: `<li><b>Có ích ở nơi hỏi thẳng còn yếu:</b> VMLU valid, Vi-DROP và ViBidLQA.</li><li><b>Ở Legal MC, vòng tự sửa kém hỏi thẳng 4,1 điểm,</b> không có ý nghĩa. Trong lượt chạy này, CoT cho mọi câu còn kém hơn nữa.</li><li><b>Ở Vi-DROP, vòng kém CoT cho mọi câu vì tin vào câu sai nhất quán:</b> ở 94 câu, hai lần hỏi thẳng trùng nhau; 28 câu trong đó sai, và CoT trả lời đúng 25.</li>`,
      mimo: `<li><b>Chỉ hơn ở VMLU valid.</b> Ở năm bộ còn lại, hỏi thẳng đã gần trần.</li><li>Chi phí của vòng tự sửa trên sáu bộ này gấp 1,9 đến 10,2 lần hỏi thẳng, tính cả hai mô hình.</li>`,
    };
    grid.innerHTML = `<span></span>${D.loop.qwen.map(r => `<span class="h">${r.name}</span>`).join("")}` + ["qwen", "mimo"].map(m => `<span class="m ${m}"><i class="sw disc ${m}"></i>${NAME[m]}</span>${D.loop[m].map((r, i) => `<button type="button" class="cell${r.met ? " sig" : ""}" data-m="${m}" data-i="${i}" data-name="${r.name}" ${tip(`${NAME[m]}, ${r.name}: p gốc ${fmt(r.p)}, p sau Holm ${fmt(r.holm)}, ${r.met ? "có" : "không có"} ý nghĩa`)}>${sg(r.after - r.before, 1)}</button>`).join("")}`).join("");
    const pick = (m, at = -1) => {
      grid.querySelectorAll(".cell").forEach(c => c.classList.toggle("cur", c.dataset.m === m && Number(c.dataset.i) === at));
      grid.querySelectorAll(".m").forEach(e => e.classList.toggle("sel", e.classList.contains(m)));
      if (m === "qwen" && at < 0) mark(body, 0); if (m === "mimo" && at < 0) mark(body, 1);
      morph(host, `<div class="heads"><h3>${NAME[m]}, điểm %</h3><ul class="key"><li><i class="sw ring ${m}"></i>Hỏi thẳng, trước</li><li><i class="sw disc ${m}"></i>Vòng tự sửa, sau</li><li><i class="sw dia"></i>CoT cho mọi câu</li></ul></div>
        <div class="beside notes"><div style="--ticks:5;--out:13rem;--lab:6.2rem" class="tall">${D.loop[m].map((r, i) => dumbbell({ ...r, afterName: "vòng tự sửa", small: `p gốc ${fmt(r.p)}, p sau Holm ${fmt(r.holm)}` }, m, 50, 100).replace('class="db ', `class="db${i === at ? " lit" : ""} `)).join("")}${axis([50, 60, 70, 80, 90, 100], 50, 100)}</div><ul class="points">${notes[m]}</ul></div>`);
    };
    grid.addEventListener("click", e => { const c = e.target.closest(".cell"); if (c) pick(c.dataset.m, Number(c.dataset.i)); });
    body.append(make("h3", "", "Vòng tự sửa so với hỏi thẳng, điểm"), grid, host); host.style.marginTop = ".9rem"; beats(body, [() => pick("qwen"), () => pick("mimo")]); pick("qwen");
  });
step(4, "Trên 9.833 câu VMLU test do vmlu.ai chấm, Qwen tăng 9,54 điểm và MiMo tăng 4,39 điểm",
  "Tập lớn nhất của chương, không công bố đáp án nên chưa từng dùng để thiết kế. Lọc theo nhóm môn hoặc sắp xếp để xem 58 môn.",
  "Mục 4.5.3, Hình 4.6. vmlu.ai chỉ trả điểm theo môn, nên phép so này là mô tả, không kiểm định theo cặp được. Tên môn do nhóm dịch từ tên gốc tiếng Anh.", body => {
    const G = { all: "Cả 58 môn", stem: "STEM", social_science: "Khoa học xã hội", humanity: "Nhân văn", other: "Khác" };
    const st = { m: "qwen", g: "all", s: "gain" }, head = make("div"), list = make("div", "subj"), foot = make("div"), left = make("div", "stack"), row = make("div", "beside notes grow"); list.tabIndex = 0; list.setAttribute("aria-label", "Điểm từng môn");
    const draw = () => {
      const V = D.vmlu[st.m], tot = st.g === "all" ? V.total : V.groups[st.g];
      const rows = V.subjects.filter(r => st.g === "all" || r.group === st.g).sort((a, b) => st.s === "gain" ? (b.after - b.before) - (a.after - a.before) : st.s === "low" ? a.before - b.before : a.name.localeCompare(b.name, "vi"));
      const up = rows.filter(r => r.after > r.before + 1e-9).length;
      head.innerHTML = `<ul class="key"><li><i class="sw ring ${st.m}"></i>Hỏi thẳng, trước</li><li><i class="sw disc ${st.m}"></i>Vòng tự sửa, sau</li></ul>`;
      const was = Object.fromEntries([...list.querySelectorAll("[data-row]")].map(e => [e.dataset.row, e.offsetTop]));
      list.innerHTML = `<div style="--ticks:7;--lab:14rem"><div class="pin top">${dumbbell({ name: `<b>${G[st.g]}</b>`, before: tot[0], after: tot[1], afterName: "vòng tự sửa" }, st.m, 30, 100, 2)}</div>${rows.map(r => dumbbell({ ...r, met: false, afterName: "vòng tự sửa" }, st.m, 30, 100, 2).replace("<div ", `<div data-row="${esc(r.name)}" `)).join("")}<div class="pin low">${axis([30, 40, 50, 60, 70, 80, 90, 100], 30, 100)}</div></div>`; list.scrollTop = 0;
      if (!calm) list.querySelectorAll("[data-row]").forEach(e => { const y = was[e.dataset.row]; if (y !== undefined && y !== e.offsetTop) e.animate([{ transform: `translateY(${y - e.offsetTop}px)` }, { transform: "none" }], { duration: 520, easing: "cubic-bezier(.2,.7,.2,1)" }); });
      foot.innerHTML = `<ul class="points"><li>Tăng ở <b>${up} trong ${rows.length} môn</b> đang hiện.</li><li>${st.m === "qwen" ? "Nhóm STEM của Qwen tăng 16,95 điểm, nhiều nhất trong bốn nhóm; riêng xác suất thống kê tăng 42,5 điểm." : "MiMo khi chỉ hỏi thẳng đã đạt 76,32, gần bằng Qwen sau vòng tự sửa với 76,63."}</li><li><b>Chi phí:</b> ${st.m === "qwen" ? "1.660 token mỗi câu, gấp 12,6 lần hỏi thẳng." : "3.115 token mỗi câu, gấp 3,6 lần hỏi thẳng."} Chưa có lượt dùng CoT cho mọi câu trên tập này, nên chưa tách được phần đóng góp riêng của CoT.</li></ul>`;
    };
    const c = make("div", "controls"); const set = k => v => { st[k] = v; draw(); };
    const who = choice("Mô hình", [["qwen", NAME.qwen], ["mimo", NAME.mimo]], "qwen", set("m")); tell(body, who, ["qwen", "mimo"]);
    c.append(who, choice("Nhóm môn", Object.entries(G), "all", set("g")), choice("Sắp xếp", [["gain", "Tăng nhiều nhất"], ["low", "Điểm trước thấp nhất"], ["name", "Theo tên"]], "gain", set("s")));
    left.append(head, list); row.append(left, foot); body.append(c, row); draw();
  });

/* 5 */
step(5, "Cùng mô hình, cùng công cụ, cùng kho văn bản; chỉ khác harness",
  "Thay vì đưa sẵn đoạn luật, chương này để mô hình tự tìm và đọc 335 văn bản pháp luật. Hai harness được so khi đều bắt buộc tra cứu.",
  "Mục 5.1 và 5.2, Bảng 5.2. Đây là thí nghiệm chẩn đoán có dùng công cụ, khác thể lệ VLSP 2025; điểm ở chương này không phải kết quả VLSP.", body => {
    const A = {
      direct: [null, null, "Mốc khi không tra cứu: mô hình trả lời bằng kiến thức có sẵn."],
      dsh: ["DeepSeek Harness (dsh)", "Prompt của dsh, 441 ký tự", "Mô hình phải tìm và đọc văn bản trước khi trả lời."],
      omp: ["Oh My Pi (omp)", "Prompt của omp, 8.641 ký tự", "Cùng công cụ, cùng câu lệnh bắt buộc tra cứu; đổi cả harness lẫn system prompt."],
      omps: ["Oh My Pi (omp)", "Prompt của dsh", "Vẫn là omp, chỉ thay phần thân system prompt. So với omp gốc thì biết phần do prompt."],
    }, rig = make("div", "rig"), say = make("p", "say");
    const hot = { direct: [], dsh: ["h", "p"], omp: ["h", "p"], omps: ["p"] };
    const pick = k => {
      const [h, p, note] = A[k], c = x => hot[k].includes(x) ? " hot" : "";
      morph(rig, `<div class="box">Câu hỏi</div><i class="ar"></i><div class="box shell${h ? c("h") : " gone"}"><b>${h || "Không dùng harness"}</b><span class="chip${c("p")}">${p || "không có system prompt của harness"}</span><span class="chip">${h ? "Công cụ glob, grep, read" : "không có công cụ"}</span></div><i class="ar both${h ? "" : " gone"}"></i><div class="box${h ? "" : " gone"}">335 văn bản pháp luật</div>
        <i class="ar down both"></i><div class="box model">Mô hình<br><small>Qwen, MiMo hoặc Muse</small></div>`);
      say.innerHTML = note;
    };
    const c = choice("Nhánh", [["direct", "Hỏi thẳng"], ["dsh", "dsh"], ["omp", "omp"], ["omps", "omp với prompt của dsh"]], "direct", pick);
    body.append(c, rig, say); tell(body, c, ["direct", "dsh", "omp", "omps"]); pick("direct");
    const mark = t => esc(t).replace(/(Use offset and limit to continue reading large files\.|NEVER open files hoping\. AVOID unneeded files\/sections\.|- Use `read` offset\/limit, not whole-file reads\.|Evidence-first terse engineer[^\n]*|no ceremony, hedging, summaries, filler, marketing\.)/g, "<mark>$1</mark>");
    const side = (name, v, size, read, reply) => `<section class="tile"><h3>${name}</h3><div class="bars" style="--lab:5.4rem">${bar("Độ dài", "ink", v, size)}</div><dl class="says"><dt>Đọc tệp</dt><dd>${read}</dd><dt>Trả lời</dt><dd>${reply}</dd></dl></section>`;
    body.append(make("div", "tiles two-up", side("System prompt của dsh", 88 * 441 / 8641, "441 ký tự", "“Use offset and limit to continue reading large files”", "Không dặn gì")
      + side("System prompt của omp", 88, "8.641 ký tự", "“NEVER open files hoping. AVOID unneeded files/sections”", "“Evidence-first terse engineer”, “no … summaries, filler”")));
    body.append(make("details", "thoughts swap", `<summary><span>Xem nguyên văn hai prompt</span><span>Quay lại sơ đồ</span></summary><div class="prompts"><pre tabindex="0">${mark(D.prompts.dsh)}</pre><pre tabindex="0">${mark(D.prompts.omp)}</pre></div>`));
  });
step(5, "Cùng một câu hỏi, Qwen đọc luật trong dsh nhưng trả lời ngay trong omp",
  "Bốn nhật ký thật của lượt 1. Trong omp, Điều 7 Luật Khiếu nại đã nằm trong kết quả grep, nhưng Qwen không mở văn bản ra đọc mà ghi luôn một chữ cái.",
  "Câu 45-0002 của VMLU dev, thuộc tập luật ở mục 5.3. Câu được chọn để minh họa cơ chế, không phải bằng chứng thống kê; tỉ lệ đọc trên cả tập ở slide 5D.", body => {
    const A = X.agent, LAW = "luat-khieu-nai-2011.txt";
    body.append(make("div", "paper", `<p class="q" style="font-size:1rem">${esc(A.question)}</p><div class="opts" style="grid-template-columns:repeat(auto-fit,minmax(13.5rem,1fr));column-gap:1.2rem">${A.options.map(o => `<div class="opt"><span class="o">${letters(o)}</span><span>${esc(o.slice(3))}${letters(o) === A.gold ? '<span class="mark good">✓ đáp án chuẩn</span>' : ""}</span></div>`).join("")}</div>`));
    const wrap = make("div", "traces grow"); let timers = [];
    const li = s => {
      if (s.k === "result") {
        const law = (s.files || []).includes(LAW) ? "; có Luật Khiếu nại 2011" : "";
        const t = s.empty ? "không có kết quả" : s.of === "read" ? `nhận ${s.shown ? `dòng ${s.shown[0]}–${s.shown[1]}, ` : ""}${vn(s.chars, 0)} ký tự` : `${s.matches ? vn(s.matches, 0) + (s.of === "glob" ? " tệp" : " dòng khớp") + ", " : ""}${vn(s.chars, 0)} ký tự${law}`;
        return `<li class="quiet"><b></b><span>${t}</span></li>`;
      }
      const file = s.f ? s.f.replace(/:(\d+)-(\d+)$/, ", dòng $1–$2") : "";
      return `<li${s.k === "read" ? ' class="opened"' : ""}><b>${s.k}</b><span>${s.q ? "“" + esc(s.q) + "”" : ""}${file ? (s.q ? " trong " : "") + esc(file) : ""}${s.o ? `, từ dòng ${s.o}, ${s.l} dòng` : ""}</span></li>`;
    };
    A.runs.forEach(r => {
      const calls = r.steps.filter(s => s.k !== "result").length, reads = r.steps.filter(s => s.k === "read").length;
      wrap.append(make("section", `trace ${r.model}`, `<h3>${NAME[r.model]} trong ${r.harness}</h3><p class="num quiet">${calls} lần gọi, ${reads} lần đọc, ${vn(r.tokens, 0)} token</p><ol tabindex="0" aria-label="Các bước của ${NAME[r.model]} trong ${r.harness}">${r.steps.map(li).join("")}</ol>
        <p class="end"><b class="${r.correct ? "good" : "bad"}">${r.correct ? "✓" : "✗"} Trả lời ${r.letter}</b>${r.answer.length > 3 ? "" : ", chỉ một chữ cái"}</p>${r.answer.length > 3 ? `<details class="thoughts swap"><summary><span>Xem câu trả lời đầy đủ</span><span>Quay lại nhật ký</span></summary><pre>${esc(r.answer)}</pre></details>` : ""}`));
    });
    const btns = make("div", "btns"), play = make("button", "act", "Chạy lại nhật ký từng bước"), all = make("button", "act plain", "Hiện hết"); play.type = all.type = "button"; all.hidden = true;
    const stop = () => { timers.forEach(clearTimeout); timers = []; wrap.querySelectorAll(".hide").forEach(e => e.classList.remove("hide")); wrap.querySelectorAll(".end, details").forEach(e => { e.hidden = false; }); all.hidden = true; };
    const run = () => {
      stop(); all.hidden = false; let longest = 0;
      wrap.querySelectorAll(".trace").forEach(t => {
        const items = [...t.querySelectorAll("li")], ends = t.querySelectorAll(".end, details"); items.forEach(e => e.classList.add("hide")); ends.forEach(e => { e.hidden = true; });
        items.forEach((e, i) => timers.push(setTimeout(() => { e.classList.remove("hide"); e.parentNode.scrollTop = 1e6; }, 420 * (i + 1))));
        timers.push(setTimeout(() => ends.forEach(e => { e.hidden = false; }), 420 * (items.length + 1.5))); longest = Math.max(longest, items.length);
      });
      timers.push(setTimeout(() => { all.hidden = true; }, 420 * (longest + 2)));
    };
    beats(body, [stop, run]); play.addEventListener("click", () => { mark(body, 1); run(); }); all.addEventListener("click", stop); btns.append(play, all, make("p", "quiet", "Khi không tra cứu, Qwen chọn A và MiMo chọn C ở cả hai lượt. Lượt 2 của Qwen cho cùng kết quả: đúng trong dsh, sai trong omp.")); body.append(btns, wrap);
  });
step(5, "Trên trắc nghiệm luật, omp làm Qwen kém đi nhưng giúp MiMo; đổi cách chấm thì kết luận đổi theo",
  "Hiệu điểm omp trừ dsh của từng mô hình, kèm khoảng tin cậy 95%. Đổi thước đo để xem dấu của hiệu thay đổi.",
  "Mục 5.3–5.5, Bảng 5.3 và Hình 5.2. Ba thước đo sau được chọn sau khi có kết quả nên là thăm dò.", body => {
    const lo = -20, hi = 20, host = make("div"), say = make("div");
    const notes = {
      v1: `<li><b>Thước đo đã đăng ký.</b> Bộ trích lấy chữ cái đáp án từ cả câu trả lời dài. Hiệu của Qwen và MiMo trái dấu nhau, lệch 14,63 điểm.</li><li>Khi tính cả bốn lượt của Qwen, omp vẫn kém dsh 7,42 điểm, có ý nghĩa.</li>`,
      strict: `<li><b>Chỉ tính đúng khi câu trả lời gồm đúng một chữ cái.</b> Vẫn là những câu trả lời cũ, nhưng nay omp hơn dsh ở cả Qwen và MiMo, vì trong omp hai mô hình này trả lời đúng một chữ cái thường xuyên hơn.</li><li>Độ lệch giữa hai mô hình còn −2,24 điểm và khoảng tin cậy chứa 0.</li>`,
      vibidlqa: `<li><b>Chỉ Qwen kém đi có ý nghĩa khi dùng omp.</b> p gốc và p sau Holm của MiMo đều là 0,295; của Muse là 0,039 và 0,078, không có ý nghĩa.</li><li>Kết luận về Muse nằm sát ngưỡng: với nhãn của giám khảo Opus 5.5, p sau Holm là 0,024.</li>`,
      reading: `<li><b>Không thấy lại sự đảo chiều.</b> Hiệu không có ý nghĩa ở mô hình nào.</li><li>Giả thuyết: mỗi câu văn Reading-400 nằm trên một dòng, nên grep có thể trả ngay câu chứa đáp án.</li>`,
    };
    const pick = k => {
      const g = D.gap[k];
      morph(host, `<div class="sides"><span></span><div><span style="right:51%">omp kém hơn dsh</span><span style="left:51%">omp hơn dsh</span></div><span></span></div><div class="forest" style="--zero:50%">${["qwen", "mimo", "muse"].map(m => {
        const [v, a, b, p, holm, sig] = g[m];
        return `<div class="fr ${m}"><span>${NAME[m]}</span><div class="fx" ${tip(`${NAME[m]}: ${sg(v)} điểm, KTC 95% từ ${sg(a)} đến ${sg(b)}`)}><i class="ci" style="left:${at(a, lo, hi)};width:${100 * (b - a) / (hi - lo)}%"></i><i class="pt" style="left:${at(v, lo, hi)}"></i></div>
          <span class="out">${sg(v)}<small>${p === null ? `KTC 95% ${sg(a, 1)} đến ${sg(b, 1)}` : `p gốc ${p}, p sau Holm ${holm}<br>${sig ? "có ý nghĩa" : "không có ý nghĩa"}`}</small></span></div>`;
      }).join("")}</div>`);
      say.innerHTML = `<ul class="points">${notes[k]}</ul>`;
    };
    const c = choice("Thước đo", [["v1", "Trắc nghiệm, bộ trích đã đăng ký"], ["strict", "Trắc nghiệm, chấm chặt"], ["vibidlqa", "ViBidLQA, theo nghĩa"], ["reading", "Reading-400"]], "v1", pick);
    body.append(c, host, say); tell(body, c, ["v1", "strict", "vibidlqa", "reading"]); pick("v1");
  });
step(5, "Thay system prompt của omp bằng prompt của dsh làm giảm khoảng một nửa chênh lệch giữa hai mô hình",
  "Chênh lệch ở đây là hiệu omp − dsh của MiMo trừ hiệu tương ứng của Qwen. Thí nghiệm giữ nguyên omp, chỉ thay phần thân system prompt.",
  "Mục 5.4, Bảng 5.4. Hai nhánh gốc dùng điểm của đợt trước, nên phép so chịu giới hạn về thay đổi endpoint theo thời gian. Thứ tự giữa các mô hình xếp theo số đo được, không phải kết luận kiểm định.", body => {
    body.append(make("div", "cols", `<div><h3>Trắc nghiệm luật, điểm</h3><div class="bars" style="--lab:9.5rem">${bar("Prompt gốc của omp", "", 14.63 * 6, "14,63")}${bar("Prompt của dsh", "ink", 7.52 * 6, "7,52")}</div><p class="say">Giảm 7,11 điểm, tức khoảng 49%; p sau Holm 0,035, có ý nghĩa.</p></div>
      <div><h3>ViBidLQA, điểm</h3><div class="bars" style="--lab:9.5rem">${bar("Prompt gốc của omp", "", 13.13 * 6, "13,13")}${bar("Prompt của dsh", "ink", .25 * 6, "0,25")}</div><p class="say">Giảm 12,88 điểm; p sau Holm 0,0002, có ý nghĩa. Phần còn lại có khoảng tin cậy chứa 0.</p></div>`));
    const bar2 = make("div", "rank-line", "<h3>Điều gì thay đổi bên trong agent?</h3>");
    const M = [["read", "Đọc tới luật, trắc nghiệm", 0], ["letter", "Chỉ ghi một chữ cái", 1], ["readq", "Đọc tới luật, ViBidLQA", 2], ["right", "Trả lời đúng, ViBidLQA", 3]], keys = ["qwen", "mimo", "muse"];
    const arms = [["dsh", "dsh"], ["omp", "omp"], ["omps", "omp, prompt của dsh"]], say = make("p", "say"), rank = rankBoard({ keys, lo: 0, hi: 100, step: 20, heads: ["Cao nhất", "Cao nhì", "Thấp nhất"], joined: true });
    const notes = { read: "Sau khi đổi prompt, Qwen đọc tới điều luật ở 41,8% số lượt, so với 21,3% trước đó.", letter: "Prompt của omp khiến Qwen và MiMo trả lời gọn hơn. Muse gần như luôn chỉ ghi một chữ cái.", readq: "Ở ViBidLQA, tỉ lệ đọc của Qwen cũng tăng từ 20,8% lên 34,6%.", right: "Tỉ lệ đúng của Qwen tăng theo tỉ lệ đọc, từ 27,0% lên 39,8%. MiMo và Muse gần như không đổi." };
    const pick = k => { const i = M.find(x => x[0] === k)[2]; rank.draw(arms.map(([a, t]) => ({ name: t, v: Object.fromEntries(keys.map(m => [m, D.states[m][a][i]])) }))); say.textContent = notes[k]; };
    const c = choice("Tỉ lệ số lượt, %", M.map(x => [x[0], x[1]]), "read", pick);
    bar2.append(rank.querySelector(".rank-who")); body.append(bar2, c, rank, say); tell(body, c, ["read", "letter"]); pick("read");
  });
step(5, "Tra cứu giúp nhiều khi mô hình không có sẵn kiến thức, với chi phí token rất cao",
  "Điểm trung bình hai lượt của ba mô hình khi hỏi thẳng và khi tự tra văn bản trong hai harness.",
  "Mục 5.3 và 5.5, Hình 5.1, 5.3 và 5.4. Trắc nghiệm dùng bộ trích đã đăng ký; hai tập còn lại chấm theo nghĩa. Hạng xếp theo điểm đo được, không phải kết luận kiểm định.", body => {
    const say = make("div"), arms = ["Hỏi thẳng", "dsh", "omp", "omp, prompt của dsh"], keys = ["qwen", "mimo", "muse"], rank = rankBoard({ keys, lo: 0, hi: 100, step: 20, heads: ["Hạng nhất", "Hạng nhì", "Hạng ba"], joined: true });
    const notes = {
      vibidlqa: `<li><b>Không có văn bản, mô hình chỉ đúng 1,1–30,0%.</b> Tra cứu bắt buộc trong dsh hơn hỏi thẳng 40,0 điểm ở Qwen, 81,4 điểm ở MiMo và 52,9 điểm ở Muse, đều có ý nghĩa.</li><li><b>Chi phí:</b> hai nhánh tra cứu bắt buộc của Qwen tốn gấp khoảng 370 đến 710 lần token của hỏi thẳng.</li>`,
      mc: `<li><b>Hỏi thẳng đã đạt 72–90%,</b> nên tra cứu trong dsh chưa hơn một cách có ý nghĩa ở mô hình nào.</li><li><b>Nếu chấm chặt,</b> tra cứu trong dsh còn kém hỏi thẳng 39,2 điểm ở Qwen và 6,7 điểm ở MiMo, vì agent hay viết thêm ngoài chữ cái.</li>`,
      reading: `<li><b>Tra cứu giúp cả ba mô hình,</b> thêm 34,1 đến 53,3 điểm so với hỏi thẳng, đều có ý nghĩa.</li><li><b>Vẫn chưa bằng được đưa đúng đoạn văn:</b> khi cho sẵn đoạn chứa đáp án, Qwen đạt ${vn(D.agents.reading_given.qwen)}% và MiMo đạt ${vn(D.agents.reading_given.mimo)}%.</li><li>Prompt của dsh giúp Qwen thêm 6,1 điểm, có ý nghĩa; MiMo và Muse không đổi.</li>`,
    };
    const pick = k => {
      const A = D.agents[k];
      rank.draw(arms.map((a, i) => ({ name: a, v: Object.fromEntries(keys.map(m => [m, A[m][i]])) })));
      const c = D.cost[k], top = c && Math.max(...c.tokens);
      say.innerHTML = `${c ? `<div><h3>Token trung bình mỗi câu của Qwen, ${c.items}</h3><div class="bars" style="--lab:6.6rem">${c.tokens.map((t, i) => bar(arms[i], i ? "qwen" : "", 88 * t / top, vn(t, 0), `${arms[i]}: ${vn(t, 0)} token mỗi câu`)).join("")}</div></div>` : ""}<ul class="points">${notes[k]}</ul>`; say.classList.toggle("cols", Boolean(c));
    };
    const c = choice("Tập câu", [["vibidlqa", "ViBidLQA, 400 câu"], ["mc", "Trắc nghiệm luật, 246 câu"], ["reading", "Reading-400"]], "vibidlqa", pick);
    say.className = "under"; body.append(c, rank, say); tell(body, c, ["vibidlqa", "mc", "reading"]); pick("vibidlqa");
  });

/* 6 */
step(6, "Phần B: để một mô hình nhỏ tự sửa harness cho mô hình trả lời",
  "Chương 5 cho thấy phải chỉnh harness riêng cho từng mô hình. Chương 6 thử tự động hóa việc đó trên OpenCode CLI, một harness mã nguồn mở. Chọn từng khâu để xem chi tiết.",
  "Mục 6.1 và 6.2, Hình 6.1", body => {
    const N = [
      ["1", "Báo cáo lỗi", "Chạy harness hiện tại trên tập phản hồi rồi gom những câu sai. Tập này chỉ dùng để viết báo cáo, không dùng để chấm."],
      ["2", "Proposer viết bản vá", "Qwen3.5-9B, bật suy nghĩ ẩn, đọc báo cáo lỗi và đề xuất sửa tệp chỉ dẫn, kỹ năng hoặc mã nguồn. Đây là mô hình duy nhất được huấn luyện, bằng SFT rồi 1-Pass GRPO."],
      ["3", "OpenCode CLI nhận bản vá", "Bản vá được áp vào kho mã. Mã nguồn lõi dài khoảng 1,74 triệu token, nên Proposer chỉ thấy một phần chọn lọc."],
      ["4", "Solver trả lời", "Qwen3-14B, giữ nguyên trọng số và không suy nghĩ ẩn, giải câu hỏi bên trong harness vừa sửa."],
      ["5", "Bộ chấm và ghi vết", "Chấm tự động, đồng thời ghi lại Solver đã gọi công cụ nào và nạp kỹ năng nào."],
      ["6", "Giữ hay bỏ bản vá", "Chỉ giữ bản vá khi điểm vượt điểm cũ cộng mức nhiễu, đo bằng ba lượt chạy lặp của harness gốc. Phần cộng mức nhiễu là bổ sung của khóa luận so với bài báo gốc."],
    ];
    const ring = make("div", "ring"), say = make("p", "say");
    const pick = i => { mark(body, i); ring.querySelectorAll(".node").forEach((e, k) => e.setAttribute("aria-pressed", k === i)); say.innerHTML = `<b>${N[i][1]}.</b> ${N[i][2]}`; };
    N.forEach((n, i) => { const b = make("button", "node", `<span>Khâu ${n[0]}</span><strong>${n[1]}</strong>`); b.type = "button"; b.addEventListener("click", () => pick(i)); ring.append(b); });
    body.append(ring, say); beats(body, N.map((n, i) => () => pick(i))); pick(0);
    body.append(make("ul", "points", "<li>Ngân sách là 24 lượt sinh bản vá khi huấn luyện, dưới 1% của bài báo gốc, vì mỗi lượt phải chạy cả một harness đầy đủ trên một GPU A100.</li><li>Bản sửa cuối cùng được đánh giá một lần trên 240 câu ngoài miền (OOD), gồm 12 bộ dữ liệu, mỗi bộ 20 câu.</li>"));
  });
step(6, "Bản vá tốt nhất trên 30 câu phát triển lại kém nhất trên 240 câu ngoài miền",
  "Ba cấu hình: harness gốc, bản vá của Proposer chưa huấn luyện (Base*), và bản vá sau huấn luyện (GRPO*).",
  "Mục 6.2.3, Hình 6.2 và bảng kết quả đối chứng. Kiểm định McNemar chính xác hai phía.", body => {
    const S = [["Harness gốc", 64.44, 55.83, K.baseline], ["Base*", 73.33, 51.67, K.strong], ["GRPO*", 70.00, 56.67, K.grpo]], W = 520, H = 300, x1 = 150, x2 = 370, sy = v => 270 - (v - 48) / 28 * 240;
    const label = { l: { 0: 4, 1: 4, 2: 4 }, r: { 0: 16, 1: 4, 2: -6 } };
    const svg = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Điểm trên 30 câu phát triển và 240 câu ngoài miền"><text x="${x1}" y="16" text-anchor="middle">30 câu phát triển</text><text x="${x2}" y="16" text-anchor="middle">240 câu ngoài miền</text>
      <line x1="${x1}" x2="${x1}" y1="26" y2="282" stroke="${K.rule}"/><line x1="${x2}" x2="${x2}" y1="26" y2="282" stroke="${K.rule}"/>${S.map(([n, a, b, c], i) => `<g ${tip(`${n}: ${vn(a, 2)}% → ${vn(b, 2)}%`)}><line x1="${x1}" y1="${sy(a)}" x2="${x2}" y2="${sy(b)}" stroke="${c}" stroke-width="3"/><circle cx="${x1}" cy="${sy(a)}" r="6" fill="${c}"/><circle cx="${x2}" cy="${sy(b)}" r="6" fill="${c}"/>
      <text class="v" x="${x1 - 14}" y="${sy(a) + label.l[i]}" text-anchor="end">${n} ${vn(a, 1)}</text><text class="v" x="${x2 + 14}" y="${sy(b) + label.r[i]}">${n} ${vn(b, 1)}</text></g>`).join("")}</svg>`;
    const O = [["Legal MC", 5, 20], ["VM14K, y khoa", 0, 5], ["MATH-500", -5, 5], ["GPQA Diamond", -10, 0], ["Vi-DROP", -10, 10], ["ViBidLQA", -25, -10]];
    const pt = v => `<i class="ci" style="opacity:1;height:.6rem;top:calc(50% - .3rem);left:${v < 0 ? at(v, -30, 30) : "50%"};width:${100 * Math.abs(v) / 60}%"></i>`;
    const host = make("div");
    const pick = k => { const j = k === "base" ? 1 : 2, c = k === "base" ? K.strong : K.grpo; morph(host, `<div class="forest" style="--zero:50%;--c:${c}">${O.map(o => `<div class="fr" style="min-height:2.2rem;grid-template-columns:8rem minmax(0,1fr) 4.5rem"><span style="font-weight:500">${o[0]}</span><div class="fx" ${tip(`${o[0]}: ${sg(o[j], 0)} điểm so với harness gốc`)}>${o[j] ? pt(o[j]) : ""}</div><span class="out">${sg(o[j], 0)}</span></div>`).join("")}</div>`); };
    const cols = make("div", "cols", `<div class="plot">${svg}</div>`), right = make("div", "", "<h3>So với harness gốc trên sáu bộ, điểm (20 câu mỗi bộ)</h3>");
    const ctl = choice("Bản vá", [["base", "Base*"], ["grpo", "GRPO*"]], "base", pick); tell(body, ctl, ["base", "grpo"]); right.append(ctl, host); cols.append(right); body.append(cols); pick("base");
    body.append(make("ul", "points", `<li><b>Vì sao Base* tụt điểm:</b> bản vá dặn “nếu câu trả lời không nằm nguyên văn trong đoạn trích thì đáp <i>Không có trong văn bản</i>”. Quy tắc này đúng với Vi-SQuAD, nhưng ở ViBidLQA, nơi câu hỏi không kèm đoạn văn, Solver từ chối trả lời 10 trong 20 câu.</li>
      <li><b>GRPO* cao hơn Base* 5,00 điểm trên 240 câu,</b> p = 0,0501, chưa có ý nghĩa thống kê. So với harness gốc, mức hơn 0,83 điểm cũng không có ý nghĩa (p = 0,8506).</li>`));
  });
step(6, "Sau huấn luyện, bản vá dễ áp dụng hơn, nhưng điểm vẫn thiếu một câu để vượt ngưỡng nhiễu",
  "Phép thử chính dùng 100 câu ở các miền mà mô hình còn yếu: luật hành chính, công chức, giáo dục mầm non, Vi-DROP, y khoa, cùng toán tiếng Anh làm đối chứng.",
  "Mục 6.3 và 6.4.1, chạy trên GPU A100, không có lượt hết giờ nào khi đo nền", body => {
    const lo = 56, hi = 65, dot = (v, t, c, ring) => `<i class="pt${ring ? " ring" : ""}" style="--c:${c};left:${at(v, lo, hi)}" ${tip(t)}></i>`;
    const line = (n, inner, out) => `<div class="db"><span>${n}</span><div class="db-track" style="--ticks:9">${inner}<i style="position:absolute;left:${at(62.72, lo, hi)};top:-.4rem;bottom:-.4rem;border-left:2px dashed var(--form-ink)"></i></div><span class="out">${out}</span></div>`;
    body.append(make("div", "cols", `<div><h3>Chất lượng kỹ thuật của bản vá, 8 lượt mỗi nhánh</h3><div class="bars" style="--lab:9rem"><p class="num">Đọc được đúng cấu trúc JSON</p>${bar("Trước huấn luyện", "", 75, "6/8")}${bar("Sau GRPO", "grpo", 100, "8/8")}<p class="num" style="margin-top:.6rem">Áp dụng được vào kho mã</p>${bar("Trước huấn luyện", "", 50, "4/8")}${bar("Sau GRPO", "grpo", 87.5, "7/8")}</div></div>
      <div><h3>Điểm trên 100 câu, %</h3><div style="--lab:8.4rem">${line("Harness gốc, 3 lượt", [60, 58, 61].map((v, i) => dot(v, `Lượt ${i + 1}: ${v}%`, K.baseline, true)).join("") + dot(59.67, "Trung bình: 59,67%", K.muted), "trung bình 59,67")}${line("Trước huấn luyện", dot(61, "Điểm cao nhất: 61,0%", K.baseline), "cao nhất 61,0")}${line("Sau GRPO", dot(62, "Điểm cao nhất: 62,0%", K.grpo), "<b>cao nhất 62,0</b>")}${axis([56, 58, 60, 62, 64], lo, hi)}</div>
      <p class="say">Vạch đứt là ngưỡng 62,72%: điểm nền cộng hai lần độ lệch chuẩn. Phải đúng ít nhất 63 trên 100 câu mới giữ bản vá.</p></div>`));
    body.append(make("ul", "points", `<li>Không bản vá nào vượt ngưỡng, nên phép thử này không đưa cấu hình mới nào sang đánh giá trên 240 câu ngoài miền.</li><li><b>Huấn luyện còn chấm dứt lỗi viết tràn</b> 8.192 token và chuyển 7 trong 8 lượt sang sửa trực tiếp tệp chỉ dẫn AGENTS.md.</li>
      <li><b>Hạ tầng yếu có thể tạo cải thiện giả:</b> trên máy yếu hơn, 7,3% số lượt hết giờ kéo điểm nền xuống 54,33%, nên một bản vá không hề được Solver dùng tới vẫn “vượt ngưỡng”.</li>`));
  });
step(6, "Solver tự gọi kỹ năng toán tiếng Anh nhưng bỏ qua mọi kỹ năng tiếng Việt đứng riêng",
  "OpenCode chỉ cho Solver thấy tên và mô tả ngắn của mỗi kỹ năng; Solver phải chủ động gọi thì nội dung mới được nạp. Mỗi ô tròn là một câu hỏi, ô tô đậm là câu có gọi kỹ năng.",
  "Mục 6.5.1, nhật ký gọi công cụ của 3.300 lượt câu hỏi", body => {
    const set = (t, on, n, note) => `<div><h3>${t}</h3><p class="big" style="margin-bottom:.2rem"><b style="font-size:1.8rem">${on}/${n}</b><span>${note}</span></p><div class="skillset" role="img" aria-label="${on} trong ${n} câu có gọi kỹ năng">${'<i class="on"></i>'.repeat(on)}${"<i></i>".repeat(n - on)}</div></div>`;
    body.append(make("div", "cols", set("Kỹ năng toán tiếng Anh, trước huấn luyện", 20, 20, "câu MATH-500 gọi kỹ năng") + set("Kỹ năng toán tiếng Anh, sau GRPO", 15, 20, "câu MATH-500 gọi kỹ năng")
      + set("Kỹ năng tiếng Việt, trước huấn luyện", 0, 200, "câu trong hai vòng") + set("Kỹ năng tiếng Việt, sau GRPO", 0, 200, "câu trong hai vòng")));
    body.append(make("ul", "points", `<li><b>Khi kỹ năng thật sự được nạp, điểm tăng:</b> MATH-500 từ 78,33% lên 85,00%.</li><li><b>Solver ít dùng công cụ:</b> chỉ 5,9% trong 3.300 lượt câu hỏi có gọi công cụ. Trên 240 câu ngoài miền với harness gốc, cả 25 câu có gọi công cụ đều trả lời sai.</li>
      <li><b>Hướng gỡ:</b> khi một bản vá ghép kỹ năng y khoa tiếng Việt với câu nhắc tường minh trong AGENTS.md, Solver đã gọi kỹ năng này 7 lần. Nên chèn sẵn kỹ năng vào ngữ cảnh thay vì chờ Solver tự gọi.</li>`));
  });

/* 7 */
step(7, "Trả lời năm câu hỏi nghiên cứu", "Mỗi ô gồm câu trả lời ngắn và số liệu chính của một câu hỏi.", "Mục 7.1", body => {
  const a = Object.fromEntries(QUESTIONS.map(q => [q[0], q[3]])), ten = (l, c, v, t) => bar(l, c, 10 * v, t);
  body.append(make("div", "tiles dash",
    tile("CH1", a.CH1, `<p>967 câu đọc hiểu, Qwen hỏi thẳng, %</p>${bar("So khớp chữ", "", 39, "39,0")}${bar("Theo nghĩa", "qwen", 74.7, "74,7")}`, "4C")
    + tile("CH2", a.CH2, `<p>Vi-DROP thiếu bước tính, %</p>${bar("Hỏi thẳng", "", 59, "59,0")}${bar("CoT", "qwen", 89.9, "89,9")}<p>Legal MC thiếu văn bản luật, %</p>${bar("Hỏi thẳng", "", 85.1, "85,1")}${bar("Kèm điều luật đúng", "qwen", 92.9, "92,9")}`, "4F")
    + tile("CH3", a.CH3, `<p>Mức tăng trên 603 câu mới, điểm</p>${ten("Qwen, có ý nghĩa", "qwen", 7.3, "+7,3")}${ten("MiMo, không", "mimo", 2.2, "+2,2")}<p>Mức tăng trên VMLU test, điểm</p>${ten("Qwen", "qwen", 9.54, "+9,54")}${ten("MiMo", "mimo", 4.39, "+4,39")}`, "4J")
    + tile("CH4", a.CH4, `<p>Trắc nghiệm luật, omp trừ dsh, điểm</p>${dv("Qwen, có ý nghĩa", "qwen", -8.94, 10, "−8,94")}${dv("MiMo, có ý nghĩa", "mimo", 5.69, 10, "+5,69")}${dv("Muse, không", "muse", -1.02, 10, "−1,02")}`, "5C")
    + tile("CH5", a.CH5, `<p>Bản vá áp dụng được vào kho mã</p>${bar("Trước huấn luyện", "", 50, "4/8")}${bar("Sau GRPO", "grpo", 87.5, "7/8")}<p>Điểm cao nhất trên 100 câu, %</p>${bar("Sau GRPO", "grpo", 62, "62,0")}${bar("Ngưỡng phải vượt", "", 62.72, "62,72")}`, "6C")));
});
step(7, "Phát hiện xuyên suốt: cách đo là một phần của kết quả",
  "Bốn trường hợp trong khóa luận mà đổi cách đo thì đổi kết luận. Chọn một trường hợp, rồi so điều trông thấy lúc đầu với kết quả khi đối chiếu.",
  "Mục 7.2, Bảng 7.1", body => {
    const C = [
      ["EM trên đọc hiểu", "Qwen hỏi thẳng chỉ đúng 39,0%", 39.0, "Theo nghĩa, Qwen đúng 74,7%", 74.7, "tỉ lệ đúng, %", 80, "Hơn một phần ba số câu trả lời đúng nghĩa nhưng khác câu chữ với đáp án chuẩn.", "4C"],
      ["Token-F1 ở vòng tự sửa", "MiMo tăng 22,0 điểm ở Vi-DROP", 22.0, "Theo nghĩa, MiMo chỉ tăng 1,5 điểm, không có ý nghĩa", 1.5, "mức tăng, điểm", 25, "Token-F1 đếm chữ trùng nên trừ điểm câu đúng nhưng viết dài. Mức tăng 22 điểm vì vậy không phản ánh số câu đúng.", "4I"],
      ["Bộ trích chữ cái", "Hai mô hình lệch nhau 14,63 điểm về tác động của harness", 14.63, "Khi chấm chặt, độ lệch là −2,24 điểm và khoảng tin cậy chứa 0", -2.24, "độ lệch, điểm", 16, "Bộ trích nhạy với vị trí chữ cái trong câu trả lời dài.", "5C"],
      ["Token-F1 trên ViBidLQA", "MiMo trong omp hơn dsh 7,4 điểm", 7.4, "Theo nghĩa, hiệu là −1,00 điểm và khoảng tin cậy chứa 0", -1.0, "omp − dsh, điểm", 8.5, "Câu trả lời trùng chữ nhiều hơn chưa chắc đúng nghĩa hơn: khi chấm theo nghĩa, lợi thế của omp không còn.", "5C"],
    ];
    const two = make("div", "two"), pane = make("div");
    const b = (v, max, cls) => `<div class="hb-track ${cls}" style="height:2rem;margin-left:4rem"><i class="hb-fill" style="top:0;bottom:0;width:${.8 * 100 * Math.abs(v) / max}%;${v < 0 ? `left:auto;right:100%;border-radius:4px 0 0 4px;max-width:3.6rem;` : ""}"></i><i style="position:absolute;left:0;top:-.3rem;bottom:-.3rem;border-left:1.5px solid var(--pencil)"></i></div>`;
    const show = i => { const [, s, v, r, w, unit, max, why, c] = C[i]; morph(pane, `<h3>${s}</h3><p class="big"><b>${vn(v, i > 1 ? 2 : 1)}</b><span class="quiet">${unit}, theo thước đo ban đầu</span></p>${b(v, max, "")}<h3 style="margin-top:1.8rem">${r}</h3><p class="big"><b>${vn(w, i > 1 ? 2 : 1)}</b><span class="quiet">${unit}, khi đối chiếu</span></p>${b(w, max, "ink")}<p class="say">${why} ${go(c)}</p>`); };
    const ctl = choice("Trường hợp", C.map((c, i) => [i, c[0]]), 0, show, "pick"); two.append(ctl, pane); body.append(two); tell(body, ctl, C.map((c, i) => i)); show(0);
    body.append(make("ul", "points", "<li>Câu trả lời tự do nên được chấm theo nghĩa; điểm đếm chữ chỉ đặt bên cạnh để đối chiếu.</li><li>Ở trắc nghiệm, báo cả điểm theo bộ trích, tỉ lệ tuân thủ định dạng và điểm chấm chặt.</li><li>Một kết quả agent phải ghi rõ harness, phiên bản, system prompt và bộ chấm, nếu không thì không tái lập và không so được.</li>"));
  });
step(7, "Hạn chế và hướng phát triển", "Mỗi hạn chế đi cùng việc cần làm tiếp để khắc phục.", "Mục 7.4 và 7.5", body => {
  const P = [
    ["Điểm theo nghĩa do AI chấm, chưa có nhãn của người", "Hai người chấm độc lập 150–200 câu đọc hiểu rồi so với giám khảo"],
    ["Cách chấm theo nghĩa được chọn sau khi có kết quả", "Đăng ký trước cách chấm này cho các thí nghiệm tiếp theo"],
    ["94 trong 400 câu ViBidLQA bị gắn cờ nghi lỗi đáp án", "Người kiểm tra độc lập phân xử từng câu bị gắn cờ"],
    ["Đoạn luật do BM25 tìm gần như không làm tăng điểm cả bộ", "Truy xuất theo từng điều luật, kết hợp từ khóa với ngữ nghĩa, lần theo điều được dẫn chiếu"],
    ["Vòng tự sửa tốn hơn CoT, và trên VMLU test chưa tách được phần của CoT", "Chạy CoT cho mọi câu trên VMLU test; so với lấy mẫu thích nghi ở cùng số token"],
    ["Qwen và MiMo khác nhau ở nhiều điểm cùng lúc", "Thêm mô hình bật hoặc tắt được suy nghĩ ẩn trên cùng endpoint"],
    ["Thí nghiệm đổi prompt thay cả phần thân system prompt", "Tách riêng chỉ dẫn đọc và chỉ dẫn định dạng, chạy cùng đợt với hai nhánh gốc"],
    ["Tự sửa harness mới có 24 lượt huấn luyện, Solver không tự nạp kỹ năng tiếng Việt", "Chèn sẵn kỹ năng và gắn kho tra cứu trước khi tăng số lượt huấn luyện"],
  ];
  body.append(make("div", "chain pair2", `<p>Hạn chế</p><p>Hướng phát triển</p>${P.map(([a, b]) => `<div>${a}</div><div class="hot">${b}</div>`).join("")}`));
  body.append(make("p", "say", "Câu trả lời ngắn cho câu hỏi mở đầu: <b>tăng cường suy luận có ích khi nó bù đúng thứ mà câu hỏi còn thiếu,</b> là bước tính với Vi-DROP và là văn bản luật với Legal MC, và phải trả bằng số token lớn hơn nhiều lần."));
});

/* ---------------------------------------------------------------- the deck */
const HEAD = { /* title and one line of context, as short as a slide needs; the longer lede goes to the speaker's notes */
  "1A": ["Một điểm số không cho biết vì sao câu trả lời sai", "Qwen3.5-9B đạt 67,1% trên VMLU valid khi chỉ hỏi thẳng. Muốn tìm nguyên nhân thì gặp bốn khó khăn."],
  "1B": ["Năm câu hỏi nghiên cứu, từ chẩn đoán lỗi đến tự sửa harness", "CH2 mở ra hai hướng: suy luận từng bước dẫn tới CH3, văn bản pháp luật dẫn tới CH4."],
  "2A": ["Các khái niệm cần nắm trước khi xem kết quả", "Khóa luận chỉ đổi cách hỏi và phần mềm bao quanh, giữ nguyên trọng số của mô hình trả lời."],
  "2B": ["Bốn khoảng trống của các nghiên cứu trước", "Mỗi hàng đi từ điều đã có, tới phần còn thiếu, tới việc khóa luận làm."],
  "3A": ["Hơn 68 nghìn câu trả lời, một quy trình sáu bước", "Kết quả về CoT dẫn tới vòng tự sửa, kết quả về văn bản luật dẫn tới phần agent."],
  "3B": ["Chẩn đoán trên dữ liệu có đáp án, đánh giá cuối trên dữ liệu mới", "Đường càng dày thì càng nhiều câu. Chọn một thí nghiệm để xem câu hỏi lấy từ đâu."],
  "3C": ["Vòng tự sửa chỉ hỏi lại khi mô hình chưa chắc", "Câu thật trong VMLU dev. Xác suất, đáp án và lập luận là bản ghi của lượt chạy."],
  "4A": ["Không mô hình nào dẫn đầu ở mọi bộ", "Bốn mô hình được hỏi thẳng cùng 2.043 câu. Mỗi hàng là một bộ; càng về bên phải điểm càng cao."],
  "4B": ["Thử làm giám khảo", "Sáu câu trả lời thật của Qwen, đều bị so khớp chữ (EM) chấm sai. Bạn chấm thế nào?"],
  "4C": ["58% số câu đọc hiểu bị EM chấm sai vẫn đúng nghĩa", "Mỗi ô tròn là một trong 967 câu đọc hiểu mà Qwen được hỏi thẳng."],
  "4D": ["CoT giúp Qwen rõ nhất ở câu cần tính toán", "1.239 câu của tập thiết kế. Điểm là trung bình hai lượt; số câu đổi kết quả đếm ở lượt 1."],
  "4E": ["Phần CoT sửa đúng vượt xa mức may mắn khi chỉ hỏi lại", "Ở temperature 1,0, hỏi lại y nguyên cũng có thể đổi sai thành đúng, nên phải so với chính việc hỏi lại."],
  "4F": ["Đúng điều luật nâng Qwen từ 85,1% lên 92,9%", "Kiểm tra xem điều Legal MC còn thiếu có phải là văn bản luật không."],
  "4G": ["Ngưỡng 0,80: hỏi lại 45,9% số câu mà gần bằng CoT cho mọi câu", "660 câu VMLU valid dùng để thiết kế. Câu có xác suất dưới ngưỡng được hỏi lại bằng một lần CoT."],
  "4H": ["Vòng tự sửa nâng Qwen 7,3 điểm trên 603 câu mới", "Câu lấy từ VMLU dev và VM14K, chưa dùng khi thiết kế. Trục ngang là token mỗi câu, thang log."],
  "4I": ["Trên sáu bộ, vòng tự sửa hơn hỏi thẳng ở 4 trong 12 phép so", "Hiệu chỉnh Holm trên cả 12 phép so. Ô tô đậm là phép so có ý nghĩa thống kê."],
  "4J": ["Trên 9.833 câu VMLU test, Qwen tăng 9,54 và MiMo tăng 4,39 điểm", "vmlu.ai chấm và không công bố đáp án, nên tập này chưa từng dùng để thiết kế."],
  "5A": ["Cùng mô hình, cùng công cụ, cùng kho văn bản; chỉ khác harness", "Mô hình tự tìm và đọc 335 văn bản pháp luật, thay vì được đưa sẵn đoạn luật."],
  "5B": ["Qwen đọc luật trong dsh, nhưng trả lời ngay trong omp", "Điều 7 Luật Khiếu nại đã nằm trong kết quả grep của omp, nhưng Qwen không mở văn bản ra đọc."],
  "5C": ["Trên trắc nghiệm luật, omp làm Qwen kém đi nhưng giúp MiMo", "Hiệu điểm omp trừ dsh, kèm khoảng tin cậy 95%. Đổi cách chấm thì kết luận đổi theo."],
  "5D": ["Đổi system prompt làm giảm khoảng một nửa chênh lệch", "Chênh lệch là hiệu omp − dsh của MiMo trừ hiệu tương ứng của Qwen. Chỉ thay phần thân system prompt của omp."],
  "5E": ["Tra cứu giúp nhiều khi mô hình chưa có sẵn kiến thức", "Mỗi hàng là một cách hỏi; đường nối cho thấy cùng một mô hình đổi điểm ra sao."],
  "6A": ["Để một mô hình nhỏ tự sửa harness cho mô hình trả lời", "Chương 5 cho thấy phải chỉnh harness riêng cho từng mô hình. Phần B thử tự động hóa việc đó trên OpenCode CLI."],
  "6B": ["Bản vá tốt nhất trên tập phát triển lại kém nhất ngoài miền", "Harness gốc, bản vá của Proposer chưa huấn luyện (Base*), và bản vá sau huấn luyện (GRPO*)."],
  "6C": ["Bản vá dễ áp dụng hơn, nhưng điểm chưa vượt ngưỡng nhiễu", "100 câu ở các miền mà mô hình còn yếu, cùng toán tiếng Anh làm đối chứng."],
  "6D": ["Solver bỏ qua mọi kỹ năng tiếng Việt đứng riêng", "OpenCode chỉ cho Solver thấy tên và mô tả ngắn. Ô tô đậm là câu hỏi có gọi kỹ năng."],
  "7A": ["Trả lời năm câu hỏi nghiên cứu", ""],
  "7B": ["Cách đo là một phần của kết quả", "Bốn trường hợp mà đổi cách đo thì đổi kết luận."],
  "7C": ["Hạn chế và hướng phát triển", ""],
};
/* How far each slide's content is enlarged: the largest step at which every state still fits. Measured by measure_fit.py. */
const ZOOM = { "1A": 1.24, "1B": 1.2, "2A": 1.24, "2B": 1.06, "3A": 1.24, "3B": 1.02, "4A": 1.02, "4B": 1.24, "4C": 1.02, "4D": 1.16, "4E": 1.24, "4F": 1.16, "4G": 1.24, "4H": 1.24, "4I": 1.14, "5A": 0.98, "5C": 1.24, "5D": 1.12, "5E": 1.12, "6A": 1.24, "6B": 1.14, "6C": 1.24, "6D": 1.14, "7A": 1.04, "7B": 1.14, "7C": 1.02 };
const OPENERS = [null, "Vì sao một điểm số là chưa đủ, và năm câu hỏi nghiên cứu.", "Các khái niệm cần dùng, và khoảng trống mà khóa luận nhắm tới.",
  "Quy trình, dữ liệu, mô hình và vòng tự sửa.", "Trả lời CH1, CH2 và CH3: mô hình sai ở đâu, sửa bằng cách nào, tốn bao nhiêu.",
  "Trả lời CH4: khi mô hình tự tra văn bản luật, harness ảnh hưởng tới đâu.", "Trả lời CH5: một mô hình cỡ 9B có tự sửa được harness không.",
  "Câu trả lời cho năm câu hỏi, và những việc còn lại."];
/* The slides the arrow keys walk through in a defence talk. The others are kept for questions; the map changes this list. */
const TALK = ["0A", "1A", "1B", "3A", "3C", "4", "4A", "4C", "4D", "4F", "4H", "4J", "5", "5A", "5C", "5D", "6", "6A", "6C", "7A", "7C"];

const $ = id => document.getElementById(id), deck = $("deck"), root = document.documentElement;
const store = { get: k => { try { return localStorage.getItem("kltn-" + k); } catch { return null; } }, set: (k, v) => { try { localStorage.setItem("kltn-" + k, v); } catch { /* storage is off: the choice lasts for this visit */ } } };
const seq = {}; STEPS.forEach(s => { seq[s.ch] = (seq[s.ch] || 0) + 1; s.code = s.ch + String.fromCharCode(64 + seq[s.ch]); s.note = s.lede; [s.title, s.lede] = HEAD[s.code] || [s.title, ""]; });
const SLIDES = STEPS.flatMap(s => s.ch && s.code.endsWith("A") ? [{ ch: s.ch, code: String(s.ch), title: CHAPTERS[s.ch], opener: true, note: OPENERS[s.ch] }, s] : [s]);
const route = new Set((store.get("route") || TALK.join()).split(","));
let now = 0, back = [];

SLIDES.forEach(s => {
  const hero = s.opener || s.ch === 0;
  const e = make("section", "slide" + (hero ? " hero" : ""), hero ? "" : `<h1>${s.title}</h1>${s.lede ? `<p class="lede">${s.lede}</p>` : ""}`);
  e.dataset.code = s.code; e.setAttribute("aria-label", `Slide ${s.code}: ${s.title}`); e.style.setProperty("--d", (s.ch / 7).toFixed(2));
  const hold = make("div", "hold"); s.body = make("div", "body"); s.body.style.setProperty("--z", ZOOM[s.code] || 1); hold.append(s.body); e.append(hold); deck.append(e); s.el = e;
  if (s.opener) {
    const own = STEPS.filter(x => x.ch === s.ch);
    s.body.innerHTML = `<div class="open"><p class="open-n">${s.ch}</p><div><h1>${s.title}</h1><p class="open-s">${OPENERS[s.ch]}</p></div></div><ol class="agenda${own.length > 5 ? " long" : ""}">${own.map(x => `<li><button type="button" data-go="${x.code}"><b>${x.code}</b><span>${x.title}</span></button></li>`).join("")}</ol>`;
  } else s.build(s.body);
  if (s.source) e.append(make("p", "source", `Trong khóa luận: ${s.source.charAt(0).toLowerCase() + s.source.slice(1)}${/[.]$/.test(s.source) ? "" : "."}`));
});

/* ---------------------------------------------------------------- moving through it */
const inTalk = i => route.has(SLIDES[i].code);
const next = i => { for (let k = i + 1; k < SLIDES.length; k++) if (inTalk(k)) return k; return -1; };
const prev = i => { for (let k = i - 1; k >= 0; k--) if (inTalk(k)) return k; return -1; };
function show(i, end = false) {
  const s = SLIDES[i], b = s.body; now = i;
  SLIDES.forEach((o, k) => { o.el.classList.toggle("on", k === i); o.el.classList.toggle("before", k < i); o.el.inert = k !== i; });
  document.body.classList.toggle("at-sea", s.el.classList.contains("hero")); root.style.setProperty("--d", (s.ch / 7).toFixed(2));
  if (b.beats) { b.at = end ? b.beats.length - 1 : 0; b.beats[b.at](); }
  s.el.querySelectorAll(".rail").forEach(thumb);
  if (!calm && !end) { s.el.classList.add("pre"); void s.el.offsetWidth; s.el.classList.remove("pre"); b.enter?.(); }
  history.replaceState(null, "", "#" + s.code); hideTip(); scrollTo(0, 0); paint(); dock();
}
function forward() {
  const b = SLIDES[now].body;
  if (b.beats && b.at < b.beats.length - 1) { b.at++; b.beats[b.at](); dock(); } else skip(1);
}
function backward() {
  const b = SLIDES[now].body;
  if (b.beats && b.at > 0) { b.at--; b.beats[b.at](); dock(); } else { const k = prev(now); if (k >= 0) show(k, true); }
}
function skip(d) { const k = d > 0 ? next(now) : prev(now); if (k >= 0) show(k); else toast(d > 0 ? "Hết phần trình bày. Bấm O để mở bản đồ slide." : "Đây là slide đầu."); }
function jump(code) {
  const i = SLIDES.findIndex(s => s.code === code); if (i < 0) return false;
  if (i !== now && live) back.push(now); show(i); return true;
}
document.addEventListener("click", e => { const b = e.target.closest("[data-go]"); if (b) { closeMap(); jump(b.dataset.go); deck.focus({ preventScroll: true }); } });

/* ---------------------------------------------------------------- depth: the menu on the left edge */
const depth = $("depth");
depth.innerHTML = SLIDES.map(s => `<button type="button" data-go="${s.code}" class="${s.opener || !s.ch ? "head" : ""}" ${tip(`${s.code}. ${s.title}`)} aria-label="Slide ${s.code}: ${esc(s.title)}"><span>${s.opener ? s.ch : s.ch ? "" : "0"}</span></button>`).join("");
function dock() {
  const s = SLIDES[now], n = s.body.beats?.length || 1;
  [...depth.children].forEach((b, i) => {
    b.classList.toggle("past", i < now); b.classList.toggle("spare", !inTalk(i));
    if (i === now) b.setAttribute("aria-current", "true"); else b.removeAttribute("aria-current");
    b.firstChild.textContent = i === now ? SLIDES[i].code : SLIDES[i].opener ? SLIDES[i].ch : SLIDES[i].ch ? "" : "0";
  });
  $("pips").innerHTML = n > 1 ? Array.from({ length: n }, (_, i) => `<i class="${i <= s.body.at ? "on" : ""}"></i>`).join("") : "";
  $("count").textContent = inTalk(now) ? s.code : `${s.code}, dự phòng`;
  speakerSync();
}

/* ---------------------------------------------------------------- the map of all slides */
const COLS = 8, TW = 138, map = make("div", "map-ui"); map.hidden = true;
map.innerHTML = `<div class="map-top"><input type="search" id="find" placeholder="Tìm slide, ví dụ: ngưỡng, Vi-DROP, 4C" aria-label="Tìm slide" autocomplete="off"><p>Dấu <b class="tick on">✓</b> là slide nằm trong phần trình bày; bấm vào dấu để thêm hoặc bớt. <span id="talk-n"></span></p><button type="button" class="ghost" id="talk-all"></button></div>`
  + SLIDES.map((s, i) => { const x = 66 + (i % COLS) * 150, y = 74 + Math.floor(i / COLS) * 129; s.el.style.cssText += `;--mx:${x}px;--my:${y}px;--ms:${TW / 1280}`;
    return `<div class="thumb" style="left:${x}px;top:${y}px" data-i="${i}"><button type="button" class="thumb-go" data-go="${s.code}" aria-label="Mở slide ${s.code}: ${esc(s.title)}"></button><p><b>${s.code}</b> ${s.title}</p><button type="button" class="tick" data-tick="${i}"></button></div>`; }).join("");
deck.append(map);
const plain = t => t.normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/đ/gi, "d").toLowerCase();
const heads = SLIDES.map(s => plain(`${s.code} ${s.title}`)), words = SLIDES.map((s, i) => `${heads[i]} ${plain(`${s.lede || ""} ${s.note || ""} ${s.opener ? "" : s.el.textContent}`)}`);
function ticks() {
  map.querySelectorAll("[data-tick]").forEach(b => { const on = inTalk(+b.dataset.tick), s = SLIDES[b.dataset.tick]; b.classList.toggle("on", on); b.textContent = on ? "✓" : ""; b.setAttribute("aria-pressed", on); b.setAttribute("aria-label", `Slide ${s.code} nằm trong phần trình bày`); });
  $("talk-n").textContent = `Đang có ${route.size} trên ${SLIDES.length}.`;
  $("talk-all").textContent = route.size === SLIDES.length ? "Về bộ rút gọn" : "Chọn tất cả"; store.set("route", [...route].join()); dock();
}
function openMap() {
  if (root.classList.contains("phone")) { document.body.classList.toggle("menu"); return; }
  map.hidden = false; deck.classList.add("map"); document.body.classList.add("mapping"); SLIDES.forEach(s => { s.el.inert = true; }); mode("");
  map.querySelectorAll(".thumb").forEach(t => t.classList.toggle("cur", +t.dataset.i === now)); $("find").value = ""; filter(); ticks(); $("find").focus({ preventScroll: true });
}
function closeMap() { document.body.classList.remove("menu"); if (map.hidden) return; map.hidden = true; deck.classList.remove("map"); document.body.classList.remove("mapping"); SLIDES[now].el.inert = false; deck.focus({ preventScroll: true }); }
function filter() {
  const q = plain($("find").value.trim()).split(/\s+/).filter(Boolean); let first = -1, best = -1;
  SLIDES.forEach((s, i) => { const hit = q.every(w => words[i].includes(w)); if (hit && first < 0) first = i; if (best < 0 && q.every(w => heads[i].includes(w))) best = i; s.el.classList.toggle("dim", !hit); map.querySelector(`.thumb[data-i="${i}"]`).classList.toggle("dim", !hit); });
  return best < 0 ? first : best;
}
$("find").addEventListener("input", filter);
$("find").addEventListener("keydown", e => { if (e.key === "Enter") { const i = $("find").value.trim() ? filter() : now; if (i >= 0) { closeMap(); if (i !== now) jump(SLIDES[i].code); } } });
map.addEventListener("click", e => { const b = e.target.closest("[data-tick]"); if (b) { const c = SLIDES[b.dataset.tick].code; if (route.has(c)) route.delete(c); else route.add(c); ticks(); } });
$("talk-all").addEventListener("click", () => { const all = route.size < SLIDES.length; route.clear(); (all ? SLIDES.map(s => s.code) : TALK).forEach(c => route.add(c)); ticks(); });

/* ---------------------------------------------------------------- laser and pen */
const ink = $("ink"), pen = ink.getContext("2d"), drawn = {}; let tool = "", trail = [], stroke = null;
const view = () => { const r = deck.getBoundingClientRect(); return { x: r.left, y: r.top, k: r.width / 1280 }; };
function paint() {
  const v = view(), R = devicePixelRatio || 1; pen.setTransform(R, 0, 0, R, 0, 0); pen.clearRect(0, 0, innerWidth, innerHeight); pen.lineCap = pen.lineJoin = "round";
  if (!deck.classList.contains("map")) (drawn[SLIDES[now].code] || []).forEach(p => { pen.strokeStyle = "#e5383b"; pen.lineWidth = 4 * v.k; pen.beginPath(); p.forEach(([x, y], i) => pen[i ? "lineTo" : "moveTo"](v.x + x * v.k, v.y + y * v.k)); pen.stroke(); });
  if (tool !== "laser") return;
  const t = performance.now(); trail = trail.filter(p => t - p[2] < 420);
  trail.forEach((p, i) => { if (!i) return; const a = 1 - (t - p[2]) / 420; pen.strokeStyle = `rgba(229,56,59,${a * .7})`; pen.lineWidth = 10 * v.k * a; pen.beginPath(); pen.moveTo(trail[i - 1][0], trail[i - 1][1]); pen.lineTo(p[0], p[1]); pen.stroke(); });
  if (spot) { pen.fillStyle = "rgba(229,56,59,.25)"; pen.beginPath(); pen.arc(spot[0], spot[1], 13 * v.k, 0, 7); pen.fill(); pen.fillStyle = "#e5383b"; pen.beginPath(); pen.arc(spot[0], spot[1], 6 * v.k, 0, 7); pen.fill(); }
  if (trail.length) requestAnimationFrame(paint);
}
let spot = null;
function mode(m) {
  tool = tool === m ? "" : m; document.body.classList.toggle("laser", tool === "laser"); document.body.classList.toggle("drawing", tool === "pen");
  document.querySelectorAll("#tools [data-tool]").forEach(b => b.setAttribute("aria-pressed", b.dataset.tool === tool)); spot = null; trail = []; paint();
  if (tool === "pen") toast("Đang vẽ. Z bỏ nét cuối, X xóa hết, D để thôi vẽ.");
}
addEventListener("pointermove", e => { wake(); if (tool === "laser") { spot = [e.clientX, e.clientY]; trail.push([e.clientX, e.clientY, performance.now()]); requestAnimationFrame(paint); } });
const spotAt = e => { const v = view(); return [(e.clientX - v.x) / v.k, (e.clientY - v.y) / v.k]; };
ink.addEventListener("pointerdown", e => { stroke = [spotAt(e)]; (drawn[SLIDES[now].code] ||= []).push(stroke); ink.setPointerCapture(e.pointerId); });
ink.addEventListener("pointermove", e => { if (stroke) { stroke.push(spotAt(e)); paint(); } });
ink.addEventListener("pointerup", () => { stroke = null; });

/* ---------------------------------------------------------------- the speaker's window */
let desk = null, since = 0;
function speaker() {
  if (desk && !desk.closed) { desk.focus(); return; }
  desk = window.open("", "kltn-nguoi-noi", "popup,width=1180,height=760");
  if (!desk) { toast("Trình duyệt đang chặn cửa sổ mới. Hãy cho phép trang này mở cửa sổ bật lên rồi bấm S lần nữa."); return; }
  const d = desk.document; since = Date.now(); d.title = "Người nói: khóa luận"; d.documentElement.lang = "vi";
  d.head.innerHTML = `<meta charset="utf-8"><style>${$("css").textContent}</style>`; d.body.className = "speaker";
  d.body.innerHTML = `<header><p class="sp-time" id="sp-time">00:00</p><button class="ghost" id="sp-zero" type="button">Đặt lại đồng hồ</button><p id="sp-clock"></p><p id="sp-where"></p><span></span><button class="act plain" id="sp-prev" type="button">Lùi</button><button class="act" id="sp-next" type="button">Tiếp</button></header>
    <section class="sp-now"><div class="sp-view" id="sp-a"></div><h2>Tiếp theo</h2><div class="sp-view small" id="sp-b"></div><p id="sp-after"></p></section>
    <section class="sp-say"><h2 id="sp-title"></h2><p id="sp-note"></p><ul class="points" id="sp-points"></ul><p class="quiet" id="sp-src"></p><label for="sp-own">Ghi chú của bạn, tự lưu trên máy này</label><textarea id="sp-own" rows="5"></textarea></section>`;
  const q = id => d.getElementById(id);
  q("sp-prev").onclick = backward; q("sp-next").onclick = forward; q("sp-zero").onclick = () => { since = Date.now(); clock(); };
  q("sp-own").addEventListener("input", e => store.set("note-" + SLIDES[now].code, e.target.value)); d.addEventListener("keydown", keys);
  speakerSync(); clock();
}
function clock() {
  if (!desk || desk.closed) return; const s = Math.floor((Date.now() - since) / 1000), two = n => String(n).padStart(2, "0"), d = desk.document, t = new Date();
  d.getElementById("sp-time").textContent = `${two(Math.floor(s / 60))}:${two(s % 60)}`; d.getElementById("sp-clock").textContent = `Bây giờ ${two(t.getHours())}:${two(t.getMinutes())}`;
}
setInterval(clock, 1000);
function speakerSync() {
  if (!desk || desk.closed) return; const d = desk.document, q = id => d.getElementById(id), s = SLIDES[now], b = s.body, more = b.beats && b.at < b.beats.length - 1, k = next(now), n = SLIDES[k];
  if (!q("sp-a")) return;
  const put = (host, x) => { const c = d.importNode(x.el, true); c.className = "slide on" + (x.el.classList.contains("hero") ? " hero" : ""); c.inert = true; host.replaceChildren(c); };
  put(q("sp-a"), s); if (n) put(q("sp-b"), n); else q("sp-b").replaceChildren();
  const list = SLIDES.filter((x, i) => inTalk(i)), at = list.indexOf(s);
  q("sp-where").textContent = at < 0 ? `Slide ${s.code}, dự phòng` : `Slide ${s.code}, thứ ${at + 1} trên ${list.length}`;
  q("sp-title").textContent = s.title; q("sp-note").textContent = s.note || ""; q("sp-src").textContent = s.el.querySelector(".source")?.textContent || "";
  q("sp-points").innerHTML = [...s.el.querySelectorAll(".points li")].map(li => `<li>${esc(li.textContent)}</li>`).join("");
  q("sp-after").textContent = (more ? `Còn ${b.beats.length - 1 - b.at} trạng thái trên slide này, rồi tới: ` : "") + (n ? `${n.code}. ${n.title}` : "hết phần trình bày");
  if (d.activeElement !== q("sp-own")) q("sp-own").value = store.get("note-" + s.code) || "";
}

/* ---------------------------------------------------------------- tools, keys, touch */
const icon = p => `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${p}"/></svg>`;
$("prev").innerHTML = icon("M15 5l-7 7 7 7"); $("next").innerHTML = icon("M9 5l7 7-7 7");
const TOOLS = [["map", "O", "Bản đồ slide", "M4 5h6v5H4zM14 5h6v5h-6zM4 14h6v5H4zM14 14h6v5h-6z", () => map.hidden ? openMap() : closeMap()], ["speaker", "S", "Cửa sổ người nói", "M4 5h16v10H4zM8 19h8M12 15v4", speaker],
  ["laser", "L", "Con trỏ laser", "M12 12m-2.5 0a2.5 2.5 0 1 0 5 0a2.5 2.5 0 1 0-5 0M12 3v3M12 18v3M3 12h3M18 12h3", () => mode("laser")], ["pen", "D", "Vẽ lên slide", "M5 19l1-4L16 5l3 3L9 18zM14 7l3 3", () => mode("pen")],
  ["full", "F", "Toàn màn hình", "M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5", () => { if (document.fullscreenElement) document.exitFullscreen(); else root.requestFullscreen?.().catch(() => toast("Trình duyệt không cho mở toàn màn hình.")); }], ["help", "?", "Phím tắt", "M9 9a3 3 0 1 1 4 2.8c-.7.3-1 .8-1 1.7M12 17v.5", () => $("help").open ? $("help").close() : $("help").showModal()]];
$("tools").innerHTML = TOOLS.map(([id, key, name, p]) => `<button type="button" data-tool="${id}" aria-label="${name}" ${tip(`${name} (${key})`)}>${icon(p)}</button>`).join("");
$("tools").addEventListener("click", e => { const b = e.target.closest("[data-tool]"); if (b) TOOLS.find(t => t[0] === b.dataset.tool)[4](); });
$("help").innerHTML = `<h2>Phím tắt</h2><dl>${[["→ hoặc PageDown, phím cách", "Trạng thái kế tiếp, rồi slide kế tiếp"], ["← hoặc PageUp", "Lùi lại"], ["↓ và ↑", "Sang hẳn slide sau hoặc slide trước"], ["4 rồi C", "Tới slide 4C; chỉ gõ 4 thì tới trang mở Chương 4"], ["Backspace", "Về slide vừa xem trước khi nhảy"], ["O hoặc /", "Bản đồ slide và ô tìm kiếm"], ["S", "Cửa sổ người nói: ghi chú, đồng hồ, slide kế"], ["L", "Con trỏ laser"], ["D", "Vẽ lên slide; Z bỏ nét cuối, X xóa hết"], ["B", "Màn hình trống"], ["F", "Toàn màn hình"]].map(([k, t]) => `<dt>${k}</dt><dd>${t}</dd>`).join("")}</dl><form method="dialog"><button class="act">Đóng</button></form>`;
let quiet; function wake() { document.body.classList.add("awake"); clearTimeout(quiet); quiet = setTimeout(() => document.body.classList.remove("awake"), 2400); }
let hush; function toast(t) { $("toast").textContent = t; $("toast").hidden = false; clearTimeout(hush); hush = setTimeout(() => { $("toast").hidden = true; }, 3600); }
$("prev").addEventListener("click", backward); $("next").addEventListener("click", forward); $("blank").addEventListener("click", () => { $("blank").hidden = true; });
let typed = "", clear;
function keys(e) {
  if (e.ctrlKey || e.metaKey || e.altKey || $("help").open) return;
  if (e.key === "Escape") { if (!$("blank").hidden) $("blank").hidden = true; else if (!map.hidden) closeMap(); else if (tool) mode(""); return; }
  if (e.target.matches?.("input, textarea")) return;
  const k = e.key, low = k.toLowerCase(), hit = f => { e.preventDefault(); f(); };
  if (!$("blank").hidden) { hit(() => { $("blank").hidden = true; }); return; }
  if (typed && /^[a-j]$/.test(low)) { hit(() => { if (jump(typed + k.toUpperCase())) closeMap(); typed = ""; }); return; }
  if (/^[0-7]$/.test(k)) { typed = k; clearTimeout(clear); clear = setTimeout(() => { typed = ""; }, 1500); closeMap(); jump(k === "0" ? "0A" : k); return; }
  if (k === " " && e.target.closest?.("button, summary")) return;
  if (!map.hidden) { if (low === "o") hit(closeMap); else if (k === "/") hit(() => $("find").focus()); return; }
  if (["ArrowRight", "PageDown", " "].includes(k)) hit(forward);
  else if (["ArrowLeft", "PageUp"].includes(k)) hit(backward);
  else if (k === "ArrowDown") hit(() => skip(1)); else if (k === "ArrowUp") hit(() => skip(-1));
  else if (k === "Home") hit(() => show(0)); else if (k === "End") hit(() => show(SLIDES.length - 1));
  else if (k === "Backspace") hit(() => { if (back.length) show(back.pop()); });
  else if (low === "o" || k === "/") hit(openMap); else if (low === "b") hit(() => { $("blank").hidden = false; });
  else if (low === "z" || low === "x") { const list = drawn[SLIDES[now].code]; if (list) { if (low === "z") list.pop(); else list.length = 0; paint(); } }
  else { const t = TOOLS.find(x => x[1].toLowerCase() === low); if (t) hit(t[4]); }
}
document.addEventListener("keydown", keys);
let touch; deck.addEventListener("touchstart", e => { touch = e.touches.length === 1 ? [e.touches[0].clientX, e.touches[0].clientY] : null; }, { passive: true });
deck.addEventListener("touchend", e => { if (!touch || e.target.closest("input, .subj, .graph")) return; const dx = e.changedTouches[0].clientX - touch[0], dy = e.changedTouches[0].clientY - touch[1]; if (Math.abs(dx) > 70 && Math.abs(dx) > 2 * Math.abs(dy)) (dx < 0 ? forward : backward)(); }, { passive: true });
addEventListener("hashchange", () => jump(decodeURIComponent(location.hash.slice(1))));

const tipBox = $("tip"), hideTip = () => { tipBox.hidden = true; };
function showTip(t, x, y) {
  tipBox.textContent = t; tipBox.hidden = false; const r = tipBox.getBoundingClientRect();
  tipBox.style.left = Math.min(Math.max(8, x + 14), innerWidth - r.width - 8) + "px"; tipBox.style.top = (y + 18 + r.height > innerHeight ? y - r.height - 10 : y + 18) + "px";
}
document.addEventListener("pointermove", e => { const t = e.target.closest?.("[data-tip]"); if (t && e.pointerType !== "touch" && !tool) showTip(t.dataset.tip, e.clientX, e.clientY); else hideTip(); });
document.addEventListener("pointerdown", e => { const t = e.target.closest?.("[data-tip]"); if (t && e.pointerType === "touch") showTip(t.dataset.tip, e.clientX, e.clientY); });
[depth, $("dock")].forEach(h => { h.addEventListener("focusin", e => { const t = e.target.closest("[data-tip]"); if (t?.matches(":focus-visible")) { const r = t.getBoundingClientRect(); showTip(t.dataset.tip, r.right, r.top); } }); h.addEventListener("focusout", hideTip); });

/* The slide is a fixed 1280 × 720 canvas scaled to the window, so every screen shows the same layout. Phones get a scrolling page instead. */
function size() {
  root.classList.toggle("phone", innerWidth < 700); root.style.setProperty("--k", Math.min(innerWidth / 1280, innerHeight / 720));
  const R = devicePixelRatio || 1; ink.width = innerWidth * R; ink.height = innerHeight * R; if (live) { paint(); SLIDES[now].el.querySelectorAll(".rail").forEach(thumb); }
}
addEventListener("resize", size); size();
document.fonts.ready.then(() => document.querySelectorAll(".rail").forEach(thumb));
{ const i = SLIDES.findIndex(s => s.code === location.hash.slice(1)); show(Math.max(0, i)); live = true; }
