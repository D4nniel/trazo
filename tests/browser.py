"""Browser QA with isolated contexts and entirely fictional fixtures."""
from contextlib import contextmanager
from io import BytesIO
from pathlib import Path
import json
import threading
from zipfile import ZipFile
from playwright.sync_api import sync_playwright, expect
from trazo.server import create_server
from trazo.replay import read_pdf
from trazo.examples import stacks

OUT = Path("output/qa")


@contextmanager
def studio(args=()):
    OUT.mkdir(exist_ok=True,parents=True)
    srv = create_server()
    thread = threading.Thread(target=srv.serve_forever,daemon=True)
    thread.start()
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(channel="chrome",headless=True,args=list(args))
            try:
                ctx=browser.new_context(viewport={"width":1440,"height":960},locale="es-PE")
                errors=[]
                page=ctx.new_page()
                page.set_default_timeout(5000)
                page.on("pageerror",lambda err:errors.append(str(err)[:100]))
                page.goto("http://"+srv.host+"/")
                page.wait_for_selector(".page")
                yield page,ctx
                assert not errors, errors
            finally:
                browser.close()
    finally:
        srv.shutdown()
        srv.server_close()
        thread.join()


def click_download(page, button, filename):
    with page.expect_download() as download:
        page.locator(button).click()
    path=OUT/filename
    download.value.save_as(path)
    return path


def app():
    with studio() as (p,ctx):
        assert p.locator(".page").count()==4
        p.screenshot(path=OUT/"mesa.png",full_page=True)
        p.locator("#mix").focus()
        p.keyboard.press("Enter")
        assert p.locator(".id b").all_text_contents()==["A1","B2","A2","B1"]
        p.screenshot(path=OUT/"orden.png",full_page=True)
        pdf=click_download(p,"#save","copia.pdf")
        assert len(read_pdf(pdf.read_bytes()).pages)==4
        p.locator("#build").click()
        p.locator("#reviewed").check()
        p.locator("#spec button").click()
        p.locator("#downloads").wait_for()
        f=click_download(p,"#zip","skill.zip")
        with ZipFile(f) as z:
            assert len(z.namelist())==5 and any(x.endswith("replay.py") for x in z.namelist())
        p.locator("#close").click()
        p.locator(".step textarea").first.fill("Texto revisado.")
        p.get_by_label("Insertar después",exact=True).first.click()
        p.locator("#note").fill("Acción intermedia")
        p.locator("#note").press("Enter")
        assert p.locator(".step textarea").first.input_value()=="Texto revisado."
        assert p.locator(".step textarea").nth(1).input_value()=="Acción intermedia"
        p.get_by_label("Eliminar paso",exact=True).nth(1).click()
        p.locator(".page").first.locator('button').nth(2).click()
        p.locator("#undo").click()
        p.locator(".page").first.locator('button').last.click()
        assert p.locator(".page").count()==3
        p.locator("#undo").click()
        p.locator(".page").first.drag_to(p.locator(".page").last)
        assert p.locator(".id b").last.text_content()=="A1"
        p.locator("#example").select_option("x")
        expect(p.locator('.page')).to_have_count(5)
        p.locator("#mix").click()
        assert "incompatibles" in p.locator("#message").inner_text()
        p.locator("#example").select_option("3")
        expect(p.locator('.page')).to_have_count(6)
        p.locator("#mix").click()
        path=click_download(p,"#save","seis.pdf")
        assert [int(line) for page in read_pdf(path.read_bytes()).pages for line in page.extract_text().splitlines() if line.strip().isdigit()]==[1,2,3,4,5,6]
        for i,raw in enumerate(stacks(2)):
            with p.expect_file_chooser() as fc:
                p.locator(["#front","#back"][i]).click()
            fc.value.set_files({"name":"omit-me.pdf","mimeType":"application/pdf","buffer":raw})
            expect(p.locator("#"+["front","back"][i]+" em")).to_contain_text("Archivo local")
        assert "omit-me" not in p.locator("body").inner_text()
        p.locator("button[data-view=tools]").click()
        p.locator("#tool").select_option("issue")
        p.locator("#utility button").first.click()
        p.locator("#result pre").wait_for()
        assert "omit-me" not in p.locator("#result").inner_text()
        p.locator("#tool").select_option("sound")
        p.locator("#csv").set_input_files({"name":"ejemplo.csv","mimeType":"text/csv","buffer":b"k,valor\na,0\nb,\nc,4\nd,4\n"})
        p.locator("#utility button").first.click()
        p.locator("audio").wait_for()
        assert "empate" in p.locator("#result").inner_text()
        p.reload()
        p.wait_for_selector(".page")
        for width in (1280,990,768,390,360):
            p.set_viewport_size({"width":width,"height":840})
            p.wait_for_timeout(100)
            assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"), width
            if width==390:p.screenshot(path=OUT/"movil.png",full_page=True)
        p.locator("button[data-view=record]").click()
        p.locator("#eventFile").set_input_files({"name":"eventos.json","mimeType":"application/json",
           "buffer":json.dumps({"version":1,"events":[{"code":"open","ms":1,"name":"NEVER_INCLUDE"},
           {"code":"save","ms":1200}]}).encode()})
        expect(p.locator(".pending")).to_have_count(2)
        assert "NEVER_INCLUDE" not in p.locator("body").inner_text()
        assert "Abrir" in p.locator(".pending textarea").first.input_value()
        p.locator(".resolve").first.click()
        p.locator(".resolve").first.click()
        p.locator("#eventFile").set_input_files({"name":"invalido.json","mimeType":"application/json",
           "buffer":json.dumps({"version":1,"events":[{"code":"unknown","ms":2}]}).encode()})
        expect(p.locator("#message")).to_contain_text("válido")
        expect(p.locator(".step")).to_have_count(2)
        p.locator("#note").fill("clave"+" = "+"contenido-ficticio")
        p.locator("#note").press("Enter")
        p.locator("#build").click()
        p.locator("#goal").fill("Revisar documento")
        p.locator("#check").fill("Verificar resultado")
        p.locator("#reviewed").check()
        p.locator("#spec button").click()
        p.locator("#specError").wait_for()
        assert "ficticio" not in p.locator("#specError").inner_text()
        assert not p.locator("#downloads").is_visible()
    print("OK browser, PDF, ZIP, retake, keyboard, mobile, CSV, private data")


if __name__=="__main__":
    app()
