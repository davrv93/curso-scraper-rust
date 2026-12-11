# Scraper en Rust · curso paso a paso

Ocho capítulos cortos para construir, desde un proyecto vacío, un recolector de datos web en Rust:
pide páginas, extrae datos con selectores CSS, recorre la paginación, reintenta, va en paralelo con límite,
guarda en CSV o JSON y respeta `robots.txt`.

El sitio de práctica es [books.toscrape.com](https://books.toscrape.com/), una librería de demostración hecha para aprender scraping.

## Los videos

**Para verlos en el navegador: <https://davrv93.github.io/curso-scraper-rust/>** (GitHub no reproduce los MP4 desde la lista de archivos; ahí solo se descargan).

Ocho capítulos, 40 minutos en total. Cada uno está en dos formatos, dentro de [`videos/`](videos):

| Formato | Para | Medida |
|---|---|---|
| [`videos/escritorio/`](videos/escritorio) | ver en la computadora, con el código al lado | 1920×1080 |
| [`videos/whatsapp/`](videos/whatsapp) | enviar por WhatsApp o ver en el celular (8 a 12 MB cada uno) | 1080×1920 |

| # | Capítulo | Dura | Video | Código |
|---|---|---|---|---|
| 1 | El plan y el proyecto | 4:55 | [escritorio](videos/escritorio/01-el-plan-y-el-proyecto.mp4) · [WhatsApp](videos/whatsapp/01-el-plan-y-el-proyecto.mp4) | [`codigo/cap1-proyecto`](codigo/cap1-proyecto) |
| 2 | La primera petición | 4:44 | [escritorio](videos/escritorio/02-la-primera-peticion.mp4) · [WhatsApp](videos/whatsapp/02-la-primera-peticion.mp4) | [`codigo/cap2-primera-peticion`](codigo/cap2-primera-peticion) |
| 3 | Del HTML a los datos | 5:05 | [escritorio](videos/escritorio/03-del-html-a-los-datos.mp4) · [WhatsApp](videos/whatsapp/03-del-html-a-los-datos.mp4) | [`codigo/cap3-selectores`](codigo/cap3-selectores) |
| 4 | Datos con forma | 5:58 | [escritorio](videos/escritorio/04-datos-con-forma.mp4) · [WhatsApp](videos/whatsapp/04-datos-con-forma.mp4) | [`codigo/cap4-datos-con-forma`](codigo/cap4-datos-con-forma) |
| 5 | Todas las páginas | 4:19 | [escritorio](videos/escritorio/05-todas-las-paginas.mp4) · [WhatsApp](videos/whatsapp/05-todas-las-paginas.mp4) | [`codigo/cap5-paginacion`](codigo/cap5-paginacion) |
| 6 | Más rápido, sin abusar | 4:58 | [escritorio](videos/escritorio/06-mas-rapido-sin-abusar.mp4) · [WhatsApp](videos/whatsapp/06-mas-rapido-sin-abusar.mp4) | [`codigo/cap6-concurrencia`](codigo/cap6-concurrencia) |
| 7 | Guardar y preguntar | 4:25 | [escritorio](videos/escritorio/07-guardar-y-preguntar.mp4) · [WhatsApp](videos/whatsapp/07-guardar-y-preguntar.mp4) | [`codigo/cap7-guardar-y-opciones`](codigo/cap7-guardar-y-opciones) |
| 8 | Listo para usar | 5:35 | [escritorio](videos/escritorio/08-listo-para-usar.mp4) · [WhatsApp](videos/whatsapp/08-listo-para-usar.mp4) | [`codigo/cap8-listo-para-usar`](codigo/cap8-listo-para-usar) |

Los subtítulos de cada capítulo están en [`subtitulos/`](subtitulos).

## Cómo usar el código

Necesitas Rust (se instala desde <https://rustup.rs>, en Windows, Mac o Linux). Cada carpeta es un proyecto completo:
el programa tal como queda al terminar ese capítulo.

```bash
cd codigo/cap8-listo-para-usar
cargo test                    # 5 pruebas, sin internet
cargo run -- --help           # opciones
cargo run -- --paginas 5 --salida libros.json
cargo build --release         # el ejecutable queda en target/release/recolector
```

## Cuatro reglas que el curso repite

1. **Permiso**: recolecta solo donde está permitido; si hay API oficial, úsala.
2. **robots.txt**: respeta lo que el sitio pide no recorrer.
3. **Pausa**: ve despacio; el servidor no es tuyo.
4. **Nombre**: identifícate, y no toques datos personales.

## Retos

1. Cambia el mensaje y vuelve a ejecutar `cargo run`.
2. Baja el `timeout` a un milisegundo y lee el error.
3. Imprime también el enlace de cada libro (`href`).
4. Agrega una prueba para un precio con coma de miles.
5. Haz que el recorrido se detenga después de 10 páginas.
6. Prueba con 2 y con 8 peticiones a la vez, y anota los tiempos.
7. Valida la extensión de `--salida` antes de recorrer.
8. Adapta el recolector a [quotes.toscrape.com](https://quotes.toscrape.com/): frase, autor y etiquetas.

## Cómo se hicieron los videos

Todo lo que se ve es real: el código es el de `codigo/` y las salidas de terminal son las de `salidas/`, capturadas al ejecutarlo.

- `tools/guion.py`: la narración y lo que pasa en pantalla, escena por escena.
- `tools/voz.py`: la narración con Gemini Flash Lite TTS.
- `tools/armar.py`: arma un proyecto HyperFrames por capítulo y por formato.
- `tools/render.sh`: renderiza y deja los MP4 en `renders/`; de ahí se copian a `videos/`.
- `tools/capturar.cjs`: las capturas del sitio de práctica.
