"""Capture only a disposable QA tab in a separate headless Chromium profile."""
import json
import subprocess
from playwright.sync_api import expect
from .browser import studio, OUT

LABEL="Trazo QA source 7034"
QA_HTML="""<!doctype html><title>Trazo QA source 7034</title>
<body style="background:#14854b;margin:0"><div style="position:fixed;inset:30% 60% 30% 10%;background:#ff0000;color:white">FICTICIO</div></body>"""


def check_pixels(path):
    meta = json.loads(subprocess.check_output(["ffprobe","-loglevel","error","-show_streams","-of","json",path]))
    assert [x["codec_type"] for x in meta["streams"]]==["video"]
    raw = subprocess.check_output(["ffmpeg","-loglevel","error","-i",path,"-vf","scale=20:20:flags=neighbor,setpts=N/(15*TB)",
                                   "-fps_mode","passthrough","-f","rawvideo","-pix_fmt","rgb24","-"])
    count=len(raw)//1200
    assert count>=6
    green=blue=0
    for start in range(0,len(raw),1200):
        frame=raw[start:start+1200]
        def pixel(x,y):
            k=(20*y+x)*3
            return list(frame[k:k+3])
        for x in range(3,7):
            for y in range(7,13):
                assert max(pixel(x,y)) < 50, "Mask failed"
        r,g,b=pixel(15,10)
        assert not(r>140 and b>140), "Unexpected tab"
        assert not(r>180 and g>180), "Pause failed"
        green+=g>90 and r<70 and b<120
        blue+=b>130 and r<80
    assert green>0 and blue>0,(green,blue,count)
    print("PASS",count,"decoded video frames; shield and pause verified. Green",green,"blue",blue)


def test():
    with studio(["--auto-select-tab-capture-source-by-title="+LABEL,
                 "--disable-background-timer-throttling","--disable-renderer-backgrounding"]) as (p,ctx):
        target=ctx.new_page()
        target.set_viewport_size({"width":1440,"height":960})
        target.set_content(QA_HTML)
        other=ctx.new_page()
        other.set_content("<title>Not the QA tab</title><body style='background:magenta'>Excluded</body>")
        p.bring_to_front()
        p.locator("#goCapture").click()
        try:
            expect(p.locator("#begin")).to_be_visible(timeout=2800)
        except AssertionError:
            print("Capture state",p.locator("#state").inner_text())
            raise
        canvas=p.locator("#screen")
        canvas.scroll_into_view_if_needed()
        canvas.screenshot(path=OUT/"test-preview.png")
        box=canvas.bounding_box()
        p.mouse.move(box["x"]+.06*box["width"],box["y"]+.22*box["height"])
        p.mouse.down()
        p.mouse.move(box["x"]+.46*box["width"],box["y"]+.78*box["height"],steps=7)
        p.mouse.up()
        p.locator("#begin").click()
        p.locator("#markStep").click()
        expect(p.locator(".pending")).to_have_count(1)
        p.locator(".pending textarea").first.fill("Señalar el inicio.")
        p.locator(".resolve").first.click()
        p.wait_for_timeout(950)
        other.bring_to_front()
        p.wait_for_timeout(500)
        p.bring_to_front()
        p.locator("#pause").click()
        expect(p.locator("#markStep")).not_to_be_visible()
        target.evaluate("document.body.style.background='yellow'")
        p.wait_for_timeout(880)
        target.evaluate("document.body.style.background='#1849dc'")
        p.wait_for_timeout(360)
        p.locator("#pause").click()
        p.wait_for_timeout(850)
        target.evaluate("document.body.style.background='#14854b'")
        p.wait_for_timeout(1350)
        p.locator("#stop").click()
        expect(p.locator("#clips video")).to_have_count(1)
        expect(p.locator(".pending")).to_have_count(1)
        p.once("dialog",lambda d:d.accept())
        with p.expect_download() as dl:
            p.get_by_text("Guardar WebM",exact=True).click()
        dl.value.save_as(OUT/"test.webm")
        p.locator(".pending textarea").fill("Cambiar la vista de verde a azul.")
        p.locator(".resolve").click()
        p.locator("#choose").click()
        expect(p.locator("#begin")).to_be_visible()
        p.locator("#begin").click()
        p.wait_for_timeout(650)
        target.set_viewport_size({"width":960,"height":480})
        expect(p.locator("#running")).not_to_be_visible(timeout=4000)
        expect(p.locator("#clips video")).to_have_count(2)
        p.once("dialog",lambda d:d.accept())
        p.get_by_text("Descartar",exact=True).last.click()
        expect(p.locator("#clips video")).to_have_count(1)
    check_pixels(OUT/"test.webm")


if __name__=="__main__":
    test()
