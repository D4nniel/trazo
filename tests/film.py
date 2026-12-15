"""Record the demo application in a new headless profile using fictional scans."""
from .browser import studio,OUT
from playwright.sync_api import expect
import subprocess

LABEL="Trazo isolated demo 4519"


def record():
    with studio(["--auto-select-tab-capture-source-by-title="+LABEL,
                 "--disable-background-timer-throttling","--disable-renderer-backgrounding"]) as (p,ctx):
        target=ctx.new_page()
        target.set_viewport_size({"width":1440,"height":960})
        target.goto(p.url)
        target.wait_for_selector(".page")
        target.evaluate("t=>document.title=t",LABEL)
        target.wait_for_timeout(650)
        p.bring_to_front()
        p.locator("#goCapture").click()
        try:
            expect(p.locator("#begin")).to_be_visible()
        except AssertionError:
            print(p.locator("#state").inner_text())
            raise
        p.locator("#detect").uncheck()
        p.locator("#begin").click()
        target.bring_to_front()
        target.wait_for_timeout(1600)
        def click(css):
            target.locator(css).focus()
            target.wait_for_timeout(650)
            target.keyboard.press("Enter")
            target.wait_for_timeout(1550)
        click("#mix")
        click("#save")
        click("#build")
        target.locator("#reviewed").focus()
        target.keyboard.press("Space")
        target.wait_for_timeout(800)
        click("#spec button")
        expect(target.locator("#downloads")).to_be_visible()
        target.wait_for_timeout(1700)
        click("#zip")
        click("#close")
        target.locator("#example").select_option("3")
        expect(target.locator(".page")).to_have_count(6)
        target.wait_for_timeout(1400)
        click("#mix")
        target.wait_for_timeout(1800)
        p.bring_to_front()
        p.locator("#stop").click()
        expect(p.locator("#clips video")).to_have_count(1)
        p.once("dialog",lambda d:d.accept())
        with p.expect_download() as dl:
            p.get_by_text("Guardar WebM",exact=True).click()
        dl.value.save_as(OUT/"demo.webm")
    subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-i",OUT/"demo.webm",
                    "-map_metadata","-1","-an","-vf","fps=24,format=yuv420p","-c:v","libx264",
                    "-preset","veryfast","-crf","17","-movflags","+faststart",OUT/"Trazo.mp4"],check=True)


if __name__=="__main__":
    record()
