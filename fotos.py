"""
Apple Fotos-Mediathek (iCloud-Fotos) für Dateien_Aktionen.
Nutzt den nativen PhotoKit- & CoreLocation-Helfer (bin/fotos_helfer),
um Fotos/Videos nach Zeit, Ort, Typ, Album und Größe zu filtern,
Alben anzulegen, sicher zu löschen („Zuletzt gelöscht“) und strukturiert
auf externe Laufwerke oder Ordner zu kopieren.
"""

import ctypes
import errno
import hashlib
import secrets
import select
import tempfile
import json
import math
import os
import re
import shutil
import subprocess
import threading
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import config

_LOCK = threading.RLock()
_INDEX_CACHE: Optional[Dict[str, Any]] = None
_INDEX_MTIME: float = 0.0
_GEO_THREAD_RUNNING = False

SCAN_STATUS: Dict[str, Any] = {
    "laeuft": False,
    "phase": "",
    "anzahl": 0,
    "fehler": "",
    "fertig_am": "",
}

EXPORT_STATUS: Dict[str, Any] = {
    "laeuft": False,
    "fertig": False,
    "abbrechen": False,
    "erledigt": 0,
    "gesamt": 0,
    "exportiert": 0,
    "uebersprungen": 0,
    "fehler_anzahl": 0,
    "aktuell": "",
    "ziel": "",
    "fehler": "",
    "letzte_fehler": [],
}

DUPLIKAT_STATUS: Dict[str, Any] = {
    "laeuft": False,
    "fertig": False,
    "abbrechen": False,
    "modus": "exakt",
    "phase": "",
    "erledigt": 0,
    "gesamt": 0,
    "gruppen_anzahl": 0,
    "duplikate_anzahl": 0,
    "einsparung_bytes": 0,
    "fehler": "",
    "gruppen": [],
}


class FotosFehler(Exception):
    """Verständliche Fehlermeldung für die Oberfläche."""


def _fotos_dir() -> Path:
    d = Path(config.DATA_DIR) / "fotos"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _index_pfad() -> Path:
    return _fotos_dir() / "index.json"


def _thumbs_dir() -> Path:
    d = _fotos_dir() / "thumbs"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _orte_cache_pfad() -> Path:
    return _fotos_dir() / "orte_cache.json"


def _hashes_cache_pfad() -> Path:
    return _fotos_dir() / "hashes.json"


def _helfer_pfad() -> Path:
    return Path(config.BASE_DIR) / "bin" / "fotos_helfer"


def _run_helfer(args: List[str], stdin_obj: Optional[dict] = None, timeout: int = 120) -> dict:
    helfer = _helfer_pfad()
    if not helfer.is_file():
        raise FotosFehler("Das Hilfsprogramm für Apple Fotos (bin/fotos_helfer) fehlt.")
    cmd = [str(helfer)] + list(args)
    stdin_bytes = json.dumps(stdin_obj).encode("utf-8") if stdin_obj is not None else None
    try:
        proc = subprocess.run(
            cmd,
            input=stdin_bytes,
            capture_output=True,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired:
        raise FotosFehler("Zeitüberschreitung beim Zugriff auf die Apple Fotos-Mediathek.")
    except OSError as exc:
        raise FotosFehler(f"Fotos-Helfer konnte nicht gestartet werden: {exc}")

    stdout = (proc.stdout or b"").decode("utf-8", errors="replace").strip()
    if not stdout:
        stderr = (proc.stderr or b"").decode("utf-8", errors="replace").strip()
        raise FotosFehler(stderr or "Keine Antwort vom Fotos-Helfer.")

    # Letzte gültige JSON-Zeile nehmen
    for zeile in reversed(stdout.splitlines()):
        zeile = zeile.strip()
        if zeile.startswith("{"):
            try:
                return json.loads(zeile)
            except json.JSONDecodeError:
                continue
    raise FotosFehler(f"Unerwartete Antwort vom Fotos-Helfer: {stdout[:200]}")


def berechtigung_pruefen(anfragen: bool = False) -> dict:
    cmd = "request" if anfragen else "status"
    try:
        res = _run_helfer([cmd], timeout=60 if anfragen else 15)
        return {
            "ok": bool(res.get("ok")),
            "status": res.get("status", "unknown"),
            "helfer_vorhanden": True,
        }
    except FotosFehler as exc:
        return {
            "ok": False,
            "status": "error",
            "fehler": str(exc),
            "helfer_vorhanden": _helfer_pfad().is_file(),
        }


def externe_laufwerke() -> List[Dict[str, Any]]:
    """Listet angeschlossene externe Laufwerke unter /Volumes sowie 01 Eingang (falls aktiv)."""
    ergebnis: List[Dict[str, Any]] = []
    volumes = Path("/Volumes")
    if volumes.is_dir():
        try:
            for eintrag in sorted(volumes.iterdir(), key=lambda p: p.name.lower()):
                if eintrag.name.startswith("."):
                    continue
                if eintrag.is_symlink():
                    # Root-Symlink ("Macintosh HD") auslassen
                    try:
                        if eintrag.resolve() == Path("/"):
                            continue
                    except OSError:
                        continue
                if not eintrag.is_dir() or not os.path.ismount(str(eintrag)):
                    continue
                if eintrag.name in {"Recovery", "Preboot", "VM", "Update", "Macintosh HD"}:
                    continue
                try:
                    usage = shutil.disk_usage(eintrag)
                    frei_gb = round(usage.free / (1024 ** 3), 1)
                    gesamt_gb = round(usage.total / (1024 ** 3), 1)
                except OSError:
                    frei_gb = 0.0
                    gesamt_gb = 0.0
                ergebnis.append({
                    "name": eintrag.name,
                    "pfad": str(eintrag),
                    "typ": "extern",
                    "frei_gb": frei_gb,
                    "gesamt_gb": gesamt_gb,
                })
        except OSError:
            pass

    eingang = config.ordnung_pfad("eingang")
    if eingang and eingang.is_dir():
        ergebnis.append({
            "name": "01 Eingang (Ordnungssystem)",
            "pfad": str(eingang),
            "typ": "eingang",
            "frei_gb": None,
            "gesamt_gb": None,
        })
    return ergebnis


def status() -> dict:
    perm = berechtigung_pruefen(anfragen=False)
    idx = lade_index()
    return {
        "berechtigung": perm.get("status", "unknown"),
        "helfer_vorhanden": perm.get("helfer_vorhanden", False),
        "hat_index": idx is not None,
        "anzahl": len(idx.get("items", [])) if idx else 0,
        "alben_anzahl": len(idx.get("albums", [])) if idx else 0,
        "gescannt_am": idx.get("scanned_at", "") if idx else "",
        "scan": dict(SCAN_STATUS),
        "export": export_status(),
        "laufwerke": externe_laufwerke(),
    }


def lade_index() -> Optional[Dict[str, Any]]:
    global _INDEX_CACHE, _INDEX_MTIME
    pfad = _index_pfad()
    if not pfad.is_file():
        return None
    with _LOCK:
        try:
            mtime = pfad.stat().st_mtime
            if _INDEX_CACHE is not None and mtime == _INDEX_MTIME:
                return _INDEX_CACHE
            daten = json.loads(pfad.read_text(encoding="utf-8"))
            _INDEX_CACHE = daten
            _INDEX_MTIME = mtime
            return daten
        except Exception:
            return None


def _speichere_index(daten: Dict[str, Any]) -> None:
    global _INDEX_CACHE, _INDEX_MTIME
    pfad = _index_pfad()
    tmp = pfad.with_suffix(".tmp")
    with _LOCK:
        tmp.write_text(json.dumps(daten, ensure_ascii=False), encoding="utf-8")
        tmp.replace(pfad)
        _INDEX_CACHE = daten
        _INDEX_MTIME = pfad.stat().st_mtime


def starte_scan() -> dict:
    with _LOCK:
        if SCAN_STATUS["laeuft"]:
            return {"ok": True, "laeuft": True, "hinweis": "Scan läuft bereits."}
        SCAN_STATUS.update({
            "laeuft": True,
            "phase": "Lese Apple Fotos-Mediathek…",
            "anzahl": 0,
            "fehler": "",
        })

    def _worker():
        tmp_out = _fotos_dir() / "index_scan.tmp.json"
        try:
            res = _run_helfer(["scan", "--out", str(tmp_out)], timeout=300)
            if not res.get("ok"):
                raise FotosFehler(res.get("error") or "Scan fehlgeschlagen.")
            roh = json.loads(tmp_out.read_text(encoding="utf-8"))
            roh["scanned_at"] = datetime.now().isoformat(timespec="seconds")
            _speichere_index(roh)
            try:
                tmp_out.unlink(missing_ok=True)
            except OSError:
                pass
            with _LOCK:
                SCAN_STATUS.update({
                    "laeuft": False,
                    "phase": "Fertig",
                    "anzahl": len(roh.get("items", [])),
                    "fehler": "",
                    "fertig_am": roh["scanned_at"],
                })
            # Ortsnamen für häufigste Cluster im Hintergrund auflösen
            _starte_orte_aufloesung_async()
        except Exception as exc:
            try:
                tmp_out.unlink(missing_ok=True)
            except OSError:
                pass
            with _LOCK:
                SCAN_STATUS.update({
                    "laeuft": False,
                    "phase": "Fehler",
                    "fehler": str(exc),
                })

    threading.Thread(target=_worker, daemon=True).start()
    return {"ok": True, "laeuft": True}


# --- ORTE & GEO-FILTER ---

def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1 = math.radians(lat1)
    p2 = math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2.0) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2.0) ** 2
    return 2.0 * r * math.atan2(math.sqrt(a), math.sqrt(max(0.0, 1.0 - a)))


