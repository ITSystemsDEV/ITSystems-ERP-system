"""Frappe-free checks for the IT Systems identity files (ADR-008).

Runs in CI without a bench: python -m unittest discover -s app/its_erp -p "test_*_contract.py"
"""

import json
import re
import runpy
import unittest
from pathlib import Path

APP = Path(__file__).resolve().parents[1]  # app/its_erp/its_erp
PUBLIC = APP / "public"
WORKSPACE = APP / "its_core" / "workspace" / "it_systems" / "it_systems.json"
SIDEBAR = APP / "its_core" / "sidebar" / "it_systems" / "it_systems.json"
CSS = PUBLIC / "css" / "its_brand.css"
ASSET_URL = re.compile(r"/assets/its_erp/([\w./-]+)")


def _asset_file(url_path: str) -> Path:
	return PUBLIC / url_path


class TestBrandingContract(unittest.TestCase):
	@classmethod
	def setUpClass(cls):
		cls.hooks = runpy.run_path(str(APP / "hooks.py"))
		cls.workspace = json.loads(WORKSPACE.read_text(encoding="utf8"))
		cls.sidebar = json.loads(SIDEBAR.read_text(encoding="utf8"))

	def test_every_referenced_asset_exists(self):
		sources = [APP / "hooks.py", APP / "its_core" / "branding.py", APP / "setup" / "branding.py"]
		found = set()
		for source in sources:
			found.update(ASSET_URL.findall(source.read_text(encoding="utf8")))
		self.assertTrue(found)
		for url_path in sorted(found):
			with self.subTest(asset=url_path):
				self.assertTrue(_asset_file(url_path).is_file(), f"missing public/{url_path}")

	def test_stylesheet_fonts_are_local(self):
		css = CSS.read_text(encoding="utf8")
		self.assertNotRegex(css, r"url\(\s*[\"']?(https?:)?//", "no external URLs (CSP, no CDN)")
		fonts = re.findall(r"url\(\"\.\./fonts/([\w.-]+)\"\)", css)
		self.assertEqual(len(fonts), 6)
		for name in fonts:
			with self.subTest(font=name):
				self.assertTrue((PUBLIC / "fonts" / name).is_file())

	def test_apps_screen_tile_opens_the_workspace(self):
		home = self.hooks["app_home"]
		(tile,) = self.hooks["add_to_apps_screen"]
		self.assertEqual(tile["route"], home)
		slug = self.workspace["name"].lower().replace(" ", "-")
		self.assertEqual(home, f"/desk/{slug}")

	def test_workspace_blocks_reference_its_rows(self):
		content = json.loads(self.workspace["content"])
		ids = [block["id"] for block in content]
		self.assertEqual(len(ids), len(set(ids)), "block ids must be unique")
		rows = {
			"shortcut": ("shortcut_name", {s["label"] for s in self.workspace["shortcuts"]}),
			"number_card": ("number_card_name", {n["label"] for n in self.workspace["number_cards"]}),
			"chart": ("chart_name", {c["label"] for c in self.workspace["charts"]}),
		}
		used = {kind: set() for kind in rows}
		for block in content:
			if block["type"] in rows:
				key, labels = rows[block["type"]]
				self.assertIn(block["data"][key], labels)
				used[block["type"]].add(block["data"][key])
		for kind, (_key, labels) in rows.items():
			self.assertEqual(used[kind], labels, f"every {kind} row is placed on the page")

	def test_sidebar_matches_the_workspace(self):
		self.assertEqual(self.sidebar["name"], self.workspace["name"])
		self.assertEqual(self.sidebar["module"], self.workspace["module"])
		home = self.sidebar["items"][0]
		self.assertEqual((home["link_type"], home["link_to"]), ("Workspace", self.workspace["name"]))
		for entry in self.sidebar["items"]:
			if entry.get("filters"):
				for row in json.loads(entry["filters"]):
					self.assertEqual(len(row), 4, "filters are [doctype, field, operator, value]")


if __name__ == "__main__":
	unittest.main()
