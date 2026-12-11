#!/usr/bin/env python3
"""Arma los proyectos HyperFrames del curso: un proyecto por capítulo y por formato.

  python3 tools/armar.py            todos los capítulos, formatos h (1920×1080, escritorio) y v (1080×1920, WhatsApp)
  python3 tools/armar.py 3          solo el capítulo 3
  python3 tools/armar.py 3 v        solo el capítulo 3 vertical
  python3 tools/armar.py --tiempos  solo imprime duraciones

Lee tools/guion.py, el código real de codigo/, las salidas reales de salidas/, las capturas de capturas/ y la voz de voz/.
Escribe video/cap<N>-<h|v>/ (index.html + compositions/ + assets/) y renders/cap<N>.vtt.
La voz es el reloj: cada paso dura lo que su frase (más AIRE) o lo que tarde su acción en pantalla, lo que sea mayor.
"""
import hashlib, html, json, math, os, re, shutil, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import guion  # noqa: E402

BASE = Path(__file__).resolve().parent.parent
FF = "/opt/homebrew/bin/ffmpeg"
MUSICA = Path(os.environ.get("MUSICA", Path.home() / "Downloads/resumenes-semana-2026-12-05/tools/musica-lyria-2.mp3"))
LOGO = Path.home() / "Downloads/resumenes-semana-2026-12-05/tools/jmd-logo-blanco.svg"
AIRE = float(os.environ.get("AIRE", "1.42"))      # silencio después de cada frase
ENTRADA, SALIDA = 0.7, 1.0                        # aire al entrar y al salir de cada escena
TEMPO = float(os.environ.get("TEMPO", "0.9"))   # la voz un poco más lenta: es un curso, hay que poder seguir el código
FRASES = BASE / "voz" / "frases"

FORMATOS = {
    "h": dict(W=1920, H=1080, cab=(0, 0, 1920, 76), esc=(56, 112, 1200, 868), txt=(1296, 112, 568, 868),
              f_cod=25, lh_cod=36, f_ter=24, lh_ter=34, cols=78, f_txt=34, f_txt2=29, largo_txt=230,
              f_tit=92, f_h2=46, f_nodo=38, f_det=26),
    "v": dict(W=1080, H=1920, cab=(40, 150, 1000, 84), esc=(40, 256, 1000, 1040), txt=(40, 1322, 1000, 330),
              f_cod=27, lh_cod=40, f_ter=25, lh_ter=36, cols=62, f_txt=38, f_txt2=33, largo_txt=215,
              f_tit=96, f_h2=52, f_nodo=44, f_det=30),
}

# ─────────────────────────── utilidades ───────────────────────────


def esc(s):
    return html.escape(s, quote=False)


def partes(t):
    return re.sub(r"\{([^|}]*)\|[^}]*\}", r"\1", t), re.sub(r"\{[^|}]*\|([^}]*)\}", r"\1", t)


def huella(texto):
    return "f" + hashlib.sha1(partes(texto)[1].encode()).hexdigest()[:10]


def dur_voz(texto):
    p = FRASES / (huella(texto) + ".palabras.json")
    if p.exists():
        return round(json.loads(p.read_text())["dur"] / TEMPO, 3), True
    return round(len(partes(texto)[1].split()) / 3.0 / TEMPO + 0.3, 2), False


def lineas_archivo(ruta):
    return (BASE / "codigo" / ruta).read_text().rstrip("\n").split("\n")


def salida(p):
    if "txt" in p:
        ls = p["txt"].split("\n") if p["txt"] else []
    else:
        ls = (BASE / "salidas" / p["sal"]).read_text().rstrip("\n").split("\n")
    if p.get("sel"):
        ls = p["sel"](ls)
    return [l.rstrip() for l in ls]


# ─────────────────────────── resaltado ───────────────────────────
KW = set("as async await break const continue crate else enum false fn for if impl in let loop match mod move mut pub ref return "
         "self Self static struct super trait true type use where while dyn".split())
TOK = re.compile(r'''(?P<com>//.*$)|(?P<str>r?#?"(?:\\.|[^"\\])*"#?)|(?P<chr>'(?:\\.|[^'\\])')|(?P<atr>\#\[[^\]]*\])|(?P<num>\b\d[\d_]*(?:\.\d+)?\b)|(?P<mac>\b[a-z_]\w*!)|(?P<id>\b[A-Za-z_]\w*\b)''')


def s(cls, t):
    return f'<span class="{cls}">{esc(t)}</span>'


def rust(linea, estado):
    """HTML de una línea de Rust. estado['crudo'] = dentro de un r#"…"# de varias líneas."""
    if estado.get("crudo"):
        if '"#' in linea:
            estado["crudo"] = False
        return s("st", linea)
    if 'r#"' in linea and '"#' not in linea.split('r#"', 1)[1]:
        estado["crudo"] = True
        a, b = linea.split('r#"', 1)
        return rust(a, {}) + s("st", 'r#"' + b)
    out, pos, previo = [], 0, ""
    for m in TOK.finditer(linea):
        out.append(esc(linea[pos:m.start()]))
        k, t = m.lastgroup, m.group()
        if k == "id":
            if t in KW:
                out.append(s("kw", t))
            elif previo == "fn":
                out.append(s("fn", t))
            elif t[0].isupper():
                out.append(s("ty", t))
            else:
                out.append(esc(t))
            previo = t
        else:
            out.append(s({"com": "co", "str": "st", "chr": "st", "atr": "at", "num": "nu", "mac": "ma"}[k], t))
            previo = ""
        pos = m.end()
    out.append(esc(linea[pos:]))
    return "".join(out)


def toml(linea, _):
    if linea.startswith("["):
        return s("ty", linea)
    m = re.match(r"^(\w[\w-]*)( = )(.*)$", linea)
    if m:
        v = re.sub(r'"[^"]*"', lambda x: s("st", x.group()), esc(m.group(3)).replace("&quot;", '"'))
        return s("kw", m.group(1)) + esc(m.group(2)) + v
    return esc(linea)


