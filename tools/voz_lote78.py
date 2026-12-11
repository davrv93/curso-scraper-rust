"""Corte del lote 7–8 (ids viejos por capítulo). La voz se saltó «Por defecto, libros.csv» y «En main, una sola línea…»:
esas dos frases se cortan como salgan y NO se migran (se piden de nuevo, completas, en el lote de frases nuevas)."""
import importlib.util, os, re, sys
from pathlib import Path
os.environ["TTS_SOLO_LITE"] = "1"
MOTOR = Path.home() / "Downloads/resumenes-semana-2026-12-05/tools"
sys.path.insert(0, str(MOTOR)); sys.path.insert(0, str(Path(__file__).parent))
sp = importlib.util.spec_from_file_location("motor_voz", MOTOR / "voz.py"); V = importlib.util.module_from_spec(sp); sp.loader.exec_module(V)
import guion_v1
BASE = Path(__file__).resolve().parent.parent
OIDO = {"c7e05p04": "Y salida, la ruta del archivo", "c7e06p01": "Si alguien escribe mal una opción", "c7e09p03": "Miluna el encabezado y mil libros", "c8e03p04": "CSDs Allow es para todos", "c8e02p02": "This Allow indica qué rutas"}
def partes(t): return re.sub(r"\{([^|}]*)\|[^}]*\}", r"\1", t), re.sub(r"\{[^|}]*\|([^}]*)\}", r"\1", t)
segs = []
for cap in guion_v1.CAPS:
    if cap["n"] in (7, 8):
        for i, e in enumerate(cap["escenas"], 1):
            for j, p in enumerate(e["pasos"], 1):
                if p["t"]:
                    a, b = partes(p["t"]); k = f"c{cap['n']}e{i:02d}p{j:02d}"
                    s = {"id": k, "texto": a, "voz": b}
                    if k in OIDO: s["dicho"] = OIDO[k]
                    segs.append(s)
V.procesar({"pronuncia": []}, BASE / "voz/L78", "L78", "_lote", segs, {s["id"] for s in segs})