def _lade_orte_cache() -> Dict[str, Any]:
    pfad = _orte_cache_pfad()
    if pfad.is_file():
        try:
            return json.loads(pfad.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"rev": {}, "fwd": {}}


def _speichere_orte_cache(cache: Dict[str, Any]) -> None:
    pfad = _orte_cache_pfad()
    tmp = pfad.with_suffix(".tmp")
    with _LOCK:
        tmp.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(pfad)


def _cluster_key(lat: float, lon: float) -> str:
    # ~5 km Raster (0.05 Grad)
    return f"{round(lat / 0.05) * 0.05:.2f},{round(lon / 0.05) * 0.05:.2f}"


def berechne_ort_cluster(items: List[dict], limit: int = 18) -> List[dict]:
    gruppen: Dict[str, Dict[str, Any]] = {}
    for it in items:
        lat = it.get("lat")
        lon = it.get("lon")
        if lat is None or lon is None:
            continue
        key = _cluster_key(lat, lon)
        g = gruppen.get(key)
        if not g:
            gruppen[key] = {"key": key, "lat_sum": lat, "lon_sum": lon, "count": 1}
        else:
            g["lat_sum"] += lat
            g["lon_sum"] += lon
            g["count"] += 1

    sortiert = sorted(gruppen.values(), key=lambda x: x["count"], reverse=True)[:limit]
    cache = _lade_orte_cache().get("rev", {})
    ausgabe = []
    for g in sortiert:
        lat = round(g["lat_sum"] / g["count"], 4)
        lon = round(g["lon_sum"] / g["count"], 4)
        cached = cache.get(g["key"])
        ausgabe.append({
            "key": g["key"],
            "lat": lat,
            "lon": lon,
            "count": g["count"],
            "label": (cached.get("label") if isinstance(cached, dict) else "") or f"{lat:.2f}, {lon:.2f}",
            "aufgeloest": bool(cached and isinstance(cached, dict) and cached.get("label")),
        })
    return ausgabe


def _starte_orte_aufloesung_async() -> None:
    global _GEO_THREAD_RUNNING
    with _LOCK:
        if _GEO_THREAD_RUNNING:
            return
        _GEO_THREAD_RUNNING = True

    def _worker():
        global _GEO_THREAD_RUNNING
        try:
            idx = lade_index()
            if not idx:
                return
            cluster = berechne_ort_cluster(idx.get("items", []), limit=16)
            cache = _lade_orte_cache()
            rev = cache.setdefault("rev", {})
            geandert = False
            for c in cluster:
                if c["key"] in rev and rev[c["key"]].get("label"):
                    continue
                try:
                    res = _run_helfer(["revgeocode", str(c["lat"]), str(c["lon"])], timeout=15)
                    if res.get("ok") and res.get("label"):
                        rev[c["key"]] = {
                            "label": res["label"],
                            "city": res.get("city", ""),
                            "country": res.get("country", ""),
                        }
                        geandert = True
                except Exception:
                    pass
                time.sleep(0.35)  # Apple Geocoder schonen
            if geandert:
                _speichere_orte_cache(cache)
        finally:
            with _LOCK:
                _GEO_THREAD_RUNNING = False

    threading.Thread(target=_worker, daemon=True).start()


def suche_ort(anfrage: str) -> List[dict]:
    q = (anfrage or "").strip()
    if len(q) < 2:
        raise FotosFehler("Bitte mindestens 2 Zeichen für den Ort eingeben.")
    key = q.lower()
    cache = _lade_orte_cache()
    fwd = cache.setdefault("fwd", {})
    if key in fwd:
        return fwd[key]

    res = _run_helfer(["geocode", q], timeout=20)
    if not res.get("ok"):
        raise FotosFehler(res.get("error") or f"Ort „{q}“ wurde nicht gefunden.")
    treffer = res.get("results") or []
    if treffer:
        fwd[key] = treffer
        _speichere_orte_cache(cache)
    return treffer


# --- FILTERUNG & ABFRAGE ---

