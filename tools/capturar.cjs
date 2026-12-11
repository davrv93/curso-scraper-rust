// Capturas reales de books.toscrape.com para las escenas «navegador» (horizontal y vertical) + cajas de lo que se señala.
// Uso: node tools/capturar.cjs   (necesita playwright-core; PW=/ruta/a/node_modules/playwright-core)
const { chromium } = require(process.env.PW || 'playwright-core');
const fs = require('fs');
const VISTAS = { h: { width: 1280, height: 860 }, v: { width: 900, height: 1010 } };
const TOMAS = [
  { id: 'inicio', url: 'https://books.toscrape.com/', hasta: '.alert-warning', marcas: [['form.form-horizontal', '1000 libros · 50 páginas'], ['.alert-warning', 'sitio de práctica: hecho para esto']] },
  { id: 'viajes', url: 'https://books.toscrape.com/catalogue/category/books/travel_2/index.html', marcas: [['article.product_pod', 'una tarjeta = un libro'], ['article.product_pod h3 a', 'clic derecho → Inspeccionar']] },
  { id: 'pie', url: 'https://books.toscrape.com/', alFinal: true, desde: 'li.next a', marcas: [['li.next a', 'enlace «next»']] },
];
(async () => {
  const nav = await chromium.launch();
  const salida = {};
  for (const [v, vista] of Object.entries(VISTAS)) {
    const ctx = await nav.newContext({ viewport: vista, deviceScaleFactor: 2 });
    const pag = await ctx.newPage();
    for (const t of TOMAS) {
      await pag.goto(t.url, { waitUntil: 'networkidle' });
      if (t.alFinal) await pag.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
      await pag.waitForTimeout(400);
      // recorte: solo la franja que se explica (y nada de portadas que no vienen al caso)
      let y0 = 0, y1 = vista.height;
      if (t.hasta) { const b = await pag.locator(t.hasta).first().boundingBox(); y1 = Math.round(b.y + b.height + 22); }
      if (t.desde) { const b = await pag.locator(t.desde).first().boundingBox(); y0 = Math.round(b.y - 250); y1 = Math.round(Math.min(vista.height, b.y + b.height + 40)); }
      const alto = y1 - y0;
      const marcas = [];
      for (const [sel, etq] of t.marcas) {
        const b = await pag.locator(sel).first().boundingBox();
        marcas.push([b.x / vista.width, (b.y - y0) / alto, b.width / vista.width, b.height / alto, etq]);
      }
      const nombre = `sitio-${t.id}${v === 'v' ? '-v' : ''}.png`;
      await pag.screenshot({ path: `capturas/${nombre}`, clip: { x: 0, y: y0, width: vista.width, height: alto } });
      salida[`${t.id}-${v}`] = { img: nombre, ancho: vista.width, alto, marcas };
    }
    await ctx.close();
  }
  fs.writeFileSync('capturas/marcas.json', JSON.stringify(salida, null, 1));
  await nav.close();
})();
