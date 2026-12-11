"""Run against the built offline HTML in real Chromium, with Playwright Python."""
from pathlib import Path
import json
import os
from playwright.sync_api import sync_playwright, expect

path=Path(__file__).resolve().parents[1]/"index.html"
checks=[]
with sync_playwright() as p:
    opts={"headless": True}
    if os.getenv("CHROMIUM_PATH"): opts["executable_path"]=os.environ["CHROMIUM_PATH"]
    browser=p.chromium.launch(**opts)
    version=browser.version
    page=browser.new_page(viewport={"width":1280,"height":800})
    errors=[]
    page.on("pageerror",lambda err: errors.append(str(err)))
    page.goto(path.as_uri())
    expect(page.locator("#academy-nav")).to_be_visible()
    checks.append("boot")
    page.get_by_role("button",name="Quốc phòng",exact=True).click()
    page.get_by_role("button",name="Danh mục định danh tham chiếu",exact=True).click()
    expect(page.get_by_text("216 mục tham chiếu",exact=False)).to_be_visible()
    checks.append("catalog_count")
    expect(page.get_by_text("9/216 mục đã đối chiếu tên",exact=False)).to_be_visible()
    checks.append("review_count")
    page.get_by_role("button",name="Trang sau",exact=True).click()
    expect(page.get_by_text("trang 2/9",exact=False)).to_be_visible()
    checks.append("pagination")
    search=page.get_by_label("Tìm định danh tham chiếu")
    search.fill("Trinity Pro")
    expect(page.get_by_text("Xác nhận tên",exact=True)).to_be_visible()
    expect(page.get_by_role("link",name="Baylor University – Trinity Pro VTOL UAV")).to_be_visible()
    checks.append("source_evidence")
    search.fill("__khong_co__")
    expect(page.get_by_text("0 mục tham chiếu",exact=False)).to_be_visible()
    checks.append("empty_search")
    page.get_by_role("button",name="Về quốc phòng",exact=True).click()
    page.get_by_role("button",name="Phòng thủ dân sự",exact=True).click()
    expect(page.get_by_text("Gặp vật thể nghi nguy hiểm",exact=False).first).to_be_visible()
    checks.append("safety")
    assert not errors, errors
    checks.append("no_page_errors")
    browser.close()
print(json.dumps({"browser":"Chromium","version":version,"checks":checks,"passed":len(checks)},ensure_ascii=False))