def abfrage(params: Dict[str, Any]) -> dict:
    idx = lade_index()
    if not idx:
        return {
            "hat_index": False,
            "gesamt": 0,
            "gesamt_bytes": 0,
            "alle_ids": [],
            "items": [],
            "albums": [],
            "orte": [],
            "statistik": {},
        }

    alle = idx.get("items", [])
    albums = idx.get("albums", [])
    album_namen = {a["id"]: a["title"] for a in albums}

    # Gesamtstatistik über die ganze Mediathek
    stat_screenshots = 0
    stat_videos = 0
    stat_ohne_album = 0
    stat_favoriten = 0
    stat_mit_ort = 0
    stat_bytes = 0
    for it in alle:
        stat_bytes += int(it.get("size") or 0)
        subs = it.get("subtypes") or []
        if "screenshot" in subs:
            stat_screenshots += 1
        if it.get("type") == "video":
            stat_videos += 1
        if not it.get("albums"):
            stat_ohne_album += 1
        if it.get("fav"):
            stat_favoriten += 1
        if it.get("lat") is not None and it.get("lon") is not None:
            stat_mit_ort += 1

    # Filterparameter
    typ = (params.get("typ") or "alle").strip().lower()
    album = (params.get("album") or "").strip()
    von = (params.get("von") or "").strip()
    bis = (params.get("bis") or "").strip()
    aelter_tage = int(params.get("aelter_tage") or 0)
    ohne_datum = bool(params.get("ohne_datum"))
    ort_filter = (params.get("ort_filter") or "").strip().lower()
    lat_q = params.get("lat")
    lon_q = params.get("lon")
    radius_km = float(params.get("radius_km") or 25.0)
    min_mb = float(params.get("min_mb") or 0.0)
    max_mb = float(params.get("max_mb") or 0.0)
    max_mp = float(params.get("max_mp") or 0.0)
    suche = (params.get("suche") or "").strip().lower()
    sortierung = (params.get("sort") or "datum_desc").strip().lower()
    seite = max(1, int(params.get("seite") or 1))
    pro_seite = min(300, max(20, int(params.get("pro_seite") or 120)))

    grenze_ts = None
    if aelter_tage > 0:
        grenze_ts = (datetime.now() - timedelta(days=aelter_tage)).timestamp()

    min_bytes = int(min_mb * 1024 * 1024) if min_mb > 0 else 0
    max_bytes = int(max_mb * 1024 * 1024) if max_mb > 0 else 0
    umkreis_aktiv = (
        ort_filter == "umkreis"
        and lat_q is not None
        and lon_q is not None
    )
    if umkreis_aktiv:
        lat_q = float(lat_q)
        lon_q = float(lon_q)

    gefiltert = []
    for it in alle:
        subs = it.get("subtypes") or []
        ityp = it.get("type", "image")

        # 1. Typ / Kategorie
        if typ == "fotos" and ityp != "image":
            continue
        elif typ == "videos" and ityp != "video":
            continue
        elif typ == "screenshots" and "screenshot" not in subs:
            continue
        elif typ == "live" and "live" not in subs:
            continue
        elif typ == "panorama" and "panorama" not in subs:
            continue
        elif typ == "burst" and "burst" not in subs:
            continue
        elif typ == "portrait" and "portrait" not in subs:
            continue
        elif typ == "favoriten" and not it.get("fav"):
            continue

        # 2. Album
        it_albums = it.get("albums") or []
        if album == "__ohne__":
            if it_albums:
                continue
        elif album:
            if album not in it_albums:
                continue

        # 3. Datum / Zeitraum
        datum_str = (it.get("date") or "")[:10]
        ts = float(it.get("ts") or 0)
        if ohne_datum:
            if datum_str:
                continue
        else:
            if von and (not datum_str or datum_str < von):
                continue
            if bis and (not datum_str or datum_str > bis):
                continue
            if grenze_ts is not None and (ts <= 0 or ts > grenze_ts):
                continue

        # 4. Ort
        ilat = it.get("lat")
        ilon = it.get("lon")
        hat_ort = ilat is not None and ilon is not None
        if ort_filter == "mit" and not hat_ort:
            continue
        elif ort_filter == "ohne" and hat_ort:
            continue
        elif umkreis_aktiv:
            if not hat_ort:
                continue
            # Schneller Bounding-Box-Vorfilter
            deg_lat = radius_km / 110.5
            if abs(ilat - lat_q) > deg_lat:
                continue
            if haversine_km(lat_q, lon_q, ilat, ilon) > radius_km:
                continue

        # 5. Dateigröße (Min / Max) & Auflösung (Max Megapixel)
        sz = int(it.get("size") or 0)
        if min_bytes > 0 and sz < min_bytes:
            continue
        if max_bytes > 0 and sz > max_bytes:
            continue
        if max_mp > 0:
            pw = int(it.get("w") or 0)
            ph = int(it.get("h") or 0)
            if pw <= 0 or ph <= 0 or (pw * ph) / 1_000_000.0 > max_mp:
                continue

        # 6. Dateiname / Albumname-Suche
        if suche:
            fname = (it.get("filename") or "").lower()
            anames = " ".join(album_namen.get(aid, "").lower() for aid in it_albums)
            if suche not in fname and suche not in anames and suche not in datum_str:
                continue

        gefiltert.append(it)

    # Sortierung
    if sortierung == "datum_asc":
        gefiltert.sort(key=lambda x: float(x.get("ts") or 0))
    elif sortierung == "groesse_desc":
        gefiltert.sort(key=lambda x: int(x.get("size") or 0), reverse=True)
    elif sortierung == "groesse_asc":
        gefiltert.sort(key=lambda x: int(x.get("size") or 0))
    else:
        gefiltert.sort(key=lambda x: float(x.get("ts") or 0), reverse=True)

    gesamt = len(gefiltert)
    gesamt_bytes = sum(int(x.get("size") or 0) for x in gefiltert)
    alle_ids = [x["id"] for x in gefiltert]

    start = (seite - 1) * pro_seite
    slice_items = []
    for it in gefiltert[start : start + pro_seite]:
        kopie = dict(it)
        kopie["album_namen"] = [album_namen.get(aid, "") for aid in (it.get("albums") or []) if aid in album_namen]
        slice_items.append(kopie)

    orte = berechne_ort_cluster(alle, limit=16)
    if any(not o["aufgeloest"] for o in orte):
        _starte_orte_aufloesung_async()

    return {
        "hat_index": True,
        "gescannt_am": idx.get("scanned_at", ""),
        "gesamt": gesamt,
        "gesamt_bytes": gesamt_bytes,
        "seite": seite,
        "pro_seite": pro_seite,
        "seiten_gesamt": max(1, math.ceil(gesamt / pro_seite)),
        "alle_ids": alle_ids,
        "items": slice_items,
        "albums": sorted(albums, key=lambda a: (a.get("title") or "").lower()),
        "orte": orte,
        "statistik": {
            "gesamt": len(alle),
            "screenshots": stat_screenshots,
            "videos": stat_videos,
            "ohne_album": stat_ohne_album,
            "favoriten": stat_favoriten,
            "mit_ort": stat_mit_ort,
            "gesamt_bytes": stat_bytes,
        },
    }


def hole_thumbnail(asset_id: str, max_px: int = 360) -> Path:
    if not asset_id:
        raise FotosFehler("Foto-ID fehlt.")
    h = hashlib.sha1(f"{asset_id}:{max_px}".encode("utf-8")).hexdigest()
    ziel = _thumbs_dir() / f"{h}.jpg"
    if ziel.is_file() and ziel.stat().st_size > 0:
        return ziel
    res = _run_helfer(["thumb", asset_id, str(ziel), str(max_px)], timeout=45)
    if not res.get("ok") or not ziel.is_file():
        raise FotosFehler(res.get("error") or "Vorschaubild nicht verfügbar.")
    return ziel


# --- AKTIONEN: LÖSCHEN, ALBEN, FAVORITEN, IN FOTOS ÖFFNEN ---

def loesche_fotos(ids: List[str], expected=None) -> dict:
    sauber = [str(i) for i in (ids or []) if i]
    if not sauber:
        raise FotosFehler("Keine Fotos zum Löschen ausgewählt.")
    payload = {"ids": sauber}
    if expected is not None:
        payload["expected"] = expected
    res = _run_helfer(["delete"], stdin_obj=payload, timeout=120)
    if not res.get("ok"):
        raise FotosFehler(res.get("error") or "Löschen wurde abgebrochen oder ist fehlgeschlagen.")
    if expected is not None and res.get("deleted") != len(sauber):
        raise FotosFehler("Apple Fotos hat die Anzahl der Löschungen nicht bestätigt. Bitte Mediathek neu einlesen.")

    # Lokalen Index direkt aktualisieren
    geloescht_set = set(sauber)
    idx = lade_index()
    if idx:
        idx["items"] = [it for it in idx.get("items", []) if it.get("id") not in geloescht_set]
        _speichere_index(idx)
    # Auch aus aktuellem Duplikat-Ergebnis entfernen
    with _LOCK:
        if DUPLIKAT_STATUS["gruppen"]:
            neue_gruppen = []
            dups_sum = 0
            einsparung = 0
            for grp in DUPLIKAT_STATUS["gruppen"]:
                rest = [m for m in grp["items"] if m["id"] not in geloescht_set]
                if len(rest) >= 2:
                    rest[0]["behalten"] = True
                    for m in rest[1:]:
                        m["behalten"] = False
                    spar = sum(int(m.get("size") or 0) for m in rest[1:])
                    neue_gruppen.append({
                        "gruppe_id": grp["gruppe_id"],
                        "einsparung_bytes": spar,
                        "items": rest,
                    })
                    dups_sum += len(rest) - 1
                    einsparung += spar
            DUPLIKAT_STATUS["gruppen"] = neue_gruppen
            DUPLIKAT_STATUS["gruppen_anzahl"] = len(neue_gruppen)
            DUPLIKAT_STATUS["duplikate_anzahl"] = dups_sum
            DUPLIKAT_STATUS["einsparung_bytes"] = einsparung
    return {
        "ok": True,
        "geloescht": int(res.get("deleted") or len(sauber)),
        "hinweis": "Die Fotos wurden in „Zuletzt gelöscht“ verschoben (30 Tage wiederherstellbar) und werden über iCloud abgeglichen.",
    }