def marcado(linea, _):
    out, pos = [], 0
    for m in re.finditer(r'(</?[a-z0-9]+)|("[^"]*")|(\b[a-z-]+)(?==")|(/?>)', linea):
        out.append(esc(linea[pos:m.start()]))
        t = m.group()
        out.append(s("kw" if m.group(1) or m.group(4) else "st" if m.group(2) else "ty", t))
        pos = m.end()
    out.append(esc(linea[pos:]))
    return "".join(out)


def plano(linea, _):
    if linea.startswith("#"):
        return s("co", linea)
    m = re.match(r"^([\w-]+)(:)(.*)$", linea)
    return s("kw", m.group(1)) + esc(m.group(2)) + s("st", m.group(3)) if m else esc(linea)


LENG = {"rs": rust, "toml": toml, "html": marcado, "txt": plano}


def color_terminal(linea):
    m = re.match(r"^(\s*)(Compiling|Finished|Running|Adding|Creating|Updating|Locking)(\s.*)$", linea)
    if m:
        return esc(m.group(1)) + s("ok b", m.group(2)) + esc(m.group(3))
    if linea.startswith("warning"):
        return s("av b", "warning") + esc(linea[7:])
    if linea.startswith(("Error", "error")):
        return s("er b", linea[:5]) + esc(linea[5:])
    if linea.startswith("test ") and linea.endswith("ok"):
        return esc(linea[:-2]) + s("ok", "ok")
    if linea.startswith("test result: ok"):
        return esc("test result: ") + s("ok", "ok") + esc(linea[15:])
    if linea.strip() == "⋮":
        return s("co", linea)
    if re.match(r"^\s*(-->|\||\d+ \||=)", linea):
        return s("az", linea)
    return esc(linea)


# ─────────────────────────── estilos comunes ───────────────────────────
def css(F, e):
    ex, ey, ew, eh = F["esc"]
    tx, ty, tw, th = F["txt"]
    v = F["W"] < F["H"]
    return f"""
#root {{ position:absolute; inset:0; background:#0d1117; color:#e6edf3; font-family:'Inter',sans-serif; overflow:hidden; }}
.esc {{ position:absolute; left:{ex}px; top:{ey}px; width:{ew}px; height:{eh}px; }}
.dicho {{ position:absolute; left:{tx}px; top:{ty}px; width:{tw}px; height:{th}px; box-sizing:border-box; padding:{'26px 36px' if v else '34px 32px'};
  background:#161b22; border:1px solid #2a313c; border-radius:18px; }}
.dicho .et {{ font:600 {24 if not v else 26}px 'JetBrains Mono',monospace; letter-spacing:.08em; color:#f46623; text-transform:uppercase; margin-bottom:{14 if v else 22}px; }}
.dicho .fr {{ position:absolute; left:{36 if v else 32}px; right:{36 if v else 32}px; top:{78 if v else 94}px; font-size:{F['f_txt']}px; line-height:1.36; color:#e6edf3; opacity:0; }}
.dicho .fr.ch {{ font-size:{F['f_txt2']}px; }}
.win {{ position:absolute; inset:0; background:#161b22; border:1px solid #2a313c; border-radius:16px; overflow:hidden; box-shadow:0 18px 60px rgba(0,0,0,.45); }}
.win .bar {{ height:52px; background:#1c2330; border-bottom:1px solid #2a313c; display:flex; align-items:center; padding:0 18px; gap:9px; }}
.win .bar i {{ width:13px; height:13px; border-radius:50%; background:#3b4454; display:block; }}
.win .bar .nm {{ margin-left:14px; font:500 24px 'JetBrains Mono',monospace; color:#9aa5b1; }}
.win .vp {{ position:absolute; left:0; right:0; top:53px; bottom:0; overflow:hidden; }}
.cod {{ position:absolute; left:0; right:0; top:14px; font:400 {F['f_cod']}px/{F['lh_cod']}px 'JetBrains Mono',monospace; white-space:pre; }}
.cod .ln {{ position:relative; height:{F['lh_cod']}px; }}
.cod .no {{ position:absolute; left:0; width:{40 if v else 54}px; text-align:right; color:#7d8896; }}
.cod .tx {{ position:absolute; left:{54 if v else 74}px; top:0; opacity:0; }}
.cod .hl {{ position:absolute; left:0; right:0; top:0; bottom:0; background:rgba(244,102,35,.16); border-left:4px solid #f46623; opacity:0; }}
.ter {{ position:absolute; left:24px; right:24px; top:14px; font:400 {F['f_ter']}px/{F['lh_ter']}px 'JetBrains Mono',monospace; white-space:pre-wrap; word-break:break-all; color:#c9d1d9; }}
.ter .r {{ opacity:0; min-height:{F['lh_ter']}px; }}
.ter .pr {{ color:#7ee787; font-weight:700; }}
.ter .cm {{ color:#f0f6fc; font-weight:700; display:inline-block; }}
.kw {{ color:#ff7b72; }} .st {{ color:#a5d6ff; }} .co {{ color:#8b949e; font-style:italic; }} .nu {{ color:#79c0ff; }}
.ty {{ color:#ffa657; }} .ma {{ color:#d2a8ff; }} .fn {{ color:#d2a8ff; }} .at {{ color:#7ee787; }}
.ok {{ color:#7ee787; }} .av {{ color:#e3b341; }} .er {{ color:#ff7b72; }} .az {{ color:#79c0ff; }} .b {{ font-weight:700; }}
.h2 {{ font-weight:700; font-size:{F['f_h2']}px; letter-spacing:-.02em; line-height:1.12; }}
.nodo {{ position:absolute; left:0; right:0; opacity:0; }}
.nodo .ci {{ position:absolute; left:0; top:0; width:{64 if not v else 72}px; height:{64 if not v else 72}px; border-radius:50%; border:3px solid #f46623; color:#f46623;
  font:700 {28 if not v else 32}px/{58 if not v else 66}px 'JetBrains Mono',monospace; text-align:center; background:#0d1117; }}
.nodo .ro {{ position:absolute; left:{96 if not v else 108}px; top:-4px; font-weight:700; font-size:{F['f_nodo']}px; letter-spacing:-.01em; }}
.nodo .de {{ position:absolute; left:{96 if not v else 108}px; top:{F['f_nodo'] + 10}px; right:0; font-size:{F['f_det']}px; line-height:1.3; color:#9aa5b1; }}
.hilo {{ position:absolute; left:{31 if not v else 35}px; width:3px; background:#2a313c; transform-origin:top; }}
.marca {{ position:absolute; border:4px solid #f46623; border-radius:10px; box-shadow:0 0 0 6px rgba(244,102,35,.22); opacity:0; }}
.marca b {{ position:absolute; left:-4px; top:-46px; background:#f46623; color:#0d1117; font:700 22px/38px 'Inter',sans-serif; padding:0 14px; border-radius:8px; white-space:nowrap; }}
.marca.ab b {{ top:auto; bottom:-46px; }}
"""


