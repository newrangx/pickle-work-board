import json
from playwright.sync_api import sync_playwright

BASE = "https://newrangx.github.io/pickle-work-board/"
OUT = "projects/pickle-work-board/preview"

def snap(pg):  # common: shots desktop+mobile, overflow, errors
    pass

def run(path, name, steps):
    out = {"page": name}
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width":1440,"height":900}, device_scale_factor=1)
        errs, cons = [], []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: cons.append(m.type+": "+m.text[:160]) if m.type=="error" else None)
        pg.goto(BASE+path, wait_until="networkidle"); pg.wait_for_timeout(500)
        out["overflow_desktop"] = pg.evaluate("document.documentElement.scrollWidth-window.innerWidth")
        pg.screenshot(path=f"{OUT}/{name}-1440.png")
        pg.set_viewport_size({"width":390,"height":844}); pg.wait_for_timeout(400)
        out["overflow_mobile"] = pg.evaluate("document.documentElement.scrollWidth-window.innerWidth")
        pg.screenshot(path=f"{OUT}/{name}-mobile.png")
        pg.set_viewport_size({"width":1440,"height":900}); pg.wait_for_timeout(300)
        out["checks"] = []
        for label, fn in steps:
            try:
                out["checks"].append([label,"OK",fn(pg)])
            except Exception as e:
                out["checks"].append([label,"FAIL",str(e)[:220]])
        out["pageerrors"]=errs; out["console"]=cons[:8]
        b.close()
    return out

def drag_close(pg, sel):
    box = pg.eval_on_selector(sel, "el=>{const r=el.getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+30}}")
    pg.mouse.move(box["x"], box["y"]); pg.mouse.down()
    pg.mouse.move(box["x"], box["y"]+200, steps=14); pg.mouse.up(); pg.wait_for_timeout(500)
    return pg.eval_on_selector(sel, "el=>getComputedStyle(el).transform + ' | ' + el.className")

gem = [
 ("필터: 진행 중", lambda pg: (pg.click("[data-status='진행 중']"), pg.wait_for_timeout(300), pg.inner_text("#resultCount"))[2]),
 ("필터: 전체", lambda pg: (pg.click("[data-status='전체']"), pg.wait_for_timeout(300), pg.inner_text("#resultCount"))[2]),
 ("검색 '한화'", lambda pg: (pg.fill("#searchInput","한화"), pg.wait_for_timeout(350), pg.inner_text("#resultCount"))[2]),
 ("검색 지우기", lambda pg: (pg.fill("#searchInput",""), pg.wait_for_timeout(350), pg.inner_text("#resultCount"))[2]),
 ("카드 클릭 → 드로어", lambda pg: (pg.click("#cardGrid > * >> nth=0"), pg.wait_for_timeout(500), pg.evaluate("document.querySelector('#detailDrawer').classList.contains('open') || getComputedStyle(document.querySelector('#detailDrawer')).transform"))[2]),
 ("드로어 스와이프 닫기", lambda pg: drag_close(pg, "#detailDrawer")),
 ("테마", lambda pg: (pg.click("#themeBtn"), pg.wait_for_timeout(250), pg.evaluate("document.documentElement.dataset.theme||document.body.dataset.theme"))[2]),
]

mus = [
 ("카테고리 외주·디자인", lambda pg: (pg.click("#catChips [data-cat='외주']") if pg.query_selector("#catChips [data-cat='외주']") else pg.click("#catChips button >> nth=2"), pg.wait_for_timeout(300), pg.evaluate("document.querySelectorAll('#list [data-id]').length"))[2]),
 ("카테고리 전체", lambda pg: (pg.click("#catChips button >> nth=0"), pg.wait_for_timeout(300), pg.evaluate("document.querySelectorAll('#list [data-id]').length"))[2]),
 ("검색 '한화'", lambda pg: (pg.fill("#search","한화"), pg.wait_for_timeout(350), pg.evaluate("document.querySelectorAll('#list [data-id]').length"))[2]),
 ("검색 지우기", lambda pg: (pg.fill("#search",""), pg.wait_for_timeout(350), pg.evaluate("document.querySelectorAll('#list [data-id]').length"))[2]),
 ("항목 클릭 → 드로어", lambda pg: (pg.click("#list [data-id] >> nth=0"), pg.wait_for_timeout(500), pg.evaluate("document.querySelector('#drawer').className + '|' + (document.querySelector('#dTitle').textContent||'')"))[2]),
 ("드로어 스와이프 닫기", lambda pg: drag_close(pg, "#drawer")),
 ("테마", lambda pg: (pg.click("#themeBtn"), pg.wait_for_timeout(250), pg.evaluate("document.documentElement.dataset.theme"))[2]),
]

if __name__ == "__main__":
    import sys
    which = sys.argv[1]
    print(json.dumps(run({"gemini":"gemini.html","muse":"muse.html"}[which], which, gem if which=="gemini" else mus), ensure_ascii=False, indent=1))