def pruefe_album_mitgliedschaft(ids: List[str], album_id: str) -> dict:
    """Prüft im lokalen Index, wie viele der ausgewählten Fotos bereits im gewählten Album liegen."""
    sauber = [str(i) for i in (ids or []) if i]
    album_id = (album_id or "").strip()
    if not sauber or not album_id:
        return {"ok": True, "gesamt": len(sauber), "bereits_vorhanden": 0, "neu": len(sauber), "album_titel": ""}

    idx = lade_index()
    if not idx:
        return {"ok": True, "gesamt": len(sauber), "bereits_vorhanden": 0, "neu": len(sauber), "album_titel": ""}

    album_titel = next((a.get("title", "") for a in idx.get("albums", []) if a.get("id") == album_id), "")
    by_id = {it.get("id"): it for it in idx.get("items", [])}
    bereits = 0
    for aid in sauber:
        it = by_id.get(aid)
        if it and album_id in (it.get("albums") or []):
            bereits += 1
    return {
        "ok": True,
        "gesamt": len(sauber),
        "bereits_vorhanden": bereits,
        "neu": max(0, len(sauber) - bereits),
        "album_titel": album_titel,
    }


def zu_album_hinzufuegen(ids: List[str], album_id: str = "", neuer_name: str = "") -> dict:
    sauber = [str(i) for i in (ids or []) if i]
    if not sauber:
        raise FotosFehler("Keine Fotos ausgewählt.")
    neuer_name = (neuer_name or "").strip()
    album_id = (album_id or "").strip()
    if not neuer_name and not album_id:
        raise FotosFehler("Bitte ein bestehendes Album wählen oder einen neuen Albumnamen eingeben.")

    bereits_vorhanden = 0
    zu_senden = list(sauber)
    idx = lade_index()
    if not neuer_name and album_id and idx:
        by_id = {it.get("id"): it for it in idx.get("items", [])}
        neu_liste = []
        for aid in sauber:
            it = by_id.get(aid)
            if it and album_id in (it.get("albums") or []):
                bereits_vorhanden += 1
            else:
                neu_liste.append(aid)
        zu_senden = neu_liste
        if not zu_senden:
            album_titel = next((a.get("title", "") for a in idx.get("albums", []) if a.get("id") == album_id), "")
            return {
                "ok": True,
                "album_id": album_id,
                "album_titel": album_titel,
                "hinzugefuegt": 0,
                "bereits_vorhanden": bereits_vorhanden,
            }

    payload = {"ids": zu_senden}
    if neuer_name:
        payload["new_album_title"] = neuer_name
    else:
        payload["album_id"] = album_id

    res = _run_helfer(["album_add"], stdin_obj=payload, timeout=120)
    if not res.get("ok"):
        raise FotosFehler(res.get("error") or "Fotos konnten dem Album nicht hinzugefügt werden.")

    ziel_id = res.get("album_id") or album_id
    ziel_titel = res.get("album_title") or neuer_name

    # Lokalen Index aktualisieren
    id_set = set(zu_senden)
    idx = lade_index()
    if idx and ziel_id:
        albums = idx.setdefault("albums", [])
        gefunden = next((a for a in albums if a.get("id") == ziel_id), None)
        if not gefunden:
            albums.append({"id": ziel_id, "title": ziel_titel, "count": len(zu_senden)})
        for it in idx.get("items", []):
            if it.get("id") in id_set:
                albs = it.setdefault("albums", [])
                if ziel_id not in albs:
                    albs.append(ziel_id)
        # Zähler exakt neu berechnen
        counts: Dict[str, int] = {}
        for it in idx.get("items", []):
            for aid in it.get("albums") or []:
                counts[aid] = counts.get(aid, 0) + 1
        for a in albums:
            a["count"] = counts.get(a["id"], a.get("count", 0))
        _speichere_index(idx)

    return {
        "ok": True,
        "album_id": ziel_id,
        "album_titel": ziel_titel,
        "hinzugefuegt": int(res.get("added") or len(zu_senden)),
        "bereits_vorhanden": bereits_vorhanden,
    }


def setze_favorit(ids: List[str], wert: bool = True) -> dict:
    sauber = [str(i) for i in (ids or []) if i]
    if not sauber:
        raise FotosFehler("Keine Fotos ausgewählt.")
    res = _run_helfer(["favorite"], stdin_obj={"ids": sauber, "value": bool(wert)}, timeout=90)
    if not res.get("ok"):
        raise FotosFehler(res.get("error") or "Favorit konnte nicht geändert werden.")

    id_set = set(sauber)
    idx = lade_index()
    if idx:
        for it in idx.get("items", []):
            if it.get("id") in id_set:
                it["fav"] = bool(wert)
        _speichere_index(idx)
    return {"ok": True, "aktualisiert": int(res.get("updated") or len(sauber)), "wert": bool(wert)}


def setze_ort(
    ids: List[str],
    ort_name: str = "",
    lat: Optional[float] = None,
    lon: Optional[float] = None,
    entfernen: bool = False,
) -> dict:
    sauber = [str(i) for i in (ids or []) if i]
    if not sauber:
        raise FotosFehler("Keine Fotos ausgewählt.")

    aufgeloest_name = (ort_name or "").strip()
    if entfernen:
        payload: Dict[str, Any] = {"ids": sauber, "clear": True}
    else:
        if lat is None or lon is None:
            if not aufgeloest_name:
                raise FotosFehler("Bitte einen Ortsnamen eingeben.")
            treffer = suche_ort(aufgeloest_name)
            if not treffer:
                raise FotosFehler(f"Ort „{aufgeloest_name}“ wurde nicht gefunden.")
            lat = float(treffer[0]["lat"])
            lon = float(treffer[0]["lon"])
            aufgeloest_name = treffer[0].get("name") or aufgeloest_name
        else:
            lat = float(lat)
            lon = float(lon)
        payload = {"ids": sauber, "lat": lat, "lon": lon, "clear": False}

    res = _run_helfer(["set_location"], stdin_obj=payload, timeout=120)
    if not res.get("ok"):
        raise FotosFehler(res.get("error") or "Ort konnte nicht geändert werden.")

    # Lokalen Index direkt aktualisieren
    id_set = set(sauber)
    idx = lade_index()
    if idx:
        for it in idx.get("items", []):
            if it.get("id") in id_set:
                if entfernen:
                    it.pop("lat", None)
                    it.pop("lon", None)
                else:
                    it["lat"] = round(float(lat), 5)
                    it["lon"] = round(float(lon), 5)
        _speichere_index(idx)

    return {
        "ok": True,
        "aktualisiert": int(res.get("updated") or len(sauber)),
        "entfernt": bool(entfernen),
        "ort_name": aufgeloest_name,
        "lat": None if entfernen else round(float(lat), 5),
        "lon": None if entfernen else round(float(lon), 5),
    }


def oeffne_fotos_app() -> dict:
    subprocess.run(["open", "-a", "Photos"], check=False)
    return {"ok": True}