def cabecera_css(F):
    x, y, w, h = F["cab"]
    v = F["W"] < F["H"]
    return f"""
#root {{ position:absolute; inset:0; font-family:'Inter',sans-serif; color:#e6edf3; }}
.cab {{ position:absolute; left:{x}px; top:{y}px; width:{w}px; height:{h}px; display:flex; align-items:center; box-sizing:border-box;
  padding:0 {56 if not v else 8}px; gap:18px; {'background:#10151c; border-bottom:1px solid #2a313c;' if not v else ''} }}
.cab img {{ height:{30 if not v else 40}px; }}
.cab .cu {{ font:700 {24 if not v else 30}px 'Inter',sans-serif; letter-spacing:-.01em; }}
.cab .cu em {{ font-style:normal; color:#f46623; }}
.cab .ca {{ margin-left:auto; font:500 {22 if not v else 26}px 'JetBrains Mono',monospace; color:#9aa5b1; text-align:right; }}
.cab .ca b {{ color:#e6edf3; font-weight:700; }}
.av {{ position:absolute; left:{0 if not v else 40}px; top:{76 if not v else 1676}px; width:{1920 if not v else 1000}px; height:{4 if not v else 6}px; background:#1c2330; border-radius:3px; overflow:hidden; }}
.av i {{ display:block; width:100%; height:100%; background:#f46623; transform-origin:left center; }}
"""


# ─────────────────────────── escenas ───────────────────────────
class Escena:
    """Acumula el HTML y las líneas de timeline de una escena."""

    def __init__(self, eid, F, e, cap):
        self.id, self.F, self.e, self.cap = eid, F, e, cap
        self.html, self.tl = [], []

    def a(self, t, linea):
        self.tl.append((t, linea))

    def aparece(self, sel, t, d=0.3, x=0, y=0):
        desde = {"opacity": 0}
        hasta = {"opacity": 1, "duration": d, "ease": "power2.out"}
        if x:
            desde["x"], hasta["x"] = x, 0
        if y:
            desde["y"], hasta["y"] = y, 0
        self.a(t, f'tl.fromTo("{sel}", {json.dumps(desde)}, {json.dumps(hasta)}, {t:.3f});')


def planear(e):
    """Acción en pantalla de cada paso de una escena y cuánto tarda como mínimo. Independiente del formato."""
    tipo = e["tipo"]
    if tipo == "codigo":
        if "archivo" in e:
            todas = lineas_archivo(e["archivo"])
            lang = e.get("lang") or e["archivo"].rsplit(".", 1)[1]
            a, b = 0, len(todas) - 1
            if e.get("frag"):
                fr = e["frag"]
                a = next(i for i, l in enumerate(todas) if fr[0] in l)
                if fr[1] == "^}":
                    cierres = [i for i in range(a, len(todas)) if todas[i] == "}"]
                    b = cierres[(fr[2] if len(fr) > 2 else 1) - 1]
                else:
                    b = next(i for i in range(a, len(todas)) if fr[1] in todas[i])
                b += e.get("extra", 0)
            e["_lin"], e["_n0"], e["_lang"] = todas[a:b + 1], a + 1, lang
            e["_nombre"] = e["archivo"].split("/", 1)[1]
        else:
            e["_lin"], e["_n0"], e["_lang"], e["_nombre"] = e["texto"].split("\n"), 1, e["lang"], e["nombre"]
        L = e["_lin"]
        largo = max(len(l) for l in L)
        assert largo <= 58, f"línea de {largo} columnas en {e.get('archivo', e.get('nombre'))}"
        cur = 0

        def busca(sub, desde=0):
            for i in range(desde, len(L)):
                if sub in L[i]:
                    return i
            raise SystemExit(f"No encuentro «{sub}» en {e.get('archivo', e.get('nombre'))} desde la línea {desde}")

        for p in e["pasos"]:
            p["_esc"] = p["_ver"] = None
            if p.get("todo") or p.get("vertodo") or "hasta" in p or "ver" in p:
                clave = p.get("hasta", p.get("ver"))
                fin = len(L) - 1 if (p.get("todo") or p.get("vertodo")) else min(len(L) - 1, busca(clave, cur) + p.get("mas", 0))
                if fin >= cur:
                    p["_esc" if (p.get("todo") or "hasta" in p) else "_ver"] = (cur, fin)
                    cur = fin + 1
            p["_res"] = None
            if p.get("resalta"):
                r = p["resalta"]
                if isinstance(r, str):
                    i = busca(r)
                    p["_res"] = (i, i)
                else:
                    i = busca(r[0])
                    p["_res"] = (i, busca(r[1], i))
                assert p["_res"][1] < cur, f"resalta «{r}» algo que aún no se ve ({e.get('archivo')})"
            car = sum(len(L[i].strip()) for i in range(p["_esc"][0], p["_esc"][1] + 1)) if p["_esc"] else 0
            p["_car"] = car
            p["_min"] = car / 42 + 1.3 if car else 0
        assert cur == len(L), f"quedaron {len(L) - cur} líneas sin mostrar en {e.get('archivo', e.get('nombre'))}"
    elif tipo == "terminal":
        for p in e["pasos"]:
            p["_min"] = 0
            if "cmd" in p:
                p["_sal"] = salida(p)
                paso = 0.22 if p.get("lento") else 0.07
                p["_ritmo"] = paso
                p["_min"] = 0.4 + len(p["cmd"]) / 24 + 0.45 + len(p["_sal"]) * paso + 1.0
    else:
        for p in e["pasos"]:
            p["_min"] = 0


