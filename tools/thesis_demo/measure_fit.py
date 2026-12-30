"""Measure how far each slide's content can be enlarged, and write the result into page.js.

Run after changing a slide, then rebuild:
    uv run --no-project --with playwright python tools/thesis_demo/measure_fit.py          # measure and write ZOOM
    .venv/bin/python tools/thesis_demo/build.py
    uv run --no-project --with playwright python tools/thesis_demo/measure_fit.py --check  # list what overflows
Every state of every control is tried. Needs Google Chrome; reads the built page only.
"""
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
PAGE = HERE.parents[1] / "vmlu_docs/01_thesis_and_proposals/DEMO_KET_QUA_KLTN.html"
JS = r"""async (check)=>{ await document.fonts.ready; const out={};
 const st=document.createElement('style'); st.textContent='*,*::before,*::after{transition:none!important;animation:none!important}'; document.head.append(st);
 for(const s of SLIDES){ show(SLIDES.indexOf(s)); const b=s.body, fill=!!b.querySelector('.grow');
  const over=()=>{ let v=Math.max(b.scrollHeight-b.clientHeight, b.scrollWidth-b.clientWidth);
    const lim=b.getBoundingClientRect(); for(const e of b.querySelectorAll('*')){ if(e.closest('details:not([open])')&&!e.matches('summary')) continue; if(e.closest('.subj,.trace ol,.cot,pre,svg,.pbar,.fr,.sides,.db-track,.db-axis')&&!e.matches('.subj,.cot')) continue; const r=e.getBoundingClientRect(); if(r.width&&r.bottom>lim.bottom+1.5) v=Math.max(v,(r.bottom-lim.bottom)); if(r.width&&r.right>lim.right+3) v=Math.max(v,r.right-lim.right);} return v; };
  const states=function*(){ yield 'start'; if(b.beats) for(let i=0;i<b.beats.length;i++){ b.beats[i](); yield 'beat '+i; }
    const sel='.rail button,.node,.cell'; const n=b.querySelectorAll(sel).length; for(let i=0;i<n;i++){ const e=b.querySelectorAll(sel)[i]; if(!e) continue; e.click(); yield 'ctl '+e.textContent.trim().slice(0,16);
      if(s.code==='3C'){ for(let k=1;k<b.beats.length;k++){ b.beats[k](); yield 'round'; } for(const k of [0,1,2]){ const t=b.querySelector('[data-k="'+k+'"]'); if(t){ t.click(); yield 'cot '+k; b.querySelector('[data-k="'+k+'"]').click(); } } } }
    if(s.code==='4B') for(let k=0;k<6;k++){ b.querySelector('.act.plain').click(); yield 'graded'; const a=b.querySelector('.act:not(.plain)'); if(a&&k<5) a.click(); }
    if(s.code==='0A') for(const o of b.querySelectorAll('.opt')){ o.click(); yield 'answer'; }
    for(const d of b.querySelectorAll('details')){ d.open=true; yield 'open'; d.open=false; } };
  const worst=()=>{ let w=0,at=''; for(const x of states()){ const v=over(); if(v>w){w=v;at=x} } return [Math.round(w),at]; };
  if(check){ const w=worst(); if(w[0]>1) out[s.code]=w; continue; }
  if((fill&&s.code!=='3C')||s.opener||s.code==='0A'){ b.style.setProperty('--z',1); const w=worst(); out[s.code]=[1,w]; continue; }
  let z=({'3B':1.02,'3C':1.16}[s.code]||1.24),w; for(;;){ b.style.setProperty('--z',z.toFixed(2)); w=worst(); if(w[0]<=1||z<=.86) break; z-=.02; } out[s.code]=[+z.toFixed(2),w]; }
 return out; }"""


def main() -> int:
    check = "--check" in sys.argv
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        page = browser.new_page(viewport={"width": 1280, "height": 720})
        page.goto(PAGE.as_uri())
        found = page.evaluate(JS, check)
        browser.close()
    if check:
        print("everything fits" if not found else f"overflow in px, and the state: {found}")
        return 1 if found else 0
    bad = {code: worst for code, (_, worst) in found.items() if worst[0] > 1}
    if bad:
        print(f"does not fit even when reduced: {bad}")
        return 1
    table = ", ".join(f'"{code}": {scale}' for code, (scale, _) in sorted(found.items()) if scale != 1)
    path = HERE / "page.js"
    text, hits = re.subn(r"const ZOOM = \{.*?\};", lambda _: f"const ZOOM = {{ {table} }};", path.read_text(encoding="utf-8"), flags=re.S)
    if hits != 1:
        raise SystemExit("Error: page.js must define ZOOM once")
    path.write_text(text, encoding="utf-8")
    print(table)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
