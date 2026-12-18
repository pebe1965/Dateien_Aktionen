import json
import os
import re
import tempfile
import threading
import unittest
import urllib.request
from pathlib import Path
from http.server import ThreadingHTTPServer

# Isolierter Datenordner vor dem Import von config/fotos/gui
_TMP_DIR = tempfile.TemporaryDirectory()
os.environ["DATEIEN_AKTIONEN_DATA_DIR"] = _TMP_DIR.name
os.environ["AI_PROVIDER"] = "offline"

import config
import fotos
import gui


def _sample_index():
    return {
        "scanned_at": "2026-12-18T11:00:00",
        "albums": [
            {"id": "alb-1", "title": "Gardasee 2025", "count": 2},
            {"id": "alb-2", "title": "Belege", "count": 1},
        ],
        "items": [
            {
                "id": "img-1",
                "filename": "IMG_1001.HEIC",
                "type": "image",
                "subtypes": ["live"],
                "date": "2025-07-15T14:20:00",
                "ts": 1752582000.0,
                "size": 4 * 1024 * 1024,
                "w": 4032,
                "h": 3024,
                "dur": 0,
                "fav": True,
                "albums": ["alb-1"],
                "lat": 45.604,
                "lon": 10.635,  # Gardasee
            },
            {
                "id": "vid-1",
                "filename": "IMG_1002.MOV",
                "type": "video",
                "subtypes": [],
                "date": "2025-07-16T18:05:00",
                "ts": 1752681900.0,
                "size": 120 * 1024 * 1024,
                "w": 3840,
                "h": 2160,
                "dur": 42.5,
                "fav": False,
                "albums": ["alb-1"],
                "lat": 45.610,
                "lon": 10.640,  # Gardasee
            },
            {
                "id": "scr-1",
                "filename": "IMG_2001.PNG",
                "type": "image",
                "subtypes": ["screenshot"],
                "date": "2024-03-10T09:00:00",
                "ts": 1710057600.0,
                "size": 1 * 1024 * 1024,
                "w": 1179,
                "h": 2556,
                "dur": 0,
                "fav": False,
                "albums": [],
            },
            {
                "id": "img-muc",
                "filename": "IMG_3001.JPG",
                "type": "image",
                "subtypes": [],
                "date": "2026-01-05T12:00:00",
                "ts": 1767610800.0,
                "size": 3 * 1024 * 1024,
                "w": 3000,
                "h": 2000,
                "dur": 0,
                "fav": False,
                "albums": ["alb-2"],
                "lat": 48.137,
                "lon": 11.575,  # München
            },
            {
                "id": "img-nodate",
                "filename": "scan_alt.jpg",
                "type": "image",
                "subtypes": [],
                "date": "",
                "ts": 0.0,
                "size": 500 * 1024,
                "w": 1200,
                "h": 800,
                "dur": 0,
                "fav": False,
                "albums": [],
            },
        ],
    }


