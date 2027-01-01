"""Keep the public entry points usable without a connection."""
from html.parser import HTMLParser
from pathlib import Path
import unittest


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = []
        self.links = []
        self.feed(Path(path).read_text())

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key == "id":
                self.ids.append(value)
            if key in ("href", "src") and value:
                self.links.append(value)


class ReleaseTests(unittest.TestCase):
    def test_preboot_guide(self):
        self.assertFalse(Page("live/START-HERE.html").links)
        for name in ("START-HERE.html", "QUICK.TXT"):
            self.assertIn("/ping", Path("live", name).read_text())
            self.assertIn(name, Path("live/pack").read_text())
        self.assertIn("cat /QUICK.TXT", Path("live/grub.cfg").read_text())

    def test_site_links(self):
        page = Page("site/index.html")
        self.assertEqual(len(page.ids), len(set(page.ids)))
        for link in page.links:
            if link.startswith("#"):
                self.assertIn(link[1:], page.ids)
            elif ":" not in link:
                self.assertTrue((Path("site") / link).exists(), link)
        self.assertIn("os", page.ids)
        self.assertIn("station.webp", page.links)

    def test_no_remote_desktop_assets(self):
        for path in ("live/desk.html", "live/call.html"):
            for link in Page(path).links:
                if path == "live/desk.html" and link == "http://127.0.0.1:8788/":
                    self.assertIn("-i 127.0.0.1 -p 8788", Path("live/lh-library.service").read_text())
                    continue
                self.assertTrue(link.startswith("/") and not link.startswith("//"), link)
        for font in ("title.woff2", "text.woff2", "ridge.webp", "mark.svg"):
            self.assertTrue((Path("site") / font).is_file())
            self.assertIn("*.woff2" if font.endswith(".woff2") else font, Path("live/build").read_text())

    def test_setup_assets(self):
        page = Page("live/desk.html")
        for link in ("/address.png", "/START-HERE"):
            self.assertIn(link, page.links)
            self.assertIn(link, Path("watch.py").read_text())

    def test_recovery_guard(self):
        import subprocess
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            script = Path("live/reconnect").read_text().replace("/run/lh-no-link", folder+"/marker")
            for marked, interface, action, expected in [
                (False, "eth0", "up", ""), (True, "lo", "up", ""),
                (True, "eth0", "up", "--no-block try-restart lh.service")]:
                if marked:
                    Path(folder, "marker").touch()
                output = subprocess.check_output(["sh","-c",
                    'systemctl(){ if [ "$1" != is-active ]; then echo "$@"; fi; }\n'+script,
                    "dispatcher",interface,action],text=True)
                self.assertEqual(output.strip(),expected)