# --- SMART-EXPORT AUF EXTERNE LAUFWERKE / ORDNER ---

def _sicherer_name(name: str, ersatz: str = "Unbenannt") -> str:
    clean = re.sub(r'[/:\\<>|"?*\x00-\x1f]+', "_", (name or "").strip())
    clean = clean.strip(". ")
    return clean or ersatz


def _pruefe_zielpfad(ziel_str: str) -> Path:
    raw = (ziel_str or "").strip()
    if not raw:
        raise FotosFehler("Bitte einen Zielordner oder ein externes Laufwerk wählen.")
    pfad = Path(os.path.expanduser(raw))
    if not pfad.is_absolute() or ".." in pfad.parts:
        raise FotosFehler("Bitte einen absoluten Zielpfad ohne .. wählen.")
    ziel = pfad.resolve()
    if ziel == Path("/Volumes") or ziel.is_relative_to(Path(config.BASE_DIR).resolve()) or any(
            t.lower().endswith((".photoslibrary", ".app")) for t in ziel.parts):
        raise FotosFehler("Bitte einen Ordner außerhalb von Programmen und Mediatheken wählen.")
    # Wenn Ziel unter /Volumes/<Name> liegt, muss das Laufwerk eingebunden sein!
    teile = ziel.parts
    if len(teile) >= 3 and teile[1] == "Volumes":
        mount_punkt = Path("/Volumes") / teile[2]
        if not os.path.ismount(str(mount_punkt)):
            raise FotosFehler(f"Das externe Laufwerk „{teile[2]}“ ist nicht angeschlossen.")
    try:
        ziel.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise FotosFehler(f"Zielordner konnte nicht angelegt werden: {exc}")
    return ziel


def baue_export_plan(
    ids: List[str],
    ziel_ordner: Path,
    struktur: str = "jahr_monat",
    format_typ: str = "original",
    datum_im_namen: bool = False,
) -> List[Dict[str, str]]:
    idx = lade_index()
    if not idx:
        raise FotosFehler("Bitte zuerst die Fotos-Mediathek einlesen.")
    by_id = {it["id"]: it for it in idx.get("items", [])}
    album_namen = {a["id"]: a["title"] for a in idx.get("albums", [])}

    plan: List[Dict[str, str]] = []
    vergeben: Dict[str, int] = {}

    for aid in ids:
        it = by_id.get(aid)
        if not it:
            continue
        datum = it.get("date") or ""
        jahr = datum[:4] if len(datum) >= 4 else "Ohne_Datum"
        monat = datum[:7] if len(datum) >= 7 else "Ohne_Datum"
        tag = datum[:10] if len(datum) >= 10 else ""

        if struktur == "jahr_monat":
            unterordner = ziel_ordner / jahr / monat
        elif struktur == "jahr":
            unterordner = ziel_ordner / jahr
        elif struktur == "jahr_album":
            albs = it.get("albums") or []
            alb_name = _sicherer_name(album_namen.get(albs[0], "Unsortiert")) if albs else "Unsortiert"
            unterordner = ziel_ordner / jahr / alb_name
        else:
            unterordner = ziel_ordner

        orig_name = _sicherer_name(it.get("filename") or "Foto.heic", "Foto.heic")
        stem, ext = os.path.splitext(orig_name)
        if not ext:
            ext = ".mov" if it.get("type") == "video" else ".heic"
        if format_typ == "jpeg" and it.get("type") == "image":
            ext = ".jpg"

        if datum_im_namen and tag and not stem.startswith(tag):
            dateiname = f"{tag}_{stem}{ext}"
        else:
            dateiname = f"{stem}{ext}"

        ziel_datei = unterordner / dateiname
        # Kollisionen innerhalb desselben Export-Laufs vermeiden
        key = str(ziel_datei).lower()
        if key in vergeben:
            vergeben[key] += 1
            ziel_datei = unterordner / f"{Path(dateiname).stem}_{vergeben[key]}{ext}"
        else:
            vergeben[key] = 1

        plan.append({"id": aid, "target": str(ziel_datei), "name": ziel_datei.name,
                     "size": it.get("size") or 0, "ts": it.get("ts") or 0,
                     "prefix": tag + "_" if datum_im_namen and tag and not stem.startswith(tag) else ""})
    return plan


def _export_datei():
    return config.DATA_DIR / "fotos_export.json"


def _speichere_json(pfad, daten):
    tmp = pfad.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(daten, f, ensure_ascii=False, separators=(",", ":"))
        f.flush()
        os.fsync(f.fileno())
    tmp.replace(pfad)


def export_status():
    with _LOCK:
        st = {k: v for k, v in EXPORT_STATUS.items() if k not in ("abbrechen", "auftrag_hash")}
        if not st["gesamt"] and _export_datei().is_file():
            job = json.loads(_export_datei().read_text())
            if job["offen"]:
                st.update(fortsetzen=True, gesamt=len(job["plan"]), ziel=job["ziel"],
                          aktuell="Letzten Auftrag erneut prüfen und fortsetzen",
                          verschieben=job["verschieben"])
        return st


def _weiter():
    if EXPORT_STATUS["abbrechen"]:
        raise InterruptedError("Abgebrochen")


def _ziel_ok(job, pfad):
    root = Path(job["ziel"])
    if (not pfad.is_relative_to(root) or ".." in pfad.parts or pfad.resolve() != pfad
            or root.stat().st_dev != job["device"]):
        raise FotosFehler("Ziel wurde geändert oder das Laufwerk wurde getrennt.")
    if root.parts[1:2] == ("Volumes",) and not os.path.ismount(Path(*root.parts[:3])):
        raise FotosFehler("Laufwerk nicht mehr angeschlossen.")


def _pruefsumme(pfad):
    h = hashlib.sha256()
    with pfad.open("rb") as f:
        while block := f.read(1024 * 1024):
            _weiter()
            h.update(block)
    return h.hexdigest()


