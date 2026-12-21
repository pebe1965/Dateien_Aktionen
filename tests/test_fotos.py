import json
import os
import re
import tempfile
import sys
import time
from unittest.mock import patch
from types import SimpleNamespace
import threading
import unittest
import urllib.request
from pathlib import Path
from http.server import ThreadingHTTPServer

# Isolierter Datenordner vor dem Import von config/fotos/gui
_TMP_DIR = tempfile.TemporaryDirectory()
os.environ["DATEIEN_AKTIONEN_DATA_DIR"] = _TMP_DIR.name
os.environ["AI_PROVIDER"] = "offline"

_data = Path(_TMP_DIR.name)
(_data / ".env").touch()
(_data / "history").mkdir()
(_data / "history/autopilot_config.json").write_text(json.dumps({"watch_folders": [str(_data)]}))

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

    def test_medienart_und_album_kombinieren(self):
        html = (Path(config.BASE_DIR) / "templates/index.html").read_text(encoding="utf-8")
        for feld in ("fotos-typ", "fotos-album"):
            self.assertRegex(html, rf'<select id="{feld}"[^>]*onchange="fotosAbfragen\(1\)"')
        idx = _sample_index()
        idx["items"].append(dict(idx["items"][1], id="anderes-video", albums=["alb-2"]))
        fotos._speichere_index(idx)
        for typ, erwartet in (("videos", ["vid-1"]), ("fotos", ["img-1"])):
            with self.subTest(typ=typ):
                res = fotos.abfrage({"typ": typ, "album": "alb-1"})
                self.assertEqual(res["alle_ids"], erwartet)
                self.assertEqual([it["id"] for it in res["items"]], erwartet)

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
        self.assertEqual(html.count('id="fotos-export-ziel"'), 1)
        defined_ids = set(re.findall(r'id="([^"]+)"', html))
        # Prüfe alle fotos-* / btn-fotos-* / fq-* / tab-badge-fotos IDs, die per getElementById genutzt werden
        used_fotos_ids = set(re.findall(r"getElementById\('((?:fotos|btn-fotos|fq|tab-badge-fotos)[^']*)'\)", html))
        missing = used_fotos_ids - defined_ids
        self.assertEqual(missing, set(), f"Fehlende HTML-IDs: {missing}")