def tiempos(cap):
    """Calcula inicio y duración de cada escena y paso (segundos). Devuelve la duración del capítulo."""
    t = 0.0
    completo = True
    for i, e in enumerate(cap["escenas"], 1):
        planear(e)
        e["_t0"] = t
        u = ENTRADA + (0.5 if e["tipo"] == "portada" else 0)
        for j, p in enumerate(e["pasos"], 1):
            if p["t"]:
                d, real = dur_voz(p["t"])
                completo &= real
                largo = max(d + AIRE, p["_min"])
            else:
                d, largo = 0, max(p.get("dur", 1.5), p["_min"])
            p["_id"], p["_ini"], p["_voz"], p["_dur"] = huella(p["t"]) if p["t"] else "", u, d, largo
            u += largo
        e["_dur"] = round(u + SALIDA, 3)
        t = round(t + e["_dur"], 3)
    cap["_dur"], cap["_completo"] = t, completo
    return t


def panel_dicho(E):
    """Panel con la frase que se está oyendo (subtítulo de lectura)."""
    F, e = E.F, E.e
    rotulo = {"portada": f"Capítulo {E.cap['n']}", "cierre": "Repaso", "terminal": "En la terminal", "navegador": "En el navegador",
              "flujo": "La idea", "barras": "La medida", "frase": "Ojo"}.get(e["tipo"]) or e.get("_nombre", "")
    out = [f'<div class="dicho"><div class="et">{esc(rotulo)}</div>']
    for k, p in enumerate(e["pasos"]):
        if not p["t"]:
            continue
        sub = partes(p["t"])[0]
        ch = " ch" if len(sub) > F["largo_txt"] else ""
        out.append(f'<div class="fr{ch}" id="{E.id}-f{k}">{esc(sub)}</div>')
        ini, fin = p["_ini"], p["_ini"] + p["_dur"]
        E.a(ini, f'tl.fromTo("#{E.id}-f{k}", {{opacity:0, y:10}}, {{opacity:1, y:0, duration:0.28, ease:"power2.out"}}, {ini:.3f});')
        if k < len(e["pasos"]) - 1:
            E.a(fin, f'tl.to("#{E.id}-f{k}", {{opacity:0, duration:0.16, ease:"power2.in"}}, {fin - 0.18:.3f});')
    out.append("</div>")
    return "".join(out)


def ventana(nombre, dentro):
    return f'<div class="win"><div class="bar"><i></i><i></i><i></i><span class="nm">{esc(nombre)}</span></div><div class="vp">{dentro}</div></div>'


def esc_codigo(E):
    F, e, L = E.F, E.e, E.e["_lin"]
    lh = F["lh_cod"]
    cap_lineas = (F["esc"][3] - 53 - 28) // lh
    hl = LENG[e["_lang"]]
    estado = {}
    filas = []
    for i, l in enumerate(L):
        filas.append(f'<div class="ln"><div class="hl" id="{E.id}-h{i}"></div><span class="no">{e["_n0"] + i}</span>'
                     f'<span class="tx" id="{E.id}-t{i}">{hl(l, estado) or " "}</span></div>')
    E.html.append(f'<div class="esc">{ventana(e["_nombre"], f"""<div class="cod" id="{E.id}-cod">{"".join(filas)}</div>""")}</div>')
    arriba = 0
    for p in e["pasos"]:
        ini = p["_ini"]
        rango = p["_esc"] or p["_ver"] or p["_res"]
        if rango:   # desplaza para que se vea lo que toca
            a, b = rango
            nuevo = arriba
            if b >= arriba + cap_lineas - 1:
                nuevo = b - cap_lineas + 2
            if a < nuevo:
                nuevo = a
            if p["_res"] and p["_res"][0] < nuevo:
                nuevo = p["_res"][0]
            nuevo = max(0, min(nuevo, max(0, len(L) - cap_lineas + 1)))
            if nuevo != arriba:
                E.a(ini, f'tl.to("#{E.id}-cod", {{y:{-nuevo * lh}, duration:0.5, ease:"power2.inOut"}}, {ini:.3f});')
                arriba = nuevo
        if p["_ver"]:
            a, b = p["_ver"]
            for i in range(a, b + 1):
                E.a(ini, f'tl.to("#{E.id}-t{i}", {{opacity:1, duration:0.3, ease:"power2.out"}}, {ini + 0.1 + 0.025 * (i - a):.3f});')
        if p["_esc"]:
            a, b = p["_esc"]
            disponible = max(1.0, p["_dur"] - 1.1)
            cps = min(42, max(18, p["_car"] / disponible))
            t = ini + 0.45
            for i in range(a, b + 1):
                n = len(L[i].strip())
                if n == 0:
                    E.a(t, f'tl.to("#{E.id}-t{i}", {{opacity:1, duration:0.01}}, {t:.3f});')
                    continue
                sangria = len(L[i]) - len(L[i].lstrip())
                pct0 = 100 - 100 * sangria / len(L[i])
                d = n / cps
                E.a(t, f'tl.to("#{E.id}-t{i}", {{opacity:1, duration:0.01}}, {t:.3f});')
                E.a(t, f'tl.fromTo("#{E.id}-t{i}", {{clipPath:"inset(0% {pct0:.2f}% 0% 0%)"}}, {{clipPath:"inset(0% 0% 0% 0%)", duration:{d:.3f}, ease:"steps({n})"}}, {t:.3f});')
                t += d + 0.05
        if p["_res"]:
            a, b = p["_res"]
            t1 = ini + (0.5 if not p["_esc"] else min(p["_dur"] - 1.0, 0.45 + p["_car"] / 20))
            t2 = ini + p["_dur"] - 0.1
            for i in range(a, b + 1):
                E.a(t1, f'tl.fromTo("#{E.id}-h{i}", {{opacity:0}}, {{opacity:1, duration:0.25}}, {t1:.3f});')
                E.a(t2, f'tl.to("#{E.id}-h{i}", {{opacity:0, duration:0.25}}, {t2:.3f});')


