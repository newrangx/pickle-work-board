import sys, json
from playwright.sync_api import sync_playwright

BASE = "https://newrangx.github.io/pickle-work-board/"
OUT = "projects/pickle-work-board/preview"

def run(path, name, checks):
    res = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width":1440,"height":900}, device_scale_factor=1)
        errs, cons = [], []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: cons.append(m.type + ": " + m.text) if m.type in ("error","warning") else None)
        pg.goto(BASE + path, wait_until="networkidle")
        pg.wait_for_timeout(600)
        over = pg.evaluate("document.documentElement.scrollWidth - window.innerWidth")
        pg.screenshot(path=f"{OUT}/{name}-1440.png")
        # mobile
        pg.set_viewport_size({"width":390,"height":844})
        pg.wait_for_timeout(400)
        m_over = pg.evaluate("document.documentElement.scrollWidth - window.innerWidth")
        pg.screenshot(path=f"{OUT}/{name}-mobile.png")
        pg.set_viewport_size({"width":1440,"height":900})
        pg.wait_for_timeout(300)
        for label, fn in checks:
            try:
                out = fn(pg)
                res.append((label, "OK", out))
            except Exception as e:
                res.append((label, "FAIL", str(e)[:200]))
        b.close()
    return {"page": name, "overflow_desktop": over, "overflow_mobile": m_over,
            "pageerrors": errs, "console": cons[:10], "checks": res}

def pickle_checks():
    return [
      ("cat 외주·디자인 → 7건", lambda pg: (pg.click("text=외주·디자인 7"), pg.wait_for_timeout(250), pg.inner_text("#listN"))[2]),
      ("cat 전체 복귀", lambda pg: (pg.click("#cats button[data-cat='전체']"), pg.wait_for_timeout(200), pg.inner_text("#listN"))[2]),
      ("status 진행 중 → 9", lambda pg: (pg.click("#status button[data-st='진행 중']"), pg.wait_for_timeout(200), pg.inner_text("#listN"))[2]),
      ("status 전체 복귀", lambda pg: (pg.click("#status button[data-st='전체']"), pg.wait_for_timeout(200), pg.inner_text("#listN"))[2]),
      ("검색 '한화' → 1", lambda pg: (pg.fill("#q","한화"), pg.wait_for_timeout(200), pg.inner_text("#listN"))[2]),
      ("검색 지우기", lambda pg: (pg.fill("#q",""), pg.wait_for_timeout(200), pg.inner_text("#listN"))[2]),
      ("행 클릭 → 시트 열림", lambda pg: (pg.click("tr.row >> nth=4"), pg.wait_for_timeout(400), pg.eval_on_selector("#sheet","el=>el.classList.contains('on') && el.querySelector('#sTitle').textContent"))[2]),
      ("시트 드래그 120px → 닫힘", lambda pg: (pg.mouse.move(700,300), pg.mouse.down(), pg.mouse.move(700,430, steps=12), pg.mouse.up(), pg.wait_for_timeout(400), pg.eval_on_selector("#sheet","el=>el.classList.contains('on')"))[2]),
      ("테마 토글", lambda pg: (pg.click("#themeBtn"), pg.wait_for_timeout(200), pg.evaluate("document.documentElement.dataset.theme"))[2]),
      ("테마 원복", lambda pg: (pg.click("#themeBtn"), pg.wait_for_timeout(200), pg.evaluate("document.documentElement.dataset.theme"))[2]),
    ]

def gemini_checks():
    return [
      ("첫 항목 클릭 → 상세 패널", lambda pg: (pg.click("#taskGrid > * >> nth=0") if pg.query_selector("#taskGrid") else pg.click("article >> nth=0"), pg.wait_for_timeout(500), pg.evaluate("document.querySelectorAll('[class*=drawer],[class*=panel],[class*=detail]').length"))[2]),
      ("테마 버튼", lambda pg: (pg.click("#themeBtn"), pg.wait_for_timeout(200), pg.evaluate("document.documentElement.dataset.theme || document.body.dataset.theme || getComputedStyle(document.body).backgroundColor"))[2]),
    ]

def muse_checks():
    return [
      ("본문 렌더", lambda pg: pg.inner_text("body")[:40]),
      ("테마 버튼", lambda pg: (pg.click("[id*=theme]"), pg.wait_for_timeout(200), pg.evaluate("document.documentElement.dataset.theme || ''"))[2]),
    ]

if __name__ == "__main__":
    which = sys.argv[1]
    if which == "pickle":
        print(json.dumps(run("pickle.html","pickle",pickle_checks()), ensure_ascii=False, indent=1))
    elif which == "gemini":
        print(json.dumps(run("gemini.html","gemini",gemini_checks()), ensure_ascii=False, indent=1))
    elif which == "muse":
        print(json.dumps(run("muse.html","muse",muse_checks()), ensure_ascii=False, indent=1))
    else:
        print(json.dumps(run("index.html","index",[]), ensure_ascii=False, indent=1))