class TestFotosBackend(unittest.TestCase):
    def setUp(self):
        fotos._speichere_index(_sample_index())

    def test_filter_screenshots_and_ohne_album(self):
        res = fotos.abfrage({"typ": "screenshots"})
        self.assertEqual(res["gesamt"], 1)
        self.assertEqual(res["items"][0]["id"], "scr-1")

        res_ohne = fotos.abfrage({"album": "__ohne__"})
        self.assertEqual(res_ohne["gesamt"], 2)
        self.assertEqual({i["id"] for i in res_ohne["items"]}, {"scr-1", "img-nodate"})

    def test_filter_zeitraum_und_ohne_datum(self):
        res = fotos.abfrage({"von": "2025-07-01", "bis": "2025-07-31"})
        self.assertEqual(res["gesamt"], 2)

        res_nd = fotos.abfrage({"ohne_datum": True})
        self.assertEqual(res_nd["gesamt"], 1)
        self.assertEqual(res_nd["items"][0]["id"], "img-nodate")

    def test_filter_ort_umkreis_und_gps_status(self):
        # Gardasee Umkreis 25 km
        res = fotos.abfrage({
            "ort_filter": "umkreis",
            "lat": 45.60,
            "lon": 10.63,
            "radius_km": 25,
        })
        self.assertEqual(res["gesamt"], 2)
        self.assertEqual({i["id"] for i in res["items"]}, {"img-1", "vid-1"})

        # Ohne GPS
        res_ohne = fotos.abfrage({"ort_filter": "ohne"})
        self.assertEqual(res_ohne["gesamt"], 2)

    def test_filter_groesse_und_sortierung(self):
        res = fotos.abfrage({"min_mb": 50, "sort": "groesse_desc"})
        self.assertEqual(res["gesamt"], 1)
        self.assertEqual(res["items"][0]["id"], "vid-1")

        # Kleiner gleich 1 MB (z. B. kleine / stark komprimierte Bilder)
        res_klein = fotos.abfrage({"max_mb": 1.0, "sort": "groesse_asc"})
        self.assertEqual(res_klein["gesamt"], 2)
        self.assertEqual([i["id"] for i in res_klein["items"]], ["img-nodate", "scr-1"])

        # Niedrige Auflösung (< 1 MP): nur img-nodate (1200x800 = 0.96 MP)
        res_mp = fotos.abfrage({"max_mp": 1.0})
        self.assertEqual(res_mp["gesamt"], 1)
        self.assertEqual(res_mp["items"][0]["id"], "img-nodate")

    def test_export_plan_strukturen(self):
        ziel = Path(_TMP_DIR.name) / "export_test"
        plan_jm = fotos.baue_export_plan(
            ["img-1", "vid-1"], ziel, struktur="jahr_monat", format_typ="jpeg", datum_im_namen=True
        )
        self.assertEqual(len(plan_jm), 2)
        # Bild wird .jpg mit Datum, Video bleibt .MOV
        self.assertTrue(plan_jm[0]["target"].endswith("2025/2025-07/2025-07-15_IMG_1001.jpg"))
        self.assertTrue(plan_jm[1]["target"].endswith("2025/2025-07/2025-07-16_IMG_1002.MOV"))

        plan_alb = fotos.baue_export_plan(["img-1", "scr-1"], ziel, struktur="jahr_album")
        self.assertIn("/2025/Gardasee 2025/", plan_alb[0]["target"])
        self.assertIn("/2024/Unsortiert/", plan_alb[1]["target"])

    def test_unmounted_volume_rejected(self):
        with self.assertRaises(fotos.FotosFehler):
            fotos._pruefe_zielpfad("/Volumes/NichtVorhandenePlatte_XYZ_999/Fotos")

    def test_http_endpoints(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), gui.DashboardHandler)
        port = server.server_address[1]
        t = threading.Thread(target=server.serve_forever, daemon=True)
        t.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/fotos/status", timeout=5) as r:
                self.assertEqual(r.status, 200)
                st = json.loads(r.read().decode("utf-8"))
                self.assertTrue(st["hat_index"])
                self.assertEqual(st["anzahl"], 5)

            req = urllib.request.Request(
                f"http://127.0.0.1:{port}/api/fotos/abfrage",
                data=json.dumps({"typ": "videos"}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=5) as r:
                self.assertEqual(r.status, 200)
                ab = json.loads(r.read().decode("utf-8"))
                self.assertEqual(ab["gesamt"], 1)
                self.assertEqual(ab["items"][0]["id"], "vid-1")
        finally:
            server.shutdown()
            server.server_close()

    def test_album_pruefen_und_duplikat_schutz(self):
        info = fotos.pruefe_album_mitgliedschaft(["img-1", "scr-1"], "alb-1")
        self.assertEqual(info["gesamt"], 2)
        self.assertEqual(info["bereits_vorhanden"], 1)
        self.assertEqual(info["neu"], 1)

        # Wenn alle bereits im Album sind, wird kein Helfer-Aufruf nötig
        res = fotos.zu_album_hinzufuegen(["img-1", "vid-1"], album_id="alb-1")
        self.assertTrue(res["ok"])
        self.assertEqual(res["hinzugefuegt"], 0)
        self.assertEqual(res["bereits_vorhanden"], 2)

    def test_duplikat_gruppierung(self):
        items = [
            {"id": "orig", "type": "image", "w": 4032, "h": 3024, "size": 4_000_000, "fav": True, "albums": ["alb-1"], "date": "2025-07-15"},
            {"id": "wa_copy", "type": "image", "w": 1600, "h": 1200, "size": 300_000, "fav": False, "albums": [], "date": "2025-07-15"},
            {"id": "other", "type": "image", "w": 4032, "h": 3024, "size": 3_500_000, "fav": False, "albums": [], "date": "2025-07-16"},
        ]
        # Hamming-Distanz zwischen orig und wa_copy = 1 Bit; other komplett verschieden
        hashes = {
            "orig": "a1b2c3d4e5f60718",
            "wa_copy": "a1b2c3d4e5f60719",
            "other": "0f0f0f0f55aa55aa",
        }
        gruppen = fotos.finde_duplikat_gruppen(items, hashes, {"alb-1": "Urlaub"}, modus="exakt")
        self.assertEqual(len(gruppen), 1)
        self.assertEqual(len(gruppen[0]["items"]), 2)
        # Bestes Original wird automatisch zum Behalten markiert
        self.assertEqual(gruppen[0]["items"][0]["id"], "orig")
        self.assertTrue(gruppen[0]["items"][0]["behalten"])
        self.assertEqual(gruppen[0]["items"][1]["id"], "wa_copy")
        self.assertFalse(gruppen[0]["items"][1]["behalten"])
        self.assertEqual(gruppen[0]["einsparung_bytes"], 300_000)

    def test_html_ids_match_js(self):
        html = (Path(config.BASE_DIR) / "templates" / "index.html").read_text(encoding="utf-8")
        defined_ids = set(re.findall(r'id="([^"]+)"', html))
        # Prüfe alle fotos-* / btn-fotos-* / fq-* / tab-badge-fotos IDs, die per getElementById genutzt werden
        used_fotos_ids = set(re.findall(r"getElementById\('((?:fotos|btn-fotos|fq|tab-badge-fotos)[^']*)'\)", html))
        missing = used_fotos_ids - defined_ids
        self.assertEqual(missing, set(), f"Fehlende HTML-IDs: {missing}")


if __name__ == "__main__":
    unittest.main()