def esc_terminal(E):
    F, e = E.F, E.e
    lh, cols = F["lh_ter"], F["cols"]
    cap_filas = (F["esc"][3] - 53 - 28) // lh
    filas, n, usadas, arriba = [], 0, 0, 0
    for p in e["pasos"]:
        if "cmd" not in p:
            continue
        ini = p["_ini"]
        alto_cmd = math.ceil((len(p["cmd"]) + 2) / cols)
        altos = [max(1, math.ceil(len(l) / cols)) for l in p["_sal"]]
        bloque = alto_cmd + sum(altos)
        if usadas - arriba + bloque > cap_filas:   # no cabe: sube hasta dejar el comando arriba (o lo que haga falta)
            arriba = usadas if bloque <= cap_filas else usadas + bloque - cap_filas
            E.a(ini, f'tl.to("#{E.id}-ter", {{y:{-arriba * lh}, duration:0.45, ease:"power2.inOut"}}, {ini:.3f});')
        t = ini + 0.4
        d = len(p["cmd"]) / 24
        filas.append(f'<div class="r" id="{E.id}-r{n}"><span class="pr">$ </span><span class="cm" id="{E.id}-c{n}">{esc(p["cmd"])}</span></div>')
        E.a(t, f'tl.to("#{E.id}-r{n}", {{opacity:1, duration:0.01}}, {t - 0.15:.3f});')
        E.a(t, f'tl.fromTo("#{E.id}-c{n}", {{clipPath:"inset(0% 100% 0% 0%)"}}, {{clipPath:"inset(0% 0% 0% 0%)", duration:{d:.3f}, ease:"steps({len(p["cmd"])})"}}, {t:.3f});')
        n += 1
        t += d + 0.45
        for l in p["_sal"]:
            filas.append(f'<div class="r" id="{E.id}-r{n}">{color_terminal(l) or " "}</div>')
            E.a(t, f'tl.to("#{E.id}-r{n}", {{opacity:1, duration:0.01}}, {t:.3f});')
            n += 1
            t += p["_ritmo"]
        usadas += bloque
    E.html.append(f'<div class="esc">{ventana(e.get("titulo", "terminal"), f"""<div class="ter" id="{E.id}-ter">{"".join(filas)}</div>""")}</div>')


def esc_flujo(E):
    F, e = E.F, E.e
    v = F["W"] < F["H"]
    eh = F["esc"][3]
    n = len(e["nodos"])
    y0 = 150 if not v else 190
    paso_y = min((eh - y0 - 40) / n, 190 if not v else 215)
    ci = 64 if not v else 72
    out = [f'<div class="esc"><div class="h2" id="{E.id}-h2">{esc(e["titulo"])}</div>']
    E.aparece(f"#{E.id}-h2", 0.1, 0.4, y=14)
    for k, (ro, de) in enumerate(e["nodos"]):
        y = y0 + k * paso_y
        if k < n - 1 and e.get("flechas"):
            out.append(f'<div class="hilo" id="{E.id}-hi{k}" style="top:{y + ci:.0f}px; height:{paso_y - ci:.0f}px"></div>')
        out.append(f'<div class="nodo" id="{E.id}-n{k}" style="top:{y:.0f}px; height:{paso_y - 20:.0f}px"><div class="ci">{k + 1}</div>'
                   f'<div class="ro">{esc(ro)}</div><div class="de">{esc(de)}</div></div>')
    out.append("</div>")
    E.html.append("".join(out))
    visto = set()
    for p in e["pasos"]:
        if "nodo" in p and p["nodo"] not in visto:
            k = p["nodo"]
            visto.add(k)
            t = p["_ini"] + 0.25
            if k > 0 and e.get("flechas"):
                E.a(t, f'tl.fromTo("#{E.id}-hi{k - 1}", {{scaleY:0}}, {{scaleY:1, duration:0.4, ease:"power2.out"}}, {t - 0.2:.3f});')
            E.aparece(f"#{E.id}-n{k}", t, 0.4, x=-24)


def esc_barras(E):
    F, e = E.F, E.e
    v = F["W"] < F["H"]
    ew = F["esc"][2]
    tope = max(b[1] for b in e["barras"])
    out = [f'<div class="esc"><div class="h2" id="{E.id}-h2">{esc(e["titulo"])}</div>']
    E.aparece(f"#{E.id}-h2", 0.1, 0.4, y=14)
    y0, salto = (190, 230) if not v else (240, 270)
    ancho = ew - 220
    for k, (ro, val, txt) in enumerate(e["barras"]):
        y = y0 + k * salto
        w = ancho * val / tope
        col = "#3b4454" if k == 0 else "#f46623"
        out.append(f'<div id="{E.id}-b{k}" style="position:absolute; left:0; top:{y}px; width:{ew}px; height:{salto - 40}px; opacity:0">'
                   f'<div style="font-weight:700; font-size:{F["f_nodo"]}px">{esc(ro)}</div>'
                   f'<div id="{E.id}-bf{k}" style="position:absolute; left:0; top:{F["f_nodo"] + 26}px; width:{w:.0f}px; height:64px; background:{col}; border-radius:10px; transform-origin:left center"></div>'
                   f'<div id="{E.id}-bv{k}" style="position:absolute; left:{w + 22:.0f}px; top:{F["f_nodo"] + 30}px; font:700 46px/56px \'JetBrains Mono\',monospace; opacity:0">{esc(txt)}</div></div>')
    out.append("</div>")
    E.html.append("".join(out))
    for p in e["pasos"]:
        if "barra" in p:
            k, t = p["barra"], p["_ini"] + 0.25
            E.aparece(f"#{E.id}-b{k}", t, 0.3)
            E.a(t, f'tl.fromTo("#{E.id}-bf{k}", {{scaleX:0}}, {{scaleX:1, duration:{0.5 + 1.1 * e["barras"][k][1] / tope:.2f}, ease:"power2.out"}}, {t:.3f});')
            E.a(t, f'tl.to("#{E.id}-bv{k}", {{opacity:1, duration:0.3}}, {t + 0.5 + 1.1 * e["barras"][k][1] / tope:.3f});')


