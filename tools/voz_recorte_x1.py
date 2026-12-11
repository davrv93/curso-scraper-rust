"""Recorta de nuevo cuatro frases del lote LX1 cuyo inicio quedó corrido («a devolver» pasó por «Antes de»; «y Err» por «Y el»).
El inicio se fuerza con el segundo exacto de la palabra en la transcripción del lote."""
import importlib.util, json, os, shutil, sys
from pathlib import Path
os.environ["TTS_SOLO_LITE"] = "1"
sys.path.insert(0, str(Path(__file__).parent))
sp = importlib.util.spec_from_file_location("voz_curso", Path(__file__).parent / "voz.py"); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
import guion
R = C.BASE / "voz/LX1"
d = json.loads((R / "audio/google/_lote.json").read_text())
pal = [(x["text"].strip(), x["offsets"]["from"] / 1000, x["offsets"]["to"] / 1000) for x in d["transcription"] if x["text"].strip()]

def inicio(*palabras):
    n = [C.V.norm(w) for w in palabras]
    for i in range(1, len(pal) - len(n)):
        if [C.V.norm(pal[i + q][0]) for q in range(len(n))] == n:
            return round((pal[i - 1][2] + pal[i][1]) / 2, 3)
    raise SystemExit(f"no encuentro {palabras}")

FORZAR = {"Antes de seguir, ordenemos": inicio("Antes", "de", "seguir"), "Y el signo de interrogación funciona": 137.1}   # whisper marca 136.14, pero el silencio real entre frases va de 136.83 a 137.39 (silencedetect)
ids = [l.split(":")[0].strip() for l in (C.BASE / "voz/log4.txt").read_text().splitlines() if l.startswith("  f")]
todas = {s["id"]: s for s in C.frases(guion.CAPS)}
segs = [todas[i] for i in ids]
tocar = set()
for k, s in enumerate(segs):
    for ini, t in FORZAR.items():
        if s["voz"].startswith(ini):
            s["t0"] = t; tocar |= {s["id"], segs[k - 1]["id"]}; print("fuerzo", s["id"], t)
assert len(tocar) == 4, tocar
C.V.procesar({"pronuncia": C.PRONUNCIA}, R, "LX1", "_lote", segs, tocar)
for i in tocar:
    for ext in (".wav", ".palabras.json"):
        shutil.copy(R / "audio/limpia" / (i + ext), C.FRASES / (i + ext))