def _datenstrom(auftrag, datei, timeout=180):
    # Ein Prozess je Ressource begrenzt auch blockierte iCloud-Abrufe.
    h = hashlib.sha256()
    anzahl = 0
    with tempfile.TemporaryFile() as err, subprocess.Popen(
        [str(_helfer_pfad()), "stream"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        stderr=err, bufsize=0
    ) as proc:
        try:
            with proc.stdin:
                daten = memoryview(json.dumps(auftrag).encode())
                while daten:
                    daten = daten[proc.stdin.write(daten):]
            letzte = time.monotonic()
            while True:
                _weiter()
                if not select.select([proc.stdout], [], [], 0.3)[0]:
                    if time.monotonic() - letzte > timeout:
                        raise FotosFehler("Keine Daten von Apple Fotos. iCloud-Verbindung prüfen.")
                    continue
                block = os.read(proc.stdout.fileno(), 1024 * 1024)
                if not block:
                    break
                datei.write(block)
                h.update(block)
                anzahl += len(block)
                EXPORT_STATUS["lauf_bytes"] = anzahl
                letzte = time.monotonic()
            if proc.wait(timeout=10) or not anzahl:
                err.seek(0)
                raise FotosFehler(err.read().decode(errors="replace").strip()[-500:] or "Keine Originaldaten erhalten.")
            return h.hexdigest(), anzahl
        finally:
            if proc.poll() is None:
                proc.kill()


def _veroeffentliche(tmp, ziel):
    # macOS RENAME_EXCL verhindert Überschreiben auch bei gleichzeitigen Finder-Aktionen.
    rename = ctypes.CDLL(None, use_errno=True).renamex_np
    if rename(os.fsencode(tmp), os.fsencode(ziel), 0x00000004):
        nr = ctypes.get_errno()
        if nr not in (errno.ENOTSUP, errno.EINVAL, errno.ENOSYS):
            raise OSError(nr, os.strerror(nr), str(ziel))
        # Manche externen Dateisysteme unterstützen RENAME_EXCL nicht.
        # Ausschließlich neu anlegen und auch die zweite Übertragung prüfen.
        with tmp.open("rb") as src, ziel.open("xb") as dst:
            try:
                while block := src.read(1024 * 1024):
                    _weiter()
                    dst.write(block)
                dst.flush()
                os.fsync(dst.fileno())
                if _pruefsumme(tmp) != _pruefsumme(ziel):
                    raise FotosFehler("Prüfsumme der Zieldatei stimmt nicht.")
                os.utime(ziel, (tmp.stat().st_mtime, tmp.stat().st_mtime))
            except Exception:
                # Nur unsere eigene, unvollständige Ausgabe ins private Arbeitsverzeichnis zurückholen.
                if ziel.exists() and os.path.samestat(os.fstat(dst.fileno()), ziel.lstat()):
                    ziel.rename(tmp.parent / "unvollstaendig")
                raise


def _kopiere_teil(job, eintrag, snapshot, part, jpeg):
    from organizer import get_unique_target_path
    aid = eintrag["id"]
    key = f"{aid}:{part['index']}"
    alt = job["geprueft"].get(key)
    ziel = Path(eintrag["target"])
    if not jpeg:
        name = _sicherer_name(part["name"], ziel.name)
        ziel = ziel.with_name(eintrag["prefix"] + name)
    _ziel_ok(job, ziel)
    ziel.parent.mkdir(parents=True, exist_ok=True)
    if ziel.parent.stat().st_dev != job["device"]:
        raise FotosFehler("Unterordner liegt auf einem anderen Laufwerk.")
    if alt and alt["snapshot"] == snapshot:
        bisher = Path(alt["target"])
        _ziel_ok(job, bisher)
        EXPORT_STATUS["aktuell"] = "Prüfe " + bisher.name
        if bisher.is_file() and _pruefsumme(bisher) == alt["sha256"]:
            return alt, True

    EXPORT_STATUS.update(aktuell="Lade " + ziel.name, lauf_bytes=0)
    req = dict(id=aid, snapshot=snapshot, index=part["index"], part=part, jpeg=jpeg)
    with tempfile.TemporaryDirectory(dir=ziel.parent, prefix=".fotos-") as temp:
        tmp = Path(temp) / "daten"
        with tmp.open("xb") as f:
            digest, size = _datenstrom(req, f)
            f.flush()
            os.fsync(f.fileno())
        if not size or (not jpeg and part["size"] > 0 and size != part["size"]):
            raise FotosFehler("Dateigröße stimmt nicht mit dem Original überein.")
        EXPORT_STATUS["aktuell"] = "Prüfe " + ziel.name
        if _pruefsumme(tmp) != digest:
            raise FotosFehler("Prüfsumme der Kopie stimmt nicht.")
        _ziel_ok(job, ziel)
        # Beim Verschieben immer eine eigene Kopie anlegen, die kein älterer
        # Verlaufseintrag als rückgängig zu machende Kopie entfernen kann.
        identisch = (job["skip"] and not job["verschieben"] and ziel.is_file()
                      and ziel.stat().st_size == size and _pruefsumme(ziel) == digest)
        if not identisch:
            ziel = get_unique_target_path(ziel)
            if eintrag["ts"]:
                os.utime(tmp, (eintrag["ts"], eintrag["ts"]))
            _weiter()
            _veroeffentliche(tmp, ziel)
        stat = ziel.stat()
        return dict(target=str(ziel), sha256=digest, size=size, snapshot=snapshot,
                    inode=stat.st_ino, erstellt=stat.st_birthtime), identisch


def _export_lauf(job):
    st = EXPORT_STATUS
    ids = [e["id"] for e in job["plan"]]
    result = _run_helfer(["inventory"], {"ids": ids}, timeout=120)
    if not result.get("ok"):
        raise FotosFehler(result.get("error") or "Originale nicht verfügbar.")
    items = result["items"]
    bedarf = 0
    for e in job["plan"]:
        snapshot = items.get(e["id"], {})
        jpeg = job["jpeg"] and not snapshot.get("video")
        parts = snapshot.get("parts", [])
        for part in (parts[:1] if jpeg else parts):
            size = max(0, part["size"]) or e["size"]
            st["gesamt_bytes"] += size
            alt = job["geprueft"].get(f"{e['id']}:{part['index']}")
            if not alt or alt["snapshot"] != snapshot or not Path(alt["target"]).is_file():
                bedarf += size
    frei = shutil.disk_usage(job["ziel"]).free
    if bedarf > frei:
        raise FotosFehler(f"Zu wenig Platz. Geschätzt {bedarf/1e9:.2f} GB nötig, {frei/1e9:.2f} GB frei.")

    journal = config.DATA_DIR / "fotos_export_teile.jsonl"
    with journal.open("a", encoding="utf-8") as protokoll:
        _export_medien(job, items, protokoll)
    _weiter()
    if st["fehler_anzahl"]:
        raise FotosFehler("Nicht alle Medien konnten geprüft werden.")
    if job["verschieben"]:
        _pruefe_alle(job)
        _weiter()
        st["aktuell"] = "Alle Originale geprüft. Noch nichts gelöscht."
    else:
        job["offen"] = False
        st["aktuell"] = "Alle Kopien geprüft."


def _export_medien(job, items, protokoll):
    st = EXPORT_STATUS
    for e in job["plan"]:
        _weiter()
        aid = e["id"]
        snapshot = items.get(aid)
        try:
            if not snapshot or not snapshot["complete"] or not snapshot["parts"]:
                raise FotosFehler("Original oder Live-Photo-Video fehlt.")
            jpeg = job["jpeg"] and not snapshot["video"]
            parts = snapshot["parts"]
            for part in (parts[:1] if jpeg else parts):
                _weiter()
                record, reused = _kopiere_teil(job, e, snapshot, part, jpeg)
                key = f"{aid}:{part['index']}"
                if not reused or job["geprueft"].get(key) != record:
                    # Nur den neuen Teil schreiben, auch bei mehreren tausend Medien.
                    row = dict(id=aid, key=key, record=record, neu=not reused, zeit=datetime.now().isoformat())
                    protokoll.write(json.dumps(row) + "\n")
                    protokoll.flush()
                    os.fsync(protokoll.fileno())
                e["snapshot"] = snapshot
                job["geprueft"][key] = record
                st["uebersprungen" if reused else "exportiert"] += 1
                st.update(bytes=st["bytes"] + record["size"], lauf_bytes=0)
        except InterruptedError:
            raise
        except (FotosFehler, OSError, subprocess.SubprocessError) as exc:
            st["fehler_anzahl"] += 1
            st["letzte_fehler"].append(e["name"] + " – " + str(exc))
            st["lauf_bytes"] = 0
        st["erledigt"] += 1


def _lese_fortschritt(job):
    journal = config.DATA_DIR / "fotos_export_teile.jsonl"
    if not journal.exists():
        return
    eintraege = {e["id"]: e for e in job["plan"]}
    actions = []
    with journal.open(encoding="utf-8") as f:
        if f.readline().strip() != job["manifest"]:
            return
        for line in f:
            if not line.endswith("\n"):
                break
            row = json.loads(line)
            record = row["record"]
            job["geprueft"][row["key"]] = record
            eintraege[row["id"]]["snapshot"] = record["snapshot"]
            if row["neu"]:
                actions.append(dict(source="Apple Fotos/" + row["id"], target=record["target"],
                                    copy_mode=True, foto_sha256=record["sha256"], timestamp=row["zeit"],
                                    foto_inode=record["inode"], foto_erstellt=record["erstellt"]))
    if actions:
        move = job["verschieben"]
        _speichere_json(config.HISTORY_DIR / job["manifest"], {
            "created_at": actions[0]["timestamp"], "actions": actions, "total_actions": len(actions),
            "foto_verschieben": move, "rueckgaengig": not move,
            "beschreibung": "Fotos – geschützte Kopien zum Verschieben" if move else "Fotos kopiert"})


def _pruefe_alle(job):
    expected = {}
    stats = {}
    for e in job["plan"]:
        aid = e["id"]
        snapshot = e["snapshot"]
        expected[aid] = snapshot
        for part in snapshot["parts"]:
            r = job["geprueft"][f"{aid}:{part['index']}"]
            path = Path(r["target"])
            EXPORT_STATUS["aktuell"] = "Abschlussprüfung " + path.name
            _ziel_ok(job, path)
            before = path.stat()
            if (r["snapshot"] != snapshot or not path.is_file() or before.st_size != r["size"]
                    or _pruefsumme(path) != r["sha256"]):
                raise FotosFehler("Kopie fehlt oder wurde verändert: " + path.name)
            stats[path] = before
    for path, before in stats.items():
        _ziel_ok(job, path)
        after = path.stat()
        if (after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns) != (
                before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns):
            raise FotosFehler("Zieldatei wurde während der Prüfung verändert.")
    return expected


def _starte_auftrag(job, loeschen=False, fortsetzen=False):
    with _LOCK:
        if EXPORT_STATUS["laeuft"]:
            raise FotosFehler("Es läuft bereits ein Foto-Export.")
        if not loeschen:
            journal = config.DATA_DIR / "fotos_export_teile.jsonl"
            if fortsetzen:
                _lese_fortschritt(job)
                # Einen bei Stromausfall abgebrochenen letzten Eintrag verwerfen.
                if journal.exists():
                    with journal.open("rb+") as f:
                        data = f.read()
                        f.truncate(data.rfind(b"\n") + 1)
            else:
                journal.write_text(job["manifest"] + "\n")
            _speichere_json(_export_datei(), job)
            EXPORT_STATUS.update(gesamt=len(job["plan"]), erledigt=0, exportiert=0, uebersprungen=0,
                                 fehler_anzahl=0, letzte_fehler=[], bytes=0, gesamt_bytes=0, lauf_bytes=0)
        EXPORT_STATUS.update(laeuft=True, fertig=False, abbrechen=False, fehler="", token="",
                             fortsetzen=False, ziel=job["ziel"], verschieben=job["verschieben"],
                             loeschen=loeschen, geloescht=False, start=time.time(),
                             aktuell="Prüfe Kopien…" if loeschen else "Prüfe Originale und freien Speicher…")

    def worker():
        st = EXPORT_STATUS
        try:
            if loeschen:
                expected = _pruefe_alle(job)
                _weiter()
                st["aktuell"] = "Warte auf Apple Fotos…"
                job["offen"] = False
                _speichere_json(_export_datei(), job)
                loesche_fotos(list(expected), expected=expected)
                st.update(geloescht=True, aktuell="In „Zuletzt gelöscht“ verschoben.")
            else:
                try:
                    _export_lauf(job)
                finally:
                    _lese_fortschritt(job)
                    _speichere_json(_export_datei(), job)
                if job["verschieben"]:
                    _weiter()
                    st.update(auftrag_hash=hashlib.sha256(_export_datei().read_bytes()).hexdigest(),
                              token=secrets.token_urlsafe(24))
        except Exception as exc:
            st.update(fehler=str(exc) or "Prüfung fehlgeschlagen", token="", aktuell="",
                      fortsetzen=job["offen"])
        finally:
            with _LOCK:
                st.update(laeuft=False, fertig=True)

    threading.Thread(target=worker, daemon=True).start()
    return {"ok": True, "gesamt": len(job["plan"]), "ziel": job["ziel"]}


def starte_export(ids, ziel_ordner, struktur="jahr_monat", format_typ="original",
                  ueberspringen=True, datum_im_namen=False, verschieben=False):
    if verschieben and format_typ != "original":
        raise FotosFehler("Verschieben ist nur mit unveränderten Originalen möglich.")
    sauber = list(dict.fromkeys(str(i) for i in (ids or []) if i))
    if not sauber:
        raise FotosFehler("Keine Medien ausgewählt.")
    ziel = _pruefe_zielpfad(ziel_ordner)
    plan = baue_export_plan(sauber, ziel, struktur, format_typ, datum_im_namen)
    if len(plan) != len(sauber):
        raise FotosFehler("Auswahl unvollständig. Bitte Mediathek neu einlesen.")
    job = dict(plan=plan, ziel=str(ziel), device=ziel.stat().st_dev, jpeg=format_typ == "jpeg",
               skip=ueberspringen, verschieben=verschieben, offen=True, geprueft={},
               manifest=datetime.now().strftime("manifest_%Y%m%d_%H%M%S_%f.json"))
    return _starte_auftrag(job)


def export_fortsetzen():
    with _LOCK:
        if EXPORT_STATUS["laeuft"]:
            raise FotosFehler("Es läuft bereits ein Foto-Export.")
        job = json.loads(_export_datei().read_text())
        if not job["offen"]:
            raise FotosFehler("Kein offener Export.")
        ziel = _pruefe_zielpfad(job["ziel"])
        job["device"] = ziel.stat().st_dev
        return _starte_auftrag(job, fortsetzen=True)


def export_bestaetigen(token, bestaetigt):
    with _LOCK:
        if (bestaetigt is not True or not token or token != EXPORT_STATUS.get("token")
                or EXPORT_STATUS["laeuft"] or EXPORT_STATUS["fehler"]):
            raise FotosFehler("Keine gültige Bestätigung für einen geprüften Export.")
        daten = _export_datei().read_bytes()
        if hashlib.sha256(daten).hexdigest() != EXPORT_STATUS.get("auftrag_hash"):
            raise FotosFehler("Der geprüfte Auftrag wurde geändert.")
        job = json.loads(daten)
        if not job["offen"] or not job["verschieben"] or job["jpeg"]:
            raise FotosFehler("Kein geprüfter Verschiebeauftrag.")
        return _starte_auftrag(job, loeschen=True)


def abbrechen_export() -> dict:
    with _LOCK:
        EXPORT_STATUS["abbrechen"] = True
    return {"ok": True}


# --- DUPLIKATE & ÄHNLICHE FOTOS IN DER MEDIATHEK ---

def _lade_hashes_cache() -> Dict[str, str]:
    pfad = _hashes_cache_pfad()
    if pfad.is_file():
        try:
            daten = json.loads(pfad.read_text(encoding="utf-8"))
            if isinstance(daten, dict):
                return daten
        except Exception:
            pass
    return {}


def _speichere_hashes_cache(cache: Dict[str, str]) -> None:
    pfad = _hashes_cache_pfad()
    tmp = pfad.with_suffix(".tmp")
    with _LOCK:
        tmp.write_text(json.dumps(cache), encoding="utf-8")
        tmp.replace(pfad)


def _bestes_original_sortkey(it: dict) -> tuple:
    return (
        1 if it.get("fav") else 0,
        int(it.get("w") or 0) * int(it.get("h") or 0),
        int(it.get("size") or 0),
        1 if (it.get("albums") or []) else 0,
        1 if (it.get("date") or "") else 0,
    )


if hasattr(int, "bit_count"):
    def _bit_count(x: int) -> int:
        return x.bit_count()
else:
    def _bit_count(x: int) -> int:
        return bin(x).count("1")


def finde_duplikat_gruppen(items: List[dict], hashes: Dict[str, str], album_namen: Dict[str, str], modus: str = "exakt") -> List[dict]:
    """Gruppiert doppelte oder sehr ähnliche Fotos anhand ihrer 64-Bit-dHashes."""
    max_dist = 3 if modus == "exakt" else 7
    num_bands = 4 if modus == "exakt" else 8
    band_bits = 64 // num_bands
    band_mask = (1 << band_bits) - 1

    eintraege: List[Tuple[int, dict]] = []
    for it in items:
        if it.get("type") != "image":
            continue
        h_hex = hashes.get(it.get("id", ""))
        if not h_hex or len(h_hex) != 16:
            continue
        try:
            h_int = int(h_hex, 16)
        except ValueError:
            continue
        # Einfarbige / leere Bilder (0x0000... oder 0xffff...) auslassen
        if h_int == 0 or h_int == 0xFFFFFFFFFFFFFFFF:
            continue
        eintraege.append((h_int, it))

    n = len(eintraege)
    if n < 2:
        return []

    parent = list(range(n))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    # Band-Index für schnelle Kandidatensuche (Pigeonhole-Prinzip)
    for band in range(num_bands):
        shift = band * band_bits
        buckets: Dict[int, List[int]] = {}
        for i, (h_int, _) in enumerate(eintraege):
            key = (h_int >> shift) & band_mask
            buckets.setdefault(key, []).append(i)
        for idxs in buckets.values():
            m = len(idxs)
            if m < 2 or m > 500:
                continue
            for a_pos in range(m):
                ia = idxs[a_pos]
                ha = eintraege[ia][0]
                for b_pos in range(a_pos + 1, m):
                    ib = idxs[b_pos]
                    if _bit_count(ha ^ eintraege[ib][0]) <= max_dist:
                        union(ia, ib)

    # Gruppen einsammeln
    komponenten: Dict[int, List[dict]] = {}
    for i, (_, it) in enumerate(eintraege):
        komponenten.setdefault(find(i), []).append(it)

    gruppen = []
    gid = 1
    for mitglieder in komponenten.values():
        if len(mitglieder) < 2:
            continue
        # Sehr große Cluster (z. B. 100 fast leere Dokumente) sinnvoll begrenzen
        mitglieder.sort(key=_bestes_original_sortkey, reverse=True)
        aufbereitet = []
        for idx_m, m in enumerate(mitglieder[:30]):
            kopie = dict(m)
            kopie["album_namen"] = [album_namen.get(aid, "") for aid in (m.get("albums") or []) if aid in album_namen]
            kopie["behalten"] = (idx_m == 0)
            aufbereitet.append(kopie)
        einsparung = sum(int(m.get("size") or 0) for m in aufbereitet[1:])
        gruppen.append({
            "gruppe_id": gid,
            "einsparung_bytes": einsparung,
            "items": aufbereitet,
        })
        gid += 1

    gruppen.sort(key=lambda g: (g["einsparung_bytes"], len(g["items"])), reverse=True)
    return gruppen


def duplikate_status(mit_gruppen: bool = True) -> dict:
    with _LOCK:
        daten = {k: v for k, v in DUPLIKAT_STATUS.items() if k not in ("abbrechen", "gruppen")}
        if mit_gruppen:
            daten["gruppen"] = DUPLIKAT_STATUS["gruppen"]
        return daten


def starte_duplikat_suche(modus: str = "exakt") -> dict:
    modus = "aehnlich" if modus == "aehnlich" else "exakt"
    idx = lade_index()
    if not idx:
        raise FotosFehler("Bitte zuerst die Fotos-Mediathek einlesen.")

    with _LOCK:
        if DUPLIKAT_STATUS["laeuft"]:
            return {"ok": True, "laeuft": True}
        DUPLIKAT_STATUS.update({
            "laeuft": True,
            "fertig": False,
            "abbrechen": False,
            "modus": modus,
            "phase": "Prüfe gespeicherte Bild-Fingerabdrücke…",
            "erledigt": 0,
            "gesamt": 0,
            "gruppen_anzahl": 0,
            "duplikate_anzahl": 0,
            "einsparung_bytes": 0,
            "fehler": "",
            "gruppen": [],
        })

    def _worker():
        tmp_out = _fotos_dir() / "hashes_neu.tmp.json"
        proc = None
        try:
            alle = idx.get("items", [])
            album_namen = {a["id"]: a["title"] for a in idx.get("albums", [])}
            cache = _lade_hashes_cache()
            bilder = [it for it in alle if it.get("type") == "image"]
            fehlend = [it["id"] for it in bilder if it["id"] not in cache]

            if fehlend:
                with _LOCK:
                    DUPLIKAT_STATUS["gesamt"] = len(fehlend)
                    DUPLIKAT_STATUS["phase"] = f"Berechne Bild-Fingerabdrücke für {len(fehlend)} neue Fotos…"

                helfer = _helfer_pfad()
                proc = subprocess.Popen(
                    [str(helfer), "hashes", "--out", str(tmp_out)],
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    bufsize=1,
                )
                assert proc.stdin is not None and proc.stdout is not None
                proc.stdin.write(json.dumps({"ids": fehlend}))
                proc.stdin.close()

                for zeile in proc.stdout:
                    with _LOCK:
                        if DUPLIKAT_STATUS["abbrechen"]:
                            proc.terminate()
                            break
                    zeile = zeile.strip()
                    if not zeile.startswith("{"):
                        continue
                    try:
                        ev = json.loads(zeile)
                    except json.JSONDecodeError:
                        continue
                    if ev.get("event") == "progress":
                        with _LOCK:
                            DUPLIKAT_STATUS["erledigt"] = int(ev.get("done") or 0)
                            DUPLIKAT_STATUS["gesamt"] = int(ev.get("total") or len(fehlend))
                    elif ev.get("event") == "done":
                        if not ev.get("ok"):
                            raise FotosFehler(ev.get("error") or "Hash-Berechnung fehlgeschlagen.")
                        break
                proc.wait(timeout=30)

                with _LOCK:
                    if DUPLIKAT_STATUS["abbrechen"]:
                        DUPLIKAT_STATUS["phase"] = "Abgebrochen"
                        return

                if tmp_out.is_file():
                    neu = json.loads(tmp_out.read_text(encoding="utf-8"))
                    if isinstance(neu, dict):
                        cache.update(neu)
                        _speichere_hashes_cache(cache)
                    tmp_out.unlink(missing_ok=True)

            with _LOCK:
                DUPLIKAT_STATUS["phase"] = "Vergleiche Fotos und bilde Duplikat-Gruppen…"

            gruppen = finde_duplikat_gruppen(alle, cache, album_namen, modus=modus)
            dups_sum = sum(len(g["items"]) - 1 for g in gruppen)
            einsparung = sum(g["einsparung_bytes"] for g in gruppen)
            with _LOCK:
                DUPLIKAT_STATUS.update({
                    "gruppen": gruppen,
                    "gruppen_anzahl": len(gruppen),
                    "duplikate_anzahl": dups_sum,
                    "einsparung_bytes": einsparung,
                    "phase": "Fertig",
                })
        except Exception as exc:
            with _LOCK:
                DUPLIKAT_STATUS["fehler"] = str(exc)
                DUPLIKAT_STATUS["phase"] = "Fehler"
        finally:
            if proc and proc.poll() is None:
                try:
                    proc.kill()
                except Exception:
                    pass
            try:
                tmp_out.unlink(missing_ok=True)
            except OSError:
                pass
            with _LOCK:
                DUPLIKAT_STATUS["laeuft"] = False
                DUPLIKAT_STATUS["fertig"] = True

    threading.Thread(target=_worker, daemon=True).start()
    return {"ok": True, "laeuft": True}


def abbrechen_duplikat_suche() -> dict:
    with _LOCK:
        DUPLIKAT_STATUS["abbrechen"] = True
    return {"ok": True}