def esc_navegador(E, fmt, proyecto):
    F, e = E.F, E.e
    M = json.loads((BASE / "capturas/marcas.json").read_text())[f'{e["marcas"]}-{fmt}']
    shutil.copy(BASE / "capturas" / M["img"], proyecto / "assets/img" / M["img"])
    ew, eh = F["esc"][2], F["esc"][3]
    w = ew - 2
    h = w * M["alto"] / M["ancho"]
    if h > eh - 55:
        h = eh - 55
        w = h * M["ancho"] / M["alto"]
    alto_win = h + 55
    arriba = (eh - alto_win) / 2
    marcas = []
    for k, (x, y, mw, mh, etq) in enumerate(M["marcas"]):
        abajo = " ab" if y * h < 60 else ""
        marcas.append(f'<div class="marca{abajo}" id="{E.id}-m{k}" style="left:{x * w - 8:.0f}px; top:{y * h - 8:.0f}px; width:{mw * w + 8:.0f}px; height:{mh * h + 8:.0f}px"><b>{esc(etq)}</b></div>')
    dentro = (f'<img src="assets/img/{M["img"]}" style="position:absolute; left:0; top:0; width:{w:.0f}px; height:{h:.0f}px">' + "".join(marcas))
    E.html.append(f'<div class="esc"><div id="{E.id}-nav" style="position:absolute; left:{(ew - w) / 2:.0f}px; top:{arriba:.0f}px; width:{w + 2:.0f}px; height:{alto_win:.0f}px">'
                  f'{ventana(e["url"], dentro)}</div></div>')
    E.aparece(f"#{E.id}-nav", 0.05, 0.4, y=16)
    visto = set()
    for p in e["pasos"]:
        if "marca" in p and p["marca"] not in visto:
            visto.add(p["marca"])
            t = p["_ini"] + 0.35
            E.a(t, f'tl.fromTo("#{E.id}-m{p["marca"]}", {{opacity:0, scale:1.06}}, {{opacity:1, scale:1, duration:0.35, ease:"power2.out"}}, {t:.3f});')


def esc_portada(E):
    F, e, cap = E.F, E.e, E.cap
    v = F["W"] < F["H"]
    eh = F["esc"][3]
    y = eh * (0.24 if not v else 0.2)
    E.html.append(
        f'<div class="esc"><div id="{E.id}-k" style="position:absolute; left:0; top:{y:.0f}px; font:700 {30 if not v else 36}px \'JetBrains Mono\',monospace; letter-spacing:.14em; color:#f46623">CAPÍTULO {cap["n"]} DE 8</div>'
        f'<div id="{E.id}-ti" style="position:absolute; left:0; right:40px; top:{y + 70:.0f}px; font-weight:900; font-size:{F["f_tit"]}px; line-height:1.03; letter-spacing:-.035em">{esc(cap["titulo"])}</div>'
        f'<div id="{E.id}-li" style="position:absolute; left:0; bottom:{eh * 0.3:.0f}px; width:220px; height:8px; background:#f46623; border-radius:4px; transform-origin:left center"></div>'
        f'<div id="{E.id}-su" style="position:absolute; left:0; right:40px; bottom:{eh * 0.3 - 80:.0f}px; font-size:{36 if not v else 42}px; color:#9aa5b1">{esc(e["sub"])}</div>'
        f'<div id="{E.id}-cu" style="position:absolute; left:0; bottom:20px; font:500 {24 if not v else 28}px \'JetBrains Mono\',monospace; color:#6b7684">Scraper en Rust · curso paso a paso</div></div>')
    # el título está desde el cuadro 0 (es la miniatura); lo demás entra enseguida
    E.a(0, f'tl.fromTo("#{E.id}-ti", {{y:18}}, {{y:0, duration:0.7, ease:"power3.out"}}, 0);')
    E.a(0, f'tl.fromTo("#{E.id}-li", {{scaleX:0}}, {{scaleX:1, duration:0.7, ease:"power3.out"}}, 0.25);')
    E.aparece(f"#{E.id}-su", 0.5, 0.5, y=12)
    E.aparece(f"#{E.id}-cu", 0.8, 0.5)


def esc_frase(E):
    F, e = E.F, E.e
    v = F["W"] < F["H"]
    E.html.append(f'<div class="esc"><div id="{E.id}-q" style="position:absolute; left:0; right:20px; top:{F["esc"][3] * 0.28:.0f}px; font-weight:900; font-size:{64 if not v else 68}px; line-height:1.12; letter-spacing:-.03em; border-left:10px solid #f46623; padding-left:36px">{e["frase"]}</div></div>')
    E.aparece(f"#{E.id}-q", 0.2, 0.6, y=20)


