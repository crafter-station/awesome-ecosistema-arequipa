"""Checks: README matches its generator, keyword H1, canonical links and TOC anchors."""
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_readme as br  # noqa: E402


class TestReadmeHeader(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = (ROOT / "README.md").read_text(encoding="utf-8")

    def test_h1_with_keywords(self):
        self.assertIn(f"# {br.H1}", self.text)

    def test_canonical_links_are_html_anchors(self):
        self.assertEqual(len(br.LINKS), 5)
        for label, url in br.LINKS.items():
            with self.subTest(label=label, url=url):
                self.assertIn(f'<a href="{url}">{label}</a>', self.text)
        links_lines = [
            line for line in self.text.splitlines()
            if all(url in line for url in br.LINKS.values())
        ]
        self.assertEqual(len(links_lines), 1)
        line = links_lines[0]
        self.assertTrue(line.startswith("<p "))
        self.assertIn("</p>", line)
        self.assertEqual(line.count("<a href="), 5)
        self.assertNotIn("](", line)

    def test_readme_matches_generator(self):
        self.assertTrue(
            self.text == br.build_readme(),
            "README.md was hand-edited or is stale: run python3 scripts/build_readme.py",
        )

    def test_toc_anchors_match_github(self):
        # Ids GitHub renders: the emoji is dropped, its invisible joiners are kept.
        expected = {
            "🎓 Universidades": "#-universidades",
            "👩\u200d💻 Comunidades tech": "#\u200d-comunidades-tech",
            "🛠\ufe0f Institutos y escuelas técnicas": "#\ufe0f-institutos-y-escuelas-técnicas",
            "🏛\ufe0f Estado y programas": "#\ufe0f-estado-y-programas",
            "🕸\ufe0f Redes": "#\ufe0f-redes",
        }
        titles = [title for _, title in br.CATS]
        for title, anchor in expected.items():
            with self.subTest(title=title):
                self.assertIn(title, titles)
                self.assertEqual(br.anchor(title), anchor)
                self.assertIn(f"]({anchor})", self.text)


if __name__ == "__main__":
    unittest.main()
