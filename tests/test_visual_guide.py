import os
import re
import unittest
from PIL import Image


class TestVisualGuide(unittest.TestCase):
    GUIDE_PATH = "docs/ponytail-visual-user-guide.html"
    GIF_DIR = "docs/assets/guide"
    EXPECTED_GIFS = [
        "ladder-walkthrough.gif",
        "before-after-diff.gif",
        "antigravity-workflow.gif",
    ]
    EXPECTED_COMMANDS = [
        "/ponytail",
        "/ponytail-review",
        "/ponytail-audit",
        "/ponytail-debt",
        "/ponytail-gain",
        "/ponytail-help",
        "/ponytail-task-to-pr",
    ]

    def test_gifs_exist_and_are_animated(self):
        for name in self.EXPECTED_GIFS:
            path = os.path.join(self.GIF_DIR, name)
            self.assertTrue(os.path.isfile(path), f"Missing GIF: {path}")
            with Image.open(path) as img:
                self.assertTrue(getattr(img, "is_animated", False), f"GIF is not animated: {path}")
                self.assertGreaterEqual(img.n_frames, 6, f"Expected >= 6 frames in {path}, got {img.n_frames}")
                self.assertEqual(img.size, (800, 420), f"Expected 800x420 for {path}, got {img.size}")

    def test_html_guide_links_and_sections(self):
        self.assertTrue(os.path.isfile(self.GUIDE_PATH), f"Missing HTML guide: {self.GUIDE_PATH}")
        with open(self.GUIDE_PATH, "r", encoding="utf-8") as f:
            html = f.read()

        for name in self.EXPECTED_GIFS:
            rel_path = f"assets/guide/{name}"
            self.assertIn(rel_path, html, f"Guide missing GIF reference: {rel_path}")

        for cmd in self.EXPECTED_COMMANDS:
            self.assertIn(cmd, html, f"Guide missing command: {cmd}")

        self.assertIn("<svg", html, "Guide must include inline SVG flowcharts/graphs")
        self.assertIsNone(
            re.search(r'<script[^>]+src=["\']https?://', html, re.IGNORECASE),
            "Guide must not depend on external CDN scripts",
        )
        self.assertIsNone(
            re.search(r'<link[^>]+href=["\']https?://', html, re.IGNORECASE),
            "Guide must not depend on external CDN stylesheets",
        )
        self.assertNotIn("/ponytail band", html, "Guide must not instruct Antigravity users to run Claude-only /ponytail band")
        self.assertIn('[data-theme="dark"]', html, "Guide must include dark mode CSS theme")
        self.assertIn("toggleTheme", html, "Guide must include interactive dark mode toggle")
        self.assertIn("skip-link", html, "Guide must include keyboard skip-to-content link")
        self.assertIn("prefers-reduced-motion", html, "Guide must respect prefers-reduced-motion")
        self.assertIn("mobile-topbar", html, "Guide must include responsive mobile topbar")
        self.assertIn("selectRung", html, "Guide must include interactive 6-rung ladder explorer")


if __name__ == "__main__":
    unittest.main()