def esc_cierre(E):
    F, e, cap = E.F, E.e, E.cap
    v = F["W"] < F["H"]
    ew = F["esc"][2]
    out = [f'<div class="esc"><div class="h2" id="{E.id}-h2" style="font-size:{F["f_h2"] + 14}px">{esc(e["titulo"])}</div>']
    y = 130 if not v else 150
    salto = 84 if not v else 100
    for k, lo in enumerate(e["logros"]):
        out.append(f'<div id="{E.id}-l{k}" style="position:absolute; left:0; top:{y + k * salto}px; font-size:{F["f_nodo"] - 2}px; opacity:0">'
                   f'<span style="color:#7ee787; font-weight:900; margin-right:22px">✓</span>{esc(lo)}</div>')
    y2 = y + len(e["logros"]) * salto + (50 if not v else 70)
    alto_tarjeta = 170 if not v else 230
    out.append(f'<div id="{E.id}-re" style="position:absolute; left:0; top:{y2}px; width:{ew - 4}px; height:{alto_tarjeta}px; box-sizing:border-box; background:#161b22; border:1px solid #2a313c; border-left:8px solid #f46623; border-radius:14px; padding:{24 if not v else 30}px 30px; opacity:0">'
               f'<div style="font:700 22px \'JetBrains Mono\',monospace; letter-spacing:.1em; color:#f46623">TU RETO</div>'
               f'<div style="font-size:{F["f_det"] + 6}px; line-height:1.3; margin-top:12px">{esc(e["reto"])}</div></div>')
    if e.get("proximo"):
        out.append(f'<div id="{E.id}-px" style="position:absolute; left:0; top:{y2 + alto_tarjeta + 34}px; width:{ew - 4}px; opacity:0">'
                   f'<div style="font:700 22px \'JetBrains Mono\',monospace; letter-spacing:.1em; color:#9aa5b1">SIGUIENTE · CAPÍTULO {cap["n"] + 1}</div>'
                   f'<div style="font-weight:900; font-size:{F["f_h2"] + 6}px; letter-spacing:-.02em; margin-top:10px">{esc(e["proximo"])} <span style="color:#f46623">→</span></div></div>')
    else:
        out.append(f'<div id="{E.id}-px" style="position:absolute; left:0; top:{y2 + alto_tarjeta + 34}px; width:{ew - 4}px; opacity:0">'
                   f'<div style="font:700 22px \'JetBrains Mono\',monospace; letter-spacing:.1em; color:#9aa5b1">EL CÓDIGO</div>'
                   f'<div style="font-weight:900; font-size:{F["f_h2"]}px; letter-spacing:-.02em; margin-top:10px">Un capítulo por carpeta, en el repositorio</div></div>')
    out.append("</div>")
    E.html.append("".join(out))
    P = e["pasos"]
    E.aparece(f"#{E.id}-h2", 0.1, 0.4, y=14)
    for k in range(len(e["logros"])):
        E.aparece(f"#{E.id}-l{k}", P[0]["_ini"] + 0.5 + k * min(1.4, (P[0]["_dur"] - 1) / len(e["logros"])), 0.4, x=-20)
    E.aparece(f"#{E.id}-re", P[1]["_ini"] + 0.3, 0.45, y=18)
    E.aparece(f"#{E.id}-px", P[2]["_ini"] + 0.3, 0.45, y=18)


def armar_escena(cap, i, e, fmt, proyecto):
    F = FORMATOS[fmt]
    eid = f"e{i:02d}"
    E = Escena(eid, F, e, cap)
    {"codigo": esc_codigo, "terminal": esc_terminal, "flujo": esc_flujo, "barras": esc_barras, "portada": esc_portada,
     "frase": esc_frase, "cierre": esc_cierre}.get(e["tipo"], lambda E: esc_navegador(E, fmt, proyecto))(E)
    E.html.append(panel_dicho(E))
    lineas = "\n      ".join(l for _, l in sorted(E.tl, key=lambda x: x[0]))
    return f"""<template>
  <style>{css(F, e)}</style>
  <div id="root" data-composition-id="{eid}" data-width="{F['W']}" data-height="{F['H']}">
    {''.join(E.html)}
  </div>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});
      {lineas}
      tl.set({{}}, {{}}, {e['_dur']:.3f});
      window.__timelines["{eid}"] = tl;
    }})();
  </script>
</template>
"""


def armar_cabecera(cap, fmt):
    F = FORMATOS[fmt]
    v = fmt == "v"
    titulo = f'Cap. {cap["n"]}/8 · <b>{esc(cap["titulo"])}</b>' if v else f'Capítulo {cap["n"]} de 8 · <b>{esc(cap["titulo"])}</b>'
    return f"""<template>
  <style>{cabecera_css(F)}</style>
  <div id="root" data-composition-id="cabecera" data-width="{F['W']}" data-height="{F['H']}">
    <div class="cab"><img src="assets/img/logo.svg" alt=""><span class="cu">Scraper en <em>Rust</em></span><span class="ca">{titulo}</span></div>
    <div class="av"><i id="cab-av"></i></div>
  </div>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});
      tl.fromTo("#cab-av", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {cap['_dur']:.3f}, ease: "none" }}, 0);
      window.__timelines["cabecera"] = tl;
    }})();
  </script>
</template>
"""