class TestFotoExport(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.ziel = self.root / "Testplatte"
        self.ziel.mkdir()
        (self.root / "history").mkdir()
        for patcher in (patch.object(config, "DATA_DIR", self.root),
                        patch.object(config, "HISTORY_DIR", self.root / "history"),
                        patch.object(fotos, "EXPORT_STATUS", {"laeuft": False, "gesamt": 0})):
            patcher.start()
            self.addCleanup(patcher.stop)
        fotos._speichere_index(_sample_index())
        self.inventory = {
            "img-1": {"complete": True, "video": False, "parts": [
                {"index": 0, "name": "Bild.DNG", "size": 4},
                {"index": 1, "name": "Bild.MOV", "size": 4}]},
            "vid-1": {"complete": True, "video": True, "parts": [
                {"index": 0, "name": "Video.MOV", "size": 4}]}}
        helper = self.root / "helper"
        helper.write_text(f"""#!{sys.executable}
import sys, json, time, pathlib
req = json.load(sys.stdin)
assert sys.argv[1] == "stream"
path = pathlib.Path(__file__).parent
name = req["part"]["name"]
with (path / "calls").open("a") as out:
    print(name, file=out)
if (path / "hang").exists():
    time.sleep(20)
if (path / name).exists():
    sys.exit("iCloud offline")
sys.stdout.buffer.write(b"jpeg" if req["jpeg"] else name[-4:].encode())
""")
        helper.chmod(0o700)
        for patcher in (patch.object(fotos, "_helfer_pfad", return_value=helper),
                        patch.object(fotos, "_run_helfer", side_effect=self.api)):
            patcher.start()
            self.addCleanup(patcher.stop)
        self.deleted = []

    def api(self, cmd, stdin_obj=None, **kw):
        if cmd == ["inventory"]:
            return {"ok": True, "items": self.inventory}
        self.assertEqual(cmd, ["delete"])
        if any(self.inventory[k] != v for k, v in stdin_obj["expected"].items()):
            return {"ok": False, "error": "Geändert"}
        self.deleted.extend(stdin_obj["ids"])
        return {"ok": True, "deleted": len(self.deleted)}

    def wait(self):
        deadline = time.monotonic() + 45
        while fotos.EXPORT_STATUS["laeuft"]:
            self.assertLess(time.monotonic(), deadline)
            time.sleep(.01)
        return fotos.export_status()

    def start(self, move=True, **kw):
        fotos.starte_export(["img-1", "vid-1"], str(self.ziel), struktur="flach", verschieben=move, **kw)
        return self.wait()

    def test_album_1018_medien(self):
        items = []
        self.inventory.clear()
        for i in range(1018):
            aid = str(i)
            name = f"IMG_{i}.MOV"
            items.append(dict(id=aid, filename=name, type="video"))
            self.inventory[aid] = dict(complete=True, video=True,
                                       parts=[dict(index=0, size=4, name=name)])
        fotos._speichere_index({"items": items})
        def stream(req, f):
            import hashlib
            f.write(b"test")
            return hashlib.sha256(b"test").hexdigest(), 4
        with patch.object(fotos, "_datenstrom", side_effect=stream):
            fotos.starte_export(list(self.inventory), str(self.ziel), struktur="flach", verschieben=True)
            st = self.wait()
        self.assertTrue(st["token"], st["fehler"])
        self.assertEqual(st["exportiert"], 1018)
        self.assertEqual(len(list(self.ziel.iterdir())), 1018)
        self.assertFalse(self.deleted)

    def test_no_overwrite_on_race(self):
        a = self.ziel / "neu"
        b = self.ziel / "vorhanden"
        a.write_bytes(b"neu")
        b.write_bytes(b"alt")
        with self.assertRaises(FileExistsError):
            fotos._veroeffentliche(a, b)
        self.assertEqual(b.read_bytes(), b"alt")

    def test_missing_drive_after_verification(self):
        st = self.start()
        self.ziel.rename(self.root / "entfernt")
        fotos.export_bestaetigen(st["token"], True)
        self.assertTrue(self.wait()["fehler"])
        self.assertFalse(self.deleted)

    def test_undo_only_unchanged_new_copies(self):
        from organizer import rollback_manifest
        (self.ziel / "Bild.DNG").write_bytes(b".DNG")
        self.start(False)
        (self.ziel / "Bild.MOV").write_bytes(b"edit")
        with patch("speicher.in_papierkorb") as trash:
            self.assertEqual(rollback_manifest(next(config.HISTORY_DIR.glob("manifest*"))), 1)
            trash.assert_called_once_with(self.ziel / "Video.MOV")

    def test_unsupported_rename_and_tampered_job(self):
        import errno
        with patch.object(fotos.ctypes, "CDLL") as lib, patch.object(fotos.ctypes, "get_errno", return_value=errno.ENOTSUP):
            lib.return_value.renamex_np.return_value = -1
            st = self.start()
        self.assertTrue(st["token"], st)
        self.assertEqual((self.ziel / "Bild.DNG").read_bytes(), b".DNG")
        with fotos._export_datei().open("a") as f:
            f.write(" ")
        with self.assertRaises(fotos.FotosFehler):
            fotos.export_bestaetigen(st["token"], True)
        self.assertFalse(self.deleted)

    def test_move_confirmation(self):
        st = self.start()
        self.assertFalse(st["fehler"], st)
        self.assertEqual(st["exportiert"], 3)
        self.assertEqual(st["bytes"], 12)
        self.assertEqual((self.ziel / "Bild.DNG").read_bytes(), b".DNG")
        self.assertEqual((self.ziel / "Bild.MOV").read_bytes(), b".MOV")
        self.assertTrue(st["token"])
        for token, ok in [(st["token"], False), ("falsch", True), ("", True)]:
            with self.assertRaises(fotos.FotosFehler):
                fotos.export_bestaetigen(token, ok)
        self.assertEqual(self.deleted, [])
        fotos.export_bestaetigen(st["token"], True)
        self.assertTrue(self.wait()["geloescht"])
        self.assertEqual(self.deleted, ["img-1", "vid-1"])
        with self.assertRaises(fotos.FotosFehler):
            fotos.export_bestaetigen(st["token"], True)
        from organizer import rollback_manifest
        with self.assertRaises(ValueError):
            rollback_manifest(next(config.HISTORY_DIR.glob("manifest*")))

    def test_tamper_after_confirmation_prompt(self):
        st = self.start()
        (self.ziel / "Bild.MOV").write_bytes(b"fake")
        fotos.export_bestaetigen(st["token"], True)
        self.assertTrue(self.wait()["fehler"])
        self.assertFalse(self.deleted)

    def test_changed_source(self):
        st = self.start()
        self.inventory["vid-1"]["modified"] = 1
        fotos.export_bestaetigen(st["token"], True)
        self.assertTrue(self.wait()["fehler"])
        self.assertFalse(self.deleted)

    def test_resume_only_missing_part(self):
        fail = self.root / "Bild.MOV"
        fail.touch()
        st = self.start()
        self.assertTrue(st["fortsetzen"])
        self.assertFalse(st["token"])
        self.assertIn("iCloud offline", str(st["letzte_fehler"]))
        self.assertFalse((self.ziel / "Bild.MOV").exists())
        fail.unlink()
        fotos.EXPORT_STATUS.update(gesamt=0)
        self.assertTrue(fotos.export_status()["fortsetzen"])
        fotos.export_fortsetzen()
        st = self.wait()
        self.assertTrue(st["token"], st)
        self.assertEqual(st["uebersprungen"], 2)
        self.assertEqual((self.root / "calls").read_text().splitlines(),
                         ["Bild.DNG", "Bild.MOV", "Video.MOV", "Bild.MOV"])
        self.assertFalse(self.deleted)

    def test_collision_and_reuse(self):
        (self.ziel / "Bild.DNG").write_bytes(b"old!")
        (self.ziel / "Bild.MOV").write_bytes(b".MOV")
        st = self.start(False)
        self.assertFalse(st["token"])
        self.assertEqual(st["uebersprungen"], 1)
        self.assertEqual((self.ziel / "Bild.DNG").read_bytes(), b"old!")
        self.assertEqual((self.ziel / "Bild_1.DNG").read_bytes(), b".DNG")
        self.assertEqual(self.start(False, ueberspringen=False)["exportiert"], 3)
        self.assertTrue((self.ziel / "Bild_2.DNG").exists())

    def test_jpeg_and_missing_live(self):
        with self.assertRaises(fotos.FotosFehler):
            self.start(format_typ="jpeg")
        self.assertEqual(self.start(False, format_typ="jpeg")["exportiert"], 2)
        self.inventory["img-1"]["complete"] = False
        self.assertFalse(self.start()["token"])

    def test_space_permission_and_short_read(self):
        with patch.object(fotos.shutil, "disk_usage", return_value=SimpleNamespace(free=2)):
            self.assertIn("Platz", self.start()["fehler"])
        with patch.object(fotos, "_run_helfer", return_value={"ok": False, "error": "Keine Berechtigung"}):
            self.assertIn("Berechtigung", self.start()["fehler"])
        self.assertFalse(list(self.ziel.iterdir()))
        self.inventory["img-1"]["parts"][0]["size"] = 9
        self.assertFalse(self.start()["token"])
        self.assertFalse((self.ziel / "Bild.DNG").exists())

    def test_cancel_and_stall(self):
        (self.root / "hang").touch()
        fotos.starte_export(["img-1"], str(self.ziel), struktur="flach", verschieben=True)
        for _ in range(100):
            if (self.root / "calls").exists():
                break
            time.sleep(.01)
        fotos.abbrechen_export()
        self.assertFalse(self.wait()["token"])
        self.assertFalse(list(self.ziel.iterdir()))
        fotos.EXPORT_STATUS["abbrechen"] = False
        with tempfile.TemporaryFile() as f, self.assertRaisesRegex(fotos.FotosFehler, "Keine Daten"):
            fotos._datenstrom({"part": {"name": "test"}}, f, timeout=.1)


if __name__ == "__main__":
    unittest.main()
