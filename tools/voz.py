#!/usr/bin/env python3
"""Voz del curso con gemini-3.8-flash-lite-tts (único modelo, sin respaldo).

  python3 tools/voz.py            pide en UN pedido todas las frases del guion que aún no tienen audio, las corta y las limpia
  python3 tools/voz.py --lista    solo dice cuántas faltan
  python3 tools/voz.py --migrar   (una vez) pasa los lotes viejos por capítulo (voz/L12…L78, guion_v1) a voz/frases/

Cada frase se guarda por la huella de su texto hablado: voz/frases/f<sha1[:10]>.wav + .palabras.json.
Así se pueden mover, insertar o quitar escenas sin volver a pedir voz; solo se pide lo que cambió de texto.
Reusa el motor de ~/Downloads/resumenes-semana-2026-12-05/tools/voz.py (pedido, corte con whisper, limpieza).
"""
import hashlib, importlib.util, os, re, shutil, sys
from pathlib import Path

os.environ["TTS_SOLO_LITE"] = "1"
os.environ.setdefault("TTS_ESTILO", "Lee en español de Perú, tuteando, con voz de profesora joven, amable y clara que enseña a "
                      "programar paso a paso: cálida, segura, ritmo natural y pausado, sin apurarte. Haz una pausa breve entre párrafos.")
MOTOR = Path.home() / "Downloads/resumenes-semana-2026-12-05/tools"
sys.path.insert(0, str(MOTOR))
_spec = importlib.util.spec_from_file_location("motor_voz", MOTOR / "voz.py")
V = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(V)      # el motor
sys.path.insert(0, str(Path(__file__).parent))
import guion         # noqa: E402

BASE = Path(__file__).resolve().parent.parent
FRASES = BASE / "voz" / "frases"
LOTES = {"12": (1, 2), "34": (3, 4), "56": (5, 6), "78": (7, 8)}
PRONUNCIA = ["Rust", "cargo", "crate", "crates", "reqwest", "Tokio", "scraper", "struct", "async", "await", "release", "match"]
# Inicio de frase tal como lo transcribe whisper, cuando difiere del texto (solo para ubicar el corte).
OIDO = {"Try collect junta": "TryCollect junta todo en una lista"}


def partes(t):
    """(subtítulo, voz) de un texto con marcas {leído|dicho}."""
    return re.sub(r"\{([^|}]*)\|[^}]*\}", r"\1", t), re.sub(r"\{[^|}]*\|([^}]*)\}", r"\1", t)


def huella(dicho):
    return "f" + hashlib.sha1(dicho.encode()).hexdigest()[:10]


def frases(caps):
    vistos = set()
    for cap in caps:
        for e in cap["escenas"]:
            for p in e["pasos"]:
                if p["t"]:
                    sub, dicho = partes(p["t"])
                    k = huella(dicho)
                    if k in vistos:
                        continue
                    vistos.add(k)
                    s = {"id": k, "texto": sub, "voz": dicho}
                    for ini, oido in OIDO.items():
                        if dicho.startswith(ini):
                            s["dicho"] = oido
                    yield s


# Frases de los lotes viejos que salieron mal (prefijo de estilo leído, corte corrido, frase que la voz se saltó):
# no se migran, así se piden de nuevo completas.
MALAS = {"c5e01p01", "c5e08p03", "c6e01p01", "c7e05p04", "c7e06p01", "c8e04p01"}


def migrar():
    import guion_v1
    FRASES.mkdir(parents=True, exist_ok=True)
    n = falta = 0
    for cap in guion_v1.CAPS:
        lote = next(k for k, v in LOTES.items() if cap["n"] in v)
        for i, e in enumerate(cap["escenas"], 1):
            for j, p in enumerate(e["pasos"], 1):
                if not p["t"]:
                    continue
                viejo = BASE / "voz" / f"L{lote}" / "audio/limpia" / f"c{cap['n']}e{i:02d}p{j:02d}"
                k = huella(partes(p["t"])[1])
                if viejo.name in MALAS:
                    for ext in (".wav", ".palabras.json"):
                        (FRASES / (k + ext)).unlink(missing_ok=True)
                    continue
                if not Path(str(viejo) + ".wav").exists():
                    falta += 1
                    continue
                for ext in (".wav", ".palabras.json"):
                    shutil.copy(str(viejo) + ext, FRASES / (k + ext))
                n += 1
    print(f"migradas {n} frases; sin audio todavía: {falta}")


def main():
    if "--migrar" in sys.argv:
        return migrar()
    FRASES.mkdir(parents=True, exist_ok=True)
    segs = [s for s in frases(guion.CAPS) if not (FRASES / (s["id"] + ".wav")).exists()]
    print(f"faltan {len(segs)} frases, {sum(len(s['voz'].split()) for s in segs)} palabras", flush=True)
    if not segs or "--lista" in sys.argv:
        return
    n = 1
    while (BASE / "voz" / f"LX{n}").exists():
        n += 1
    R = BASE / "voz" / f"LX{n}"
    for d in ("google", "v", "proc", "limpia"):
        (R / "audio" / d).mkdir(parents=True, exist_ok=True)
    V.procesar({"pronuncia": PRONUNCIA}, R, f"LX{n}", "_lote", segs, {s["id"] for s in segs})
    for s in segs:
        for ext in (".wav", ".palabras.json"):
            shutil.copy(R / "audio/limpia" / (s["id"] + ext), FRASES / (s["id"] + ext))
    print(f"listas {len(segs)} frases en voz/frases", flush=True)


if __name__ == "__main__":
    main()