def armar_indice(cap, fmt):
    F = FORMATOS[fmt]
    W, H, D = F["W"], F["H"], cap["_dur"]
    hosts = []
    for i, e in enumerate(cap["escenas"], 1):
        hosts.append(f'      <div id="e{i:02d}" data-composition-id="e{i:02d}" data-composition-src="compositions/e{i:02d}.html" data-start="{e["_t0"]:.3f}" '
                     f'data-duration="{e["_dur"]:.3f}" data-track-index="1" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:1"></div>')
    return f"""<!doctype html>
<html lang="es">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <title>Scraper en Rust · Capítulo {cap['n']}: {esc(cap['titulo'])}</title>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: #0d1117; }}
      #root {{ position: relative; width: {W}px; height: {H}px; background: #0d1117; }}
      #fondo {{ position: absolute; inset: 0; background: #0d1117; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{D:.3f}" data-width="{W}" data-height="{H}">
      <div id="fondo"></div>
{chr(10).join(hosts)}
      <div id="cabecera" data-composition-id="cabecera" data-composition-src="compositions/cabecera.html" data-start="0" data-duration="{D:.3f}" data-track-index="2" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:5"></div>
      <audio id="mezcla" class="clip" src="assets/audio/mezcla.wav" data-start="0" data-duration="{D:.3f}" data-track-index="3" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      tl.set({{}}, {{}}, {D:.3f});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""


# ─────────────────────────── audio ───────────────────────────
def mezclar(cap):
    """Voz (cada frase en su segundo) + cama de ruido rosa (nunca silencio digital) + música baja → audio/cap<N>.wav."""
    destino = BASE / "audio" / f"cap{cap['n']}.wav"
    destino.parent.mkdir(exist_ok=True)
    D = cap["_dur"]
    frases = [(e["_t0"] + p["_ini"] + 0.12, FRASES / f"{p['_id']}.wav")
              for e in cap["escenas"] for p in e["pasos"] if p["t"]]
    sello_txt = json.dumps([[round(t, 3), w.name, w.stat().st_mtime_ns] for t, w in frases] + [D, TEMPO, str(MUSICA)])
    sello = destino.with_suffix(".json")
    if destino.exists() and sello.exists() and sello.read_text() == sello_txt:
        return destino
    # 1) bus de voz
    args, filtros = [FF, "-hide_banner", "-loglevel", "error", "-y"], []
    for k, (t, w) in enumerate(frases):
        args += ["-i", str(w)]
        filtros.append(f"[{k}:a]atempo={TEMPO},aresample=44100,afade=t=in:d=0.012,areverse,afade=t=in:d=0.02,areverse,adelay={int(t * 1000)}:all=1[v{k}]")
    filtros.append("".join(f"[v{k}]" for k in range(len(frases))) + f"amix=inputs={len(frases)}:normalize=0:dropout_transition=0,apad=whole_dur={D:.3f}[voz]")
    bus = destino.with_name(f"cap{cap['n']}-voz.wav")
    guion_f = destino.with_name(f"cap{cap['n']}-filtro.txt")
    guion_f.write_text(";\n".join(filtros))
    subprocess.run(args + ["-/filter_complex", str(guion_f), "-map", "[voz]", "-ar", "44100", "-ac", "1", str(bus)], check=True)
    # 2) medir la voz y normalizar a −16 LUFS (dos pasadas, lineal)
    r = subprocess.run([FF, "-hide_banner", "-i", str(bus), "-af", "loudnorm=I=-16:TP=-2:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    ini = r.stderr.rindex("{")
    m = json.loads(r.stderr[ini:r.stderr.index("}", ini) + 1])
    norma = (f"loudnorm=I=-16:TP=-2:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
             f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    # 3) mezcla final
    fc = (f"[0:a]{norma},aresample=44100[v];"
          f"[1:a]aresample=44100,volume=0.085,afade=t=in:d=1.5,afade=t=out:st={D - 3:.3f}:d=2.6[m];"
          f"anoisesrc=color=pink:amplitude=0.0016:sample_rate=44100:duration={D:.3f}[r];"
          f"[v][m][r]amix=inputs=3:normalize=0:dropout_transition=0,alimiter=limit=0.8:level=0,atrim=0:{D:.3f}[o]")
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-i", str(bus), "-stream_loop", "-1", "-i", str(MUSICA),
                    "-filter_complex", fc, "-map", "[o]", "-ar", "44100", "-ac", "1", "-t", f"{D:.3f}", str(destino)], check=True)
    bus.unlink()
    guion_f.unlink()
    sello.write_text(sello_txt)
    return destino


def vtt(cap):
    def h(t):
        return f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{t % 60:06.3f}"
    out = ["WEBVTT", ""]
    for e in cap["escenas"]:
        for p in e["pasos"]:
            if p["t"]:
                a = e["_t0"] + p["_ini"] + 0.12
                out += [f"{h(a)} --> {h(a + p['_voz'])}", partes(p["t"])[0], ""]
    (BASE / "renders").mkdir(exist_ok=True)
    (BASE / "renders" / f"cap{cap['n']}.vtt").write_text("\n".join(out))


def armar(cap, fmt):
    proyecto = BASE / "video" / f"cap{cap['n']}-{fmt}"
    shutil.rmtree(proyecto, ignore_errors=True)
    for d in ("compositions", "assets/img", "assets/audio"):
        (proyecto / d).mkdir(parents=True)
    shutil.copy(LOGO, proyecto / "assets/img/logo.svg")
    for i, e in enumerate(cap["escenas"], 1):
        (proyecto / "compositions" / f"e{i:02d}.html").write_text(armar_escena(cap, i, e, fmt, proyecto))
    (proyecto / "compositions/cabecera.html").write_text(armar_cabecera(cap, fmt))
    (proyecto / "index.html").write_text(armar_indice(cap, fmt))
    (proyecto / "hyperframes.json").write_text(json.dumps({"skill": "hyperframes"}))
    if cap["_completo"]:
        os.link(mezclar(cap), proyecto / "assets/audio/mezcla.wav")
    return proyecto


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    caps = [c for c in guion.CAPS if not args or str(c["n"]) in args]
    fmts = [f for f in ("h", "v") if f in args] or ["h", "v"]
    total = 0
    for c in guion.CAPS:
        d = tiempos(c)
        total += d
        voz = sum(p["_voz"] for e in c["escenas"] for p in e["pasos"])
        print(f"cap {c['n']}: {int(d // 60)}:{d % 60:04.1f}  (voz {voz:5.1f} s{'' if c['_completo'] else ', ESTIMADA'})  {c['titulo']}")
    print(f"total: {int(total // 60)}:{total % 60:04.1f}")
    if "--tiempos" in sys.argv:
        return
    for c in caps:
        if c["_completo"]:
            vtt(c)
        for f in fmts:
            print("armado", armar(c, f).relative_to(BASE), "" if c["_completo"] else "(sin audio: falta voz)")


if __name__ == "__main__":
    main()
