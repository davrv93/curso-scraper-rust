"""Guion del curso «Scraper en Rust» (8 capítulos).

Cada capítulo es una lista de escenas E(tipo, …, pasos=[P(texto, …)]).
Cada paso con texto es una frase de la narración; sus argumentos dicen qué pasa en pantalla mientras se oye.
En el texto, {lo que se lee|lo que se dice} separa el subtítulo de lo que se manda a la voz.

Tipos de escena y argumentos de sus pasos:
  portada   titulo, sub
  flujo     titulo, nodos=[(rótulo, detalle)], flechas=True|False      paso: nodo=i (aparece ese nodo)
  barras    titulo, barras=[(rótulo, valor, texto)]                    paso: barra=i
  navegador url, marcas="inicio|viajes|pie" (capturas/marcas.json)      paso: marca=i
  codigo    archivo="capN/…" + frag=(desde, hasta) | texto="…", lang   paso: hasta= (se escribe), ver= (aparece), mas=n,
                                                                             todo=True, vertodo=True, resalta=subcadena|(a, b)
  terminal  titulo                                                     paso: cmd=, sal=archivo|txt=texto, sel=función(líneas)
  frase     frase
  cierre    titulo, logros=[…], reto, proximo
"""


def P(t="", **kw):
    kw["t"] = t
    return kw


def E(tipo, pasos, **kw):
    kw["tipo"] = tipo
    kw["pasos"] = pasos
    return kw


def sin_compilar(ls):
    return [l for l in ls if not l.strip().startswith(("Compiling", "Downloaded", "Downloading", "Locking", "Updating"))]


def recorte(*idx):
    """Líneas elegidas; None deja una línea de «⋮» (se omitió salida real)."""
    def f(ls):
        return ["⋮" if i is None else ls[i] for i in idx]
    return f


C1 = "cap1-proyecto"
C2 = "cap2-primera-peticion"
C3 = "cap3-selectores"
C4 = "cap4-datos-con-forma"
C5 = "cap5-paginacion"
C6 = "cap6-concurrencia"
C7 = "cap7-guardar-y-opciones"
C8 = "cap8-listo-para-usar"

HTML_TARJETA = '''<article class="product_pod">
  <p class="star-rating Two"></p>
  <h3><a title="It's Only the Himalayas"
    href="../../../its-only-the-himalayas_981/index.html">
    It's Only the Himalayas</a></h3>
  <p class="price_color">£45.17</p>
  <p class="instock availability">In stock</p>
</article>'''

HTML_NEXT = '''<ul class="pager">
  <li class="current">Page 1 of 50</li>
  <li class="next">
    <a href="catalogue/page-2.html">next</a>
  </li>
</ul>'''

ROBOTS_EJEMPLO = '''# robots.txt de un sitio cualquiera
User-agent: *
Disallow: /privado/
Disallow: /carrito/'''

CAPS = []

# ───────────────────────────── Capítulo 1 ─────────────────────────────
CAPS.append(dict(n=1, titulo="El plan y el proyecto", carpeta=C1, escenas=[
    E("portada", sub="De cero a una herramienta que puedes usar", pasos=[
        P("Vas a construir un recolector de datos web con Rust, de cero a un programa que puedes usar de verdad."),
        P("Son ocho capítulos cortos, y en cada uno el programa aprende a hacer algo nuevo."),
    ]),
    E("flujo", titulo="Lo que hace un scraper", flechas=True,
      nodos=[("Pedir", "la página, como un navegador"), ("Leer", "el HTML que llega"),
             ("Extraer", "títulos, precios, enlaces"), ("Guardar", "en CSV o JSON")],
      pasos=[
        P("Un scraper hace cuatro cosas, siempre en el mismo orden. Primero pide una página web, igual que lo hace tu navegador.", nodo=0),
        P("Después lee el HTML que le llega, que es el texto con el que está armada la página.", nodo=1),
        P("Luego saca de ahí solamente lo que te interesa: títulos, precios, enlaces.", nodo=2),
        P("Y al final lo guarda en un archivo que puedes abrir en Excel o usar desde otro programa.", nodo=3),
    ]),
    E("navegador", url="books.toscrape.com", marcas="inicio", pasos=[
        P("Nuestra página de práctica es {books.toscrape.com|books punto toscrape punto com}: una librería de mentira, creada justamente para aprender esto.", marca=1),
        P("Tiene mil libros repartidos en cincuenta páginas, y nadie se molesta si la recorres.", marca=0),
    ]),
    E("navegador", url="books.toscrape.com/catalogue/category/books/travel_2", marcas="viajes", pasos=[
        P("De cada libro vamos a sacar el título, el precio, las estrellas y si hay stock.", marca=0),
    ]),
    E("flujo", titulo="Cuatro reglas antes de empezar", flechas=False,
      nodos=[("Permiso", "términos de uso; si hay API oficial, úsala"), ("robots.txt", "lo que el sitio pide no recorrer"),
             ("Pausa", "ve despacio: el servidor no es tuyo"), ("Nombre", "identifícate; nada de datos personales")],
      pasos=[
        P("Antes de escribir código, cuatro reglas que valen para cualquier sitio. La primera: recolecta solo donde está permitido. Lee los términos de uso y, si existe una API oficial, prefiérela.", nodo=0),
        P("La segunda: revisa el archivo {robots.txt|robots punto te equis te}, donde cada sitio dice qué partes no quiere que recorran los programas.", nodo=1),
        P("La tercera: ve despacio, con pausas entre peticiones, para no cargar un servidor que no es tuyo.", nodo=2),
        P("Y la cuarta: identifícate con un nombre claro, y no toques datos personales.", nodo=3),
    ]),
    E("flujo", titulo="¿Por qué Rust?", flechas=False,
      nodos=[("Un solo ejecutable", "se copia y funciona, sin instalar nada más"),
             ("El compilador avisa antes", "te hace decidir qué pasa cuando algo falla"),
             ("Rápido y liviano", "poca memoria, aun con miles de páginas")],
      pasos=[
        P("¿Y por qué hacerlo con Rust? Porque al final tienes un solo ejecutable, que copias a un servidor y funciona sin instalar nada más.", nodo=0),
        P("Porque el compilador te obliga a decidir qué pasa cuando algo falla, y en la web siempre falla algo.", nodo=1),
        P("Y porque es rápido y gasta poca memoria, incluso con miles de páginas.", nodo=2),
    ]),
    E("flujo", titulo="Lo que necesitas", flechas=False,
      nodos=[("Rust y cargo", "se instalan juntos, con rustup"), ("Un editor", "VS Code con la extensión rust-analyzer"),
             ("Una terminal", "la de Windows, Mac o Linux")],
      pasos=[
        P("Para seguir el curso necesitas tres cosas. Rust y cargo, que se instalan juntos con una herramienta llamada rustup.", nodo=0),
        P("Un editor de código. Te recomiendo Visual Studio Code con la extensión rust analyzer, que marca los errores mientras escribes.", nodo=1),
        P("Y una terminal. La que ya trae tu sistema sirve, sea Windows, Mac o Linux.", nodo=2),
    ]),
    E("terminal", titulo="terminal", pasos=[
        P("Manos a la obra. Abre una terminal y comprueba que tienes Rust instalado con estos dos comandos.", cmd="rustc --version", sal="cap1-versiones.txt", sel=recorte(0)),
        P("Si no aparece una versión, se instala en un par de minutos desde {rustup.rs|rustup punto erre ese}.", cmd="cargo --version", sal="cap1-versiones.txt", sel=recorte(1)),
        P("Cargo es la herramienta que acompaña a Rust: crea proyectos, baja librerías, compila y ejecuta. Crea el proyecto con cargo new, y entra a su carpeta.", cmd="cargo new recolector", sal="cap1-new.txt"),
        P("", dur=1.2, cmd="cd recolector", txt=""),
    ]),
    E("codigo", archivo=C1 + "/Cargo.toml", lang="toml", pasos=[
        P("Cargo creó dos archivos que importan. El primero es {Cargo.toml|Cargo punto tomel}, la ficha del proyecto: su nombre, su versión y la edición del lenguaje.", ver="edition"),
        P("Más abajo irán las librerías que usemos. Por ahora, ninguna.", vertodo=True, resalta="[dependencies]"),
    ]),
    E("codigo", archivo=C1 + "/src/main.rs", pasos=[
        P("El segundo es {main.rs|main punto erre ese}, dentro de la carpeta src. Aquí vive el programa, y todo empieza en la función main.", hasta="fn main"),
        P("Cámbialo para que salude con nuestro sitio. Con let guardas un valor con nombre.", hasta="let sitio"),
        P("Y println, con su signo de exclamación, lo imprime. Las llaves meten la variable dentro del texto.", todo=True),
    ]),
    E("terminal", titulo="terminal · recolector", pasos=[
        P("Ahora ejecuta cargo run. Cargo compila el proyecto y lo pone a correr, todo en un solo paso.", cmd="cargo run", sal="cap1-run.txt"),
        P("Fíjate en las tres primeras líneas. Compiling avisa que está compilando, Finished que terminó, y Running que ya lo está ejecutando. Lo que sigue es la salida de tu programa."),
        P("Ahí está tu primer programa en Rust. Todavía no visita nada, pero el proyecto ya está en pie."),
    ]),
    E("cierre", titulo="Capítulo 1, hecho",
      logros=["Qué hace un scraper, en cuatro pasos", "Las cuatro reglas para hacerlo bien", "Proyecto creado con cargo new"],
      reto="Cambia el mensaje y vuelve a ejecutar cargo run.",
      proximo="La primera petición a la web",
      pasos=[
        P("En este capítulo viste qué hace un scraper, las cuatro reglas para hacerlo bien, y creaste el proyecto."),
        P("Un reto pequeño antes de seguir: cambia el mensaje y ejecuta de nuevo, para que le pierdas el miedo al compilador."),
        P("En el siguiente capítulo, el recolector hace su primera petición a la web."),
    ]),
]))

# ───────────────────────────── Capítulo 2 ─────────────────────────────
CAPS.append(dict(n=2, titulo="La primera petición", carpeta=C2, escenas=[
    E("portada", sub="Tu programa sale a internet", pasos=[
        P("Capítulo dos. Tu programa va a salir a internet por primera vez."),
        P("Pedirá la portada de la librería y te contará qué le respondieron."),
    ]),
    E("terminal", titulo="terminal · recolector", pasos=[
        P("Rust trae poco de fábrica, y lo demás se suma con librerías, que aquí se llaman crates. Necesitamos tres. La primera es reqwest, escrita con doble u, que hace las peticiones web.", cmd="cargo add reqwest", sal="cap2-add-reqwest.txt", sel=recorte(0, 1)),
        P("La segunda es Tokio, el motor que permite esperar respuestas de la red sin bloquear el programa. Le pedimos tres piezas: las macros, el motor de varios hilos y el reloj.", cmd="cargo add tokio --features macros,rt-multi-thread,time", sal="cap2-add-tokio.txt", sel=recorte(0, 1)),
        P("Y la tercera es anyhow, que simplifica el manejo de errores.", cmd="cargo add anyhow", sal="cap2-add-anyhow.txt", sel=recorte(0, 1)),
    ]),
    E("codigo", archivo=C2 + "/Cargo.toml", lang="toml", pasos=[
        P("Mira el {Cargo.toml|Cargo punto tomel}: las tres quedaron anotadas con su versión. Quien baje tu proyecto obtendrá exactamente las mismas.", vertodo=True, resalta=("anyhow", "tokio")),
    ]),
    E("codigo", archivo=C2 + "/src/main.rs", pasos=[
        P("Vamos al código. Arriba, con use, traemos el tipo Result de anyhow y Duration, que mide tiempos. La dirección del sitio va en una constante.", hasta="const INICIO"),
        P("La función main cambia en dos cosas. Lleva la palabra async, porque va a esperar respuestas de la red, y la etiqueta tokio main, que enciende el motor.", hasta="async fn main"),
        P("Además devuelve un Result. Eso significa: o todo salió bien, o hay un error que contar.", resalta="async fn main"),
        P("Primero armamos un cliente. Con user agent le ponemos nombre, para identificarnos, y con timeout, un máximo de diez segundos por petición.", hasta=".build()?"),
        P("Fíjate en el signo de interrogación del final. Quiere decir: si esto falló, sal de la función y devuelve el error. Lo vas a usar todo el tiempo.", resalta=".build()?"),
        P("Ahora, la petición. Get prepara la dirección, send la envía, y await espera la respuesta sin congelar el programa.", hasta="send().await?"),
        P("Imprimimos el estado con el que respondió el servidor.", hasta="respuesta.status()"),
        P("Con error for status, cualquier respuesta mala se convierte en error. Y con text leemos el cuerpo completo, como texto.", hasta=".text()"),
        P("Mostramos cuántos bytes llegaron, y terminamos con Ok, que es la forma de decir: todo bien.", todo=True),
    ]),
    E("terminal", titulo="terminal · recolector", pasos=[
        P("Ejecuta cargo run. La primera vez tarda, porque compila todas las librerías. Después es casi instantáneo.", cmd="cargo run", sal="cap2-run.txt"),
        P("Estado doscientos, OK, y más de cincuenta y un mil bytes de HTML. Tu programa ya conversa con un servidor web."),
    ]),
    E("terminal", titulo="terminal · recolector", pasos=[
        P("Probemos qué pasa cuando algo sale mal. Cambié la dirección por una página que no existe, y ejecuto de nuevo.", cmd="cargo run", sal="cap2-404.txt"),
        P("El servidor respondió cuatrocientos cuatro. Error for status lo convirtió en error, y el signo de interrogación lo llevó hasta la salida de main. No hizo falta escribir ni un solo if."),
        P("Ese es el estilo de Rust: los errores son valores que viajan por el programa, no sorpresas."),
    ]),
    E("terminal", titulo="terminal · recolector", pasos=[
        P("Un momento para hablar del compilador, porque en Rust vas a conversar mucho con él. Borré a propósito el await de la petición, y compilo.", cmd="cargo build", sal="cap2-error.txt", sel=lambda ls: ls[1:12] + ["⋮", ls[-1]]),
        P("El mensaje dice dónde está el problema: archivo, línea y columna. Y explica que el signo de interrogación recibió una tarea que todavía nadie esperó."),
        P("Más abajo, en la línea que empieza con help, propone la solución exacta: agregar punto await."),
        P("Mira también el final: cuatro errores. Pero los otros tres son consecuencia del primero. Regla práctica: arregla siempre el primer error, y vuelve a compilar."),
    ]),
    E("flujo", titulo="Qué pasa en un await", flechas=True,
      nodos=[("send()", "sale la petición"), ("await", "la función se pausa; el motor queda libre"), ("respuesta", "la función continúa")],
      pasos=[
        P("Una idea más antes de cerrar. Cuando escribes await, tu función se pausa, y Tokio aprovecha ese rato para atender otras tareas.", nodo=0),
        P("Hoy solo hay una petición, así que no se nota.", nodo=1),
        P("Pero en el capítulo seis vamos a lanzar varias a la vez, y ahí esta pieza hace toda la diferencia.", nodo=2),
    ]),
    E("cierre", titulo="Capítulo 2, hecho",
      logros=["Cliente con nombre y límite de tiempo", "Una petición real con reqwest y Tokio", "Errores que viajan con el signo ?"],
      reto="Baja el timeout a un milisegundo y lee el error.",
      proximo="Del HTML a los datos",
      pasos=[
        P("Tienes un cliente con nombre y con límite de tiempo, una petición real, y errores que se manejan solos."),
        P("Tu reto: baja el tiempo máximo a un milisegundo, ejecuta, y lee con calma el error que aparece."),
        P("En el siguiente capítulo abrimos ese HTML y sacamos los primeros datos."),
    ]),
]))

# ───────────────────────────── Capítulo 3 ─────────────────────────────
CAPS.append(dict(n=3, titulo="Del HTML a los datos", carpeta=C3, escenas=[
    E("portada", sub="Selectores CSS con el crate scraper", pasos=[
        P("Capítulo tres. Ya recibimos el HTML de la página."),
        P("Ahora toca encontrar los datos que están escondidos dentro."),
    ]),
    E("navegador", url="books.toscrape.com/catalogue/category/books/travel_2", marcas="viajes", pasos=[
        P("Vamos a practicar con una categoría pequeña, la de viajes, que tiene once libros."),
        P("Cada libro es una tarjeta, con su portada, sus estrellas, el título, el precio y el stock.", marca=0),
        P("Para saber cómo se llama cada parte, haz clic derecho sobre un título y elige Inspeccionar. El navegador te muestra el HTML de esa tarjeta.", marca=1),
    ]),
    E("codigo", texto=HTML_TARJETA, lang="html", nombre="la tarjeta, en HTML (resumida)", pasos=[
        P("Esto es lo que ve tu programa. Cada libro vive en una etiqueta article, con la clase product pod.", vertodo=True, resalta="<article"),
        P("Adentro, el título completo está en el atributo title de un enlace, dentro de un h tres.", resalta=("<h3>", "</h3>")),
        P("El precio está en un párrafo con la clase price color.", resalta="price_color"),
        P("Las estrellas vienen de una forma curiosa: como una clase que dice Two, dos en inglés. Eso lo resolvemos en el capítulo cuatro.", resalta="star-rating"),
        P("Esas clases son las pistas. Con ellas se escriben selectores CSS, los mismos que usa una hoja de estilos."),
    ]),
    E("terminal", titulo="terminal · recolector", pasos=[
        P("Para leer HTML con selectores usamos el crate scraper.", cmd="cargo add scraper", sal="cap3-add-scraper.txt", sel=recorte(0, 1)),
        P("Y un detalle: por eso nuestro proyecto se llama recolector. Si se llamara scraper, chocaría con el nombre de la librería."),
    ]),
    E("codigo", archivo=C3 + "/src/main.rs", frag=("use anyhow", "error_for_status"), pasos=[
        P("En main cambia poco. La dirección ahora se arma en dos partes: el sitio, y la ruta de la categoría.", ver="travel_2", resalta=("const SITIO", "travel_2")),
        P("Las dos se unen con join, que sabe combinar direcciones web sin que tengas que contar barras.", vertodo=True, resalta="join(VIAJES)"),
    ]),
    E("codigo", archivo=C3 + "/src/main.rs", frag=("let documento", "^}"), pasos=[
        P("Lo nuevo empieza aquí. Parse document convierte el texto en un árbol que se puede recorrer.", hasta="parse_document"),
        P("El símbolo ampersand, delante de html, significa prestar: la función mira el texto, pero no se lo queda. Es la idea más propia de Rust, y la verás en casi todas las llamadas.", resalta="parse_document"),
        P("Preparamos tres selectores: uno para cada tarjeta de libro, otro para el enlace del título, y otro para el precio.", hasta="price_color"),
        P("El unwrap del final dice: estoy seguro de que este selector está bien escrito; si no, detén el programa. Aquí se vale, porque ese texto lo escribimos nosotros.", resalta=("let cada_libro", "price_color")),
        P("Recorremos cada tarjeta con un for. Select devuelve todo lo que coincide con el selector.", hasta="for libro in"),
        P("Para el título, buscamos el enlace dentro de la tarjeta, tomamos el primero con next, y pedimos su atributo title.", hasta="(sin título)"),
        P("Next devuelve un Option: puede haber algo, o puede no haber nada. Rust no te deja olvidar el caso vacío, así que con unwrap or damos un texto de reserva.", resalta=("let titulo", "(sin título)")),
        P("El precio es parecido, pero queremos el texto de adentro. Text entrega los pedazos, y collect los junta en un String.", hasta="unwrap_or_default"),
        P("Y lo imprimimos alineado: el precio a la derecha, en siete espacios, y después el título.", todo=True),
    ]),
    E("terminal", titulo="terminal · recolector", pasos=[
        P("Ejecuta cargo run.", cmd="cargo run", sal="cap3-run.txt", sel=sin_compilar),
        P("Once libros de viajes, cada uno con su precio, sacados de una página real."),
        P("Ese es el corazón de cualquier scraper: pedir, seleccionar y extraer."),
    ]),
    E("terminal", titulo="terminal · recolector", pasos=[
        P("Haz un experimento conmigo. Cambié el selector del precio por una clase que no existe, y ejecuto otra vez.", cmd="cargo run", sal="cap3-vacio.txt", sel=lambda ls: sin_compilar(ls)[:7] + ["⋮"]),
        P("Los títulos siguen ahí, pero los precios quedaron vacíos. Y no hubo ningún error: el programa hizo exactamente lo que le pedimos, y unwrap or default rellenó con un texto vacío."),
        P("Quédate con esta imagen: un scraper casi nunca se cae cuando la página cambia. Simplemente empieza a devolver vacíos."),
    ]),
    E("frase", frase="Si la página cambia sus clases,<br>el selector deja de encontrar.", pasos=[
        P("Una advertencia honesta. Los selectores dependen de cómo está escrita la página. Si mañana el sitio cambia sus clases, tu programa dejará de encontrar datos."),
        P("Por eso, en el último capítulo, haremos que avise, en lugar de guardar un archivo vacío."),
    ]),
    E("cierre", titulo="Capítulo 3, hecho",
      logros=["Leer el HTML con Inspeccionar", "Selectores CSS con scraper", "Texto y atributos de cada tarjeta"],
      reto="Imprime también el enlace de cada libro (atributo href).",
      proximo="Datos con forma",
      pasos=[
        P("Sabes mirar el HTML, escribir selectores, y sacar texto y atributos."),
        P("Tu reto: imprime también el enlace de cada libro, que está en el atributo {href|hache ref} del mismo enlace."),
        P("En el siguiente capítulo, esos textos sueltos se convierten en datos con forma."),
    ]),
]))

# ───────────────────────────── Capítulo 4 ─────────────────────────────
CAPS.append(dict(n=4, titulo="Datos con forma", carpeta=C4, escenas=[
    E("portada", sub="Un struct, funciones pequeñas y pruebas", pasos=[
        P("Capítulo cuatro. Hasta ahora imprimimos textos."),
        P("Pero un precio que es texto no se puede sumar ni ordenar. Vamos a darle forma a los datos."),
    ]),
    E("codigo", archivo=C4 + "/src/extraer.rs", frag=("use reqwest", "^}"), pasos=[
        P("Crea un archivo nuevo, {extraer.rs|extraer punto erre ese}, en la carpeta src. Será un módulo: un lugar con nombre para todo lo que sabe leer la página.", hasta="use scraper"),
        P("Un struct define un tipo propio. Nuestro Libro tiene título como texto, precio como número con decimales, estrellas como un entero pequeño, disponible como verdadero o falso, y su enlace.", todo=True),
        P("La palabra pub hace públicos el tipo y sus campos, para usarlos desde main.", resalta=("pub struct", "pub enlace")),
        P("Y la línea derive le pide al compilador que escriba por nosotros cómo imprimirlo, copiarlo y compararlo.", resalta="derive"),
    ]),
    E("flujo", titulo="Dos tipos que verás siempre", flechas=False,
      nodos=[("Option", "Some(valor) o None: puede no haber nada"), ("Result", "Ok(valor) o Err(error): puede fallar"),
             ("El signo ?", "si hay valor, sigue; si no, sale de la función")],
      pasos=[
        P("Antes de seguir, ordenemos dos tipos que ya aparecieron varias veces. Option responde a una pregunta: ¿hay algo, o no hay nada? Sus dos formas son Some, con el valor adentro, y None.", nodo=0),
        P("Result responde a otra: ¿salió bien, o falló? Sus dos formas son Ok, con el valor, y Err, con el error.", nodo=1),
        P("Y el signo de interrogación funciona con los dos. Si hay valor, lo saca y sigue; si no, termina la función ahí mismo.", nodo=2),
        P("Con estas tres piezas se escribe casi todo el manejo de casos raros en Rust."),
    ]),
    E("codigo", archivo=C4 + "/src/extraer.rs", frag=("fn selector", "limpio.parse"), extra=1, pasos=[
        P("Primero un pequeño ayudante: selector recibe el texto CSS y devuelve el selector listo. Con expect dejamos un mensaje claro, por si alguna vez lo escribimos mal.", hasta="expect(", mas=1),
        P("Ahora, convertir el texto del precio en número. Recorremos sus caracteres y nos quedamos solo con los dígitos y el punto.", hasta=".collect();"),
        P("Eso que va entre barras verticales es una función pequeña sin nombre: recibe cada carácter y responde si se queda.", resalta=".filter("),
        P("Después, parse intenta leerlo como número con decimales.", todo=True),
        P("La función devuelve un Option. Si el texto no era un precio, la respuesta es None, y quien llame decide qué hacer. Nada de inventar un cero.", resalta="-> Option<f64>"),
    ]),
    E("codigo", archivo=C4 + "/src/extraer.rs", frag=('/// "star-rating', "^}"), pasos=[
        P("Segunda pieza: las estrellas. Tomamos la última palabra de la clase y la comparamos con match.", hasta="match clases"),
        P("Match se parece a un switch, pero el compilador verifica que cubras todos los casos.", hasta='Some("Five")'),
        P("El guion bajo del final atrapa cualquier otra cosa, y devuelve cero.", todo=True, resalta="_ => 0"),
    ]),
    E("codigo", archivo=C4 + "/src/extraer.rs", frag=("fn texto(", "^}", 3), pasos=[
        P("Otro ayudante, texto: busca dentro de un nodo el primer elemento que coincida, junta su texto y le quita los espacios de los bordes.", hasta="Some(junto", mas=1),
        P("Si no encuentra nada, el signo de interrogación devuelve None al instante. También funciona con Option, no solo con errores.", resalta=".next()?"),
        P("Ahora la función central, un libro. Recibe la tarjeta y la dirección de la página, y devuelve un Libro; o nada, si a la tarjeta le falta algo.", hasta=") -> Option<Libro>"),
        P("Buscamos el enlace y leemos su título. Cada signo de interrogación es una salida de emergencia: sin enlace o sin título, no hay libro.", hasta='attr("title")'),
        P("El enlace de la página es relativo, así que join lo combina con la dirección actual y lo vuelve completo.", hasta='attr("href")'),
        P("El precio encadena las dos piezas que ya tenemos: sacar el texto, y convertirlo en número.", hasta="leer_precio(&texto"),
        P("Para las estrellas, tomamos la clase del párrafo y se la pasamos a leer estrellas. Si faltara, quedan en cero.", hasta=".unwrap_or(0)"),
        P("Disponible es verdadero cuando el texto de stock contiene In stock.", hasta="is_some_and"),
        P("Y con todos los valores listos, armamos el Libro.", hasta="})", mas=1),
        P("Por último, la función pública libros. Recorre todas las tarjetas y, con filter map, se queda solo con las que sí dieron un libro completo.", todo=True),
    ]),
    E("codigo", archivo=C4 + "/src/extraer.rs", frag=("#[cfg(test)]", "gratis"), extra=1, pasos=[
        P("Antes de usarlo, lo probamos. Este bloque solo se compila cuando ejecutas las pruebas. Tiene una muestra de HTML escrita a mano, con un libro inventado.", ver='"#;'),
        P("Cada prueba lleva la etiqueta test y afirma algo. Esta dice que el precio con símbolo se lee bien, y que la palabra gratis no es un precio.", vertodo=True, resalta=("fn precio_con_simbolo", "gratis")),
        P("Lo mejor de probar con una muestra es que no necesitas internet. Y si un día cambias el código, sabrás al instante si rompiste algo."),
    ]),
    E("terminal", titulo="terminal · recolector", pasos=[
        P("Ejecuta cargo test.", cmd="cargo test", sal="cap4-test.txt", sel=lambda ls: [l for l in sin_compilar(ls) if l.strip() and "Running" not in l]),
        P("Tres pruebas, tres aprobadas."),
    ]),
    E("codigo", archivo=C4 + "/src/main.rs", frag=("mod extraer", "^}"), pasos=[
        P("De vuelta en main, la primera línea, mod extraer, le avisa a Rust que ese archivo es parte del programa.", ver="error_for_status", resalta="mod extraer"),
        P("Y todo el trabajo de antes se reduce a una llamada: extraer libros, que nos devuelve una lista de Libro.", hasta="extraer::libros"),
        P("Ahora el precio es un número, y lo imprimimos con dos decimales. Las estrellas, con su símbolo.", hasta="libros de viajes"),
        P("La última línea imprime el primer libro completo, con el formato de depuración que nos regaló derive.", todo=True),
    ]),
    E("terminal", titulo="terminal · recolector", pasos=[
        P("Ejecuta cargo run.", cmd="cargo run", sal="cap4-run.txt", sel=sin_compilar),
        P("Los mismos once libros. Pero ahora cada uno es un dato con forma: se puede ordenar, filtrar, promediar y guardar."),
    ]),
    E("cierre", titulo="Capítulo 4, hecho",
      logros=["Un tipo propio: struct Libro", "Texto convertido en números", "Tres pruebas que cuidan el código"],
      reto="Agrega una prueba para un precio con coma: «1,234.50».",
      proximo="Todas las páginas",
      pasos=[
        P("Tienes un tipo propio, funciones pequeñas que convierten texto en valores, y pruebas que las cuidan."),
        P("Tu reto: agrega una prueba con un precio que tenga coma de miles, y decide qué debería responder la función."),
        P("En el siguiente capítulo dejamos la categoría de viajes, y vamos por las cincuenta páginas del catálogo."),
    ]),
]))

# ───────────────────────────── Capítulo 5 ─────────────────────────────
CAPS.append(dict(n=5, titulo="Todas las páginas", carpeta=C5, escenas=[
    E("portada", sub="Paginación, con pausa de cortesía", pasos=[
        P("Capítulo cinco. Una página tiene veinte libros; el catálogo completo tiene mil."),
        P("Vamos a enseñarle al recolector a pasar de página."),
    ]),
    E("navegador", url="books.toscrape.com", marcas="pie", pasos=[
        P("Al pie de cada página hay un botón que dice next.", marca=0),
        P("La última página no lo tiene. Esa ausencia será nuestra señal para detenernos."),
    ]),
    E("codigo", texto=HTML_NEXT, lang="html", nombre="el paginador, en HTML", pasos=[
        P("En el HTML, ese botón es un enlace dentro de un elemento de lista con la clase next.", vertodo=True, resalta=('class="next"', "</li>")),
    ]),
    E("flujo", titulo="El recorrido, en cuatro pasos", flechas=True,
      nodos=[("Bajar", "la página actual"), ("Extraer", "sus libros, y sumarlos a la lista"),
             ("¿Hay «next»?", "si no hay, terminamos"), ("Pausa", "y otra vez, con la nueva dirección")],
      pasos=[
        P("El plan del recorrido cabe en cuatro pasos. Bajar la página actual.", nodo=0),
        P("Extraer sus libros, y sumarlos a los que ya tenemos.", nodo=1),
        P("Preguntar si hay un enlace a la página siguiente. Si no lo hay, terminamos.", nodo=2),
        P("Y si lo hay, hacer una pausa corta y repetir desde el primer paso, con la nueva dirección.", nodo=3),
    ]),
    E("codigo", archivo=C5 + "/src/extraer.rs", frag=("pub fn siguiente", "^}"), pasos=[
        P("En {extraer.rs|extraer punto erre ese} agregamos una función: siguiente. Busca ese enlace, y devuelve la dirección completa de la página que sigue.", hasta=".next()?"),
        P("Si el enlace no está, el signo de interrogación devuelve None. Otra vez, Option nos sirve para decir: aquí puede no haber nada.", todo=True, resalta=".next()?"),
        P("También le sumé una prueba, con una línea más en la muestra de HTML."),
    ]),
    E("codigo", archivo=C5 + "/src/main.rs", frag=("mod extraer", "Ok(html)"), extra=1, pasos=[
        P("En main sumamos dos cosas arriba. Una pausa de doscientos milisegundos, que es nuestra cortesía con el servidor.", ver="const PAUSA", resalta="const PAUSA"),
        P("Y una función bajar, que recibe el cliente y una dirección, y devuelve el HTML. Es el mismo código de antes, pero con nombre, porque ahora lo usaremos muchas veces.", todo=True),
        P("Los dos parámetros llevan ampersand: bajar toma prestados el cliente y la dirección, y los devuelve intactos.", resalta=("async fn bajar", "-> Result<String>")),
    ]),
    E("codigo", archivo=C5 + "/src/main.rs", frag=("let reloj", "^}"), pasos=[
        P("Ahora, el recorrido. Un reloj para medir, la página actual, una lista vacía de libros y un contador.", hasta="let mut visitadas"),
        P("La palabra mut indica que esas variables van a cambiar. En Rust, todo es fijo, salvo que digas lo contrario.", resalta=("let mut pagina", "let mut visitadas")),
        P("Vec es la lista que crece, en Rust. No hace falta decir de qué es: como más abajo le sumamos libros, el compilador deduce solo que es una lista de Libro.", resalta="Vec::new"),
        P("Loop repite sin fin, hasta que alguien diga break. Bajamos la página, extraemos sus libros, y los sumamos a la lista con extend.", hasta="libros.extend"),
        P("Contamos la página e imprimimos el avance, para saber que el programa sigue vivo.", hasta="van {} libros", mas=2),
        P("Aquí está la decisión. Si siguiente devolvió Some, con otra dirección, esa pasa a ser la página actual. Si devolvió None, llegamos al final y salimos del bucle.", hasta="None => break", mas=1),
        P("Y antes de la siguiente vuelta, la pausa. Sleep, con await, espera sin bloquear.", hasta="sleep(PAUSA)", mas=1),
        P("Al salir, imprimimos el total y cuánto tardó.", todo=True),
    ]),
    E("terminal", titulo="terminal · recolector", pasos=[
        P("Ejecútalo, y míralo avanzar.", cmd="cargo run", sal="cap5-run.txt", sel=lambda ls: (lambda s: s[:5] + ["⋮"] + s[-4:])(sin_compilar(ls)), lento=True),
        P("Mil libros, de cincuenta páginas, en veintiún segundos."),
        P("De esos veintiuno, casi diez son pura pausa: cuarenta y nueve esperas de doscientos milisegundos."),
    ]),
    E("terminal", titulo="terminal · recolector", pasos=[
        P("Antes de cerrar, las pruebas. Ya son cuatro, con la de la página siguiente.", cmd="cargo test", sal="cap5-test.txt", sel=lambda ls: [l for l in sin_compilar(ls) if l.strip() and "Running" not in l]),
        P("Cada vez que agregues una función que lee HTML, súmale su prueba con una muestra pequeña. Es el seguro más barato que existe."),
    ]),
    E("cierre", titulo="Capítulo 5, hecho",
      logros=["Seguir el enlace «next» hasta el final", "Variables que cambian, con mut", "1000 libros en 21,2 s, con pausa"],
      reto="Haz que se detenga después de 10 páginas.",
      proximo="Más rápido, sin abusar",
      pasos=[
        P("Tu recolector ya recorre un sitio completo siguiendo los enlaces, con paciencia, y contando lo que hace."),
        P("Tu reto: haz que se detenga al llegar a diez páginas, aunque queden más."),
        P("¿Se puede ir más rápido? Sí, pero no quitando la pausa, sino pidiendo varias páginas a la vez, con un límite. Eso es lo que viene."),
    ]),
]))

# ───────────────────────────── Capítulo 6 ─────────────────────────────
CAPS.append(dict(n=6, titulo="Más rápido, sin abusar", carpeta=C6, escenas=[
    E("portada", sub="Concurrencia con límite y reintentos", pasos=[
        P("Capítulo seis. Veintiún segundos para mil libros no está mal."),
        P("Pero la mayor parte de ese tiempo, el programa solo está esperando. Vamos a aprovechar esa espera."),
    ]),
    E("flujo", titulo="De una caja a cuatro", flechas=False,
      nodos=[("Una por una", "pide, espera, procesa… y recién pide la otra"),
             ("Cuatro a la vez", "cuatro peticiones en vuelo, nunca más"),
             ("Direcciones conocidas", "page-1.html … page-50.html")],
      pasos=[
        P("Hoy el recolector pide una página, espera, la procesa, y recién entonces pide la otra. Como una sola caja atendiendo en un supermercado.", nodo=0),
        P("La idea es abrir cuatro cajas: cuatro peticiones en vuelo al mismo tiempo, y nunca más de cuatro. Así el servidor recibe un ritmo parejo, y nosotros terminamos antes.", nodo=1),
        P("Para eso hay que conocer las direcciones de antemano. Por suerte, las páginas del catálogo se llaman page uno, page dos, y así hasta page cincuenta.", nodo=2),
    ]),
    E("codigo", archivo=C6 + "/src/cliente.rs", frag=("use anyhow", "text().await"), extra=1, pasos=[
        P("Primero ordenemos la casa. Un módulo nuevo, {cliente.rs|cliente punto erre ese}, se queda con todo lo que es red. La función nuevo arma el cliente, igual que antes.", ver="Ok(cliente)", mas=1),
        P("Y pedir hace una sola petición: devuelve el texto, o el error de reqwest.", todo=True),
    ]),
    E("codigo", archivo=C6 + "/src/cliente.rs", frag=("/// Un 404", "^}", 2), pasos=[
        P("En la red real, las cosas fallan por un rato: un corte, un servidor ocupado. Lo profesional es reintentar. Pero no siempre: un cuatrocientos cuatro no mejora por insistir.", hasta="fn vale_reintentar"),
        P("Esta función decide. Si el error trae un estado, solo vale reintentar cuando es un error del servidor, de los quinientos. Si no trae estado, fue un problema de conexión, y sí vale.", hasta="None => true", mas=2),
        P("Bajar envuelve a pedir dentro de un bucle. Empezamos con medio segundo de espera, y el intento número uno.", hasta="let mut intento"),
        P("Si pedir funcionó, devolvemos el HTML, y listo.", hasta="Ok(html) => return"),
        P("Si falló, quedan intentos y vale reintentar, entonces avisamos, esperamos, y duplicamos la espera para la próxima vez. A eso se le llama retroceso exponencial.", hasta="intento += 1", mas=1),
        P("Y si ya no quedan intentos, el error sube a quien nos llamó.", todo=True),
    ]),
    E("terminal", titulo="terminal · recolector", pasos=[
        P("Para manejar varias tareas a la vez, sumamos un crate más: futures.", cmd="cargo add futures", sal="cap6-add-futures.txt", sel=recorte(0, 1)),
    ]),
    E("codigo", archivo=C6 + "/src/main.rs", frag=("const CATALOGO", "Ok(extraer::libros"), extra=1, pasos=[
        P("En main, las reglas del juego van arriba, como constantes: cincuenta páginas, cuatro a la vez, y la misma pausa de doscientos milisegundos.", ver="const PAUSA", resalta=("const PAGINAS", "const PAUSA")),
        P("La función una página hace el trabajo de una sola: arma su dirección con el número, la baja, hace su pausa, y devuelve los libros.", todo=True),
    ]),
    E("codigo", archivo=C6 + "/src/main.rs", frag=("let reloj", "^}"), pasos=[
        P("Y aquí está la parte nueva. Stream iter convierte los números, del uno al cincuenta, en una fila de trabajo.", hasta="stream::iter"),
        P("Map transforma cada número en una tarea, todavía sin ejecutarla. En Rust, una tarea async no hace nada hasta que alguien la espera.", hasta=".map("),
        P("Buffered es el límite: mantiene cuatro tareas en vuelo, y entrega los resultados en el mismo orden en que entraron. Por eso el archivo final saldrá ordenado.", hasta=".buffered"),
        P("Try collect junta todo en una lista. Y si alguna página falla del todo, se detiene y devuelve ese error.", hasta=".await?"),
        P("Nos queda una lista de listas; flatten la aplana en una sola lista de libros.", hasta="flatten()"),
        P("Y cerramos con el mismo mensaje final.", todo=True),
    ]),
    E("terminal", titulo="terminal · recolector", pasos=[
        P("Al compilar, Rust nos avisa algo: la función siguiente ya no se usa.", cmd="cargo build", sal="cap6-warning.txt", sel=lambda ls: [l for l in sin_compilar(ls) if l.strip()]),
        P("No es un error; es una advertencia de código muerto. Como ahora conocemos las direcciones de antemano, la borramos junto con su prueba, y el aviso desaparece."),
    ]),
    E("terminal", titulo="terminal · recolector", pasos=[
        P("Ahora sí, ejecuta.", cmd="cargo run", sal="cap6-run.txt", sel=sin_compilar),
        P("Mil libros en cinco segundos."),
    ]),
    E("barras", titulo="Las mismas 50 páginas, la misma pausa",
      barras=[("Una por una", 21.2, "21,2 s"), ("Cuatro a la vez", 5.1, "5,1 s")],
      pasos=[
        P("Antes, veintiún segundos.", barra=0),
        P("Ahora, cinco. Cuatro veces más rápido, con la misma pausa por petición, y sin pasar nunca de cuatro a la vez.", barra=1),
        P("La diferencia no viene de apurar al servidor, sino de no desperdiciar nuestra propia espera."),
        P("¿Y por qué no cincuenta a la vez? Porque para un sitio pequeño, cincuenta visitas simultáneas de un mismo programa ya se parecen a un ataque. El límite no es un detalle técnico: es parte de portarse bien."),
    ]),
    E("cierre", titulo="Capítulo 6, hecho",
      logros=["Reintentos con retroceso exponencial", "Cuatro peticiones a la vez, con buffered", "De 21,2 s a 5,1 s"],
      reto="Prueba con 2 y con 8 a la vez, y anota los tiempos.",
      proximo="Guardar y preguntar",
      pasos=[
        P("Tienes reintentos con criterio, y concurrencia con límite."),
        P("Tu reto: prueba con dos y con ocho a la vez, y anota los tiempos. Vas a notar que pasar de cierto punto ya no ayuda."),
        P("Falta lo que le da sentido a todo: guardar los datos, y cambiar las opciones sin tocar el código. Eso, en el capítulo siete."),
    ]),
]))

# ───────────────────────────── Capítulo 7 ─────────────────────────────
CAPS.append(dict(n=7, titulo="Guardar y preguntar", carpeta=C7, escenas=[
    E("portada", sub="CSV, JSON y opciones de terminal", pasos=[
        P("Capítulo siete. Mil libros en memoria no le sirven a nadie."),
        P("Hoy el recolector aprende a guardar en CSV y en JSON, y a recibir opciones desde la terminal."),
    ]),
    E("terminal", titulo="terminal · recolector", pasos=[
        P("Cuatro crates nuevos. Serde, con su función derive, sabe convertir nuestros tipos a casi cualquier formato.", cmd="cargo add serde --features derive", sal="cap7-add-serde.txt", sel=recorte(0, 1)),
        P("Los crates csv y serde json escriben esos dos formatos.", cmd="cargo add csv serde_json", sal="cap7-add-csv.txt", sel=lambda ls: [l for l in ls if "Adding" in l][:2]),
        P("Y clap arma la interfaz de línea de comandos.", cmd="cargo add clap --features derive", sal="cap7-add-clap.txt", sel=recorte(0, 1)),
    ]),
    E("codigo", archivo=C7 + "/src/extraer.rs", frag=("use reqwest", "^}"), pasos=[
        P("En el struct Libro basta una palabra. Sumamos Serialize a la lista de derive, y con eso serde ya sabe escribir un Libro, campo por campo.", vertodo=True, resalta="#[derive"),
    ]),
    E("codigo", archivo=C7 + "/src/guardar.rs", pasos=[
        P("Módulo nuevo: {guardar.rs|guardar punto erre ese}. La función a csv abre un escritor sobre la ruta, y serializa cada libro como una fila.", hasta="escritor.serialize", mas=1),
        P("Al final, flush asegura que todo llegó al disco.", hasta="escritor.flush", mas=2),
        P("Los nombres de las columnas salen solos, de los campos del struct.", resalta="escritor.serialize"),
        P("Mira el tipo de la lista: ampersand, corchetes, Libro. Es un préstamo de la lista completa. Estas funciones leen los libros, pero la lista sigue siendo de main.", resalta="fn a_csv"),
        P("La función a json es todavía más corta: crea el archivo y escribe la lista completa, con sangría para que se pueda leer.", hasta="to_writer_pretty", mas=2),
        P("Y guardar, la función pública, decide según la extensión del archivo: punto csv, o punto json.", hasta='Some("json")'),
        P("Para cualquier otra cosa, bail corta con un mensaje de error claro.", todo=True),
    ]),
    E("codigo", archivo=C7 + "/src/main.rs", frag=("/// Recolecta", "^}"), pasos=[
        P("Ahora, las opciones. Con clap se describen como un struct: cada campo es una opción de la terminal.", hasta="struct Opciones"),
        P("Páginas, con cincuenta como valor por defecto. Los comentarios de tres barras no son adorno: clap los usa como texto de ayuda.", hasta="paginas: u32"),
        P("A la vez, y pausa, reemplazan a las constantes del capítulo anterior.", hasta="pausa_ms: u64"),
        P("Y salida, la ruta del archivo. Por defecto, {libros.csv|libros, punto ce, ese, uve}.", todo=True),
    ]),
    E("codigo", archivo=C7 + "/src/main.rs", frag=("#[tokio::main]", "^}"), pasos=[
        P("En main, una sola línea lee la terminal: Opciones parse. Si alguien escribe mal una opción, clap responde con un mensaje, y el programa ni empieza.", ver="from_millis", resalta="Opciones::parse"),
        P("El recorrido es el mismo, ahora con los valores que llegaron en opciones.", ver="reloj.elapsed()", mas=1, resalta=("stream::iter", ".buffered")),
        P("Y al final, guardar. Si el disco falla, o la extensión es rara, el error sale por el mismo camino de siempre.", vertodo=True, resalta="guardar::guardar"),
    ]),
    E("terminal", titulo="terminal · recolector", pasos=[
        P("Mira lo que obtuviste gratis. Ejecuta el programa con {--help|guion guion help}.", cmd="cargo run -- --help", sal="cap7-help.txt"),
        P("Una ayuda completa, con tus comentarios y los valores por defecto."),
        P("Los dos guiones sueltos separan las opciones de cargo de las opciones de tu programa."),
    ]),
    E("terminal", titulo="terminal · recolector", pasos=[
        P("Probemos con cinco páginas, y salida en JSON.", cmd="cargo run -- --paginas 5 --salida libros.json", sal="cap7-json.txt"),
        P("Cien libros en poco más de un segundo. Veamos el inicio del archivo.", cmd="head -8 libros.json", sal="cap7-head-json.txt", sel=lambda ls: ls[:8]),
        P("Ahí está el primer libro, con sus cinco campos."),
    ]),
    E("terminal", titulo="terminal · recolector", pasos=[
        P("Ahora sin opciones: todo el catálogo, a CSV.", cmd="cargo run", sal="cap7-csv.txt"),
        P("Contemos las líneas del archivo.", cmd="wc -l libros.csv", sal="cap7-wc.txt"),
        P("Mil una: el encabezado y mil libros. Ese archivo se abre directo en Excel, en una hoja de Google, o en pandas.", cmd="head -2 libros.csv", sal="cap7-head-csv.txt", sel=lambda ls: ls[:2]),
    ]),
    E("terminal", titulo="terminal · recolector", pasos=[
        P("Y si pido una extensión que el programa no conoce, lo dice con claridad.", cmd="cargo run -- --salida libros.txt", sal="cap7-error.txt"),
        P("Aunque, fíjate: primero recorrió las cincuenta páginas, y recién después reclamó. Eso se arregla validando la salida antes de empezar."),
    ]),
    E("cierre", titulo="Capítulo 7, hecho",
      logros=["Serialize: un derive y listo", "Salida en CSV y en JSON", "Opciones y ayuda con clap"],
      reto="Valida la extensión de --salida antes de recorrer.",
      proximo="Listo para usar",
      pasos=[
        P("El recolector ya es una herramienta: tiene opciones, ayuda, y dos formatos de salida."),
        P("Tu reto es justamente ese arreglo: valida la extensión antes de hacer la primera petición."),
        P("Queda el último tramo: respetar {robots.txt|robots punto te equis te}, avisar si la página cambió, y compilar la versión final."),
    ]),
]))

# ───────────────────────────── Capítulo 8 ─────────────────────────────
CAPS.append(dict(n=8, titulo="Listo para usar", carpeta=C8, escenas=[
    E("portada", sub="robots.txt, resumen y versión final", pasos=[
        P("Capítulo ocho, el último."),
        P("Vamos a cumplir la regla que quedó pendiente desde el inicio, a cerrar un riesgo silencioso, y a compilar la versión que se entrega."),
    ]),
    E("codigo", texto=ROBOTS_EJEMPLO, lang="txt", nombre="robots.txt (ejemplo)", pasos=[
        P("El archivo {robots.txt|robots punto te equis te} es texto simple, con reglas por líneas. User agent dice para quién son, y el asterisco significa: para todos.", vertodo=True, resalta="User-agent"),
        P("Disallow indica qué rutas no deben recorrerse.", resalta=("/privado/", "/carrito/")),
    ]),
    E("codigo", archivo=C8 + "/src/robots.rs", frag=("/// Lee las reglas", "^}"), pasos=[
        P("Nuestra función permite recibe ese texto y una ruta, y responde sí o no. Va línea por línea, quitando comentarios y espacios.", hasta=".trim();"),
        P("Split once parte la línea en clave y valor, por los dos puntos. Con let else, si no hay dos puntos, saltamos a la siguiente línea.", hasta="let valor = valor.trim"),
        P("Si la clave es user agent, anotamos si la regla es para todos.", hasta='"user-agent" =>'),
        P("Si es disallow, es para todos, y nuestra ruta empieza con ese valor, la respuesta es no.", hasta="return false", mas=2),
        P("Y si terminamos de leer sin encontrar una prohibición, está permitido.", todo=True),
        P("Es una versión sencilla, que cubre el caso más común. Para sitios con reglas más finas existen crates dedicados."),
    ]),
    E("codigo", archivo=C8 + "/src/robots.rs", frag=("pub async fn revisar", "^}"), pasos=[
        P("Revisar baja el archivo desde la raíz del sitio. Si responde cuatrocientos cuatro, el sitio no publicó reglas, y seguimos.", hasta="return Ok(true)", mas=1),
        P("Si existe, lo leemos, y preguntamos por nuestra ruta.", todo=True),
    ]),
    E("codigo", archivo=C8 + "/src/main.rs", frag=("#[tokio::main]", "^}"), pasos=[
        P("En main, la revisión va antes que cualquier otra petición. Si robots dice que no, bail termina el programa con un mensaje. Sin excepciones.", ver="no permite", mas=1, resalta=("robots::revisar", "no permite")),
        P("El segundo cuidado va después del recorrido. Si la lista quedó vacía, casi seguro la página cambió, y los selectores ya no encuentran nada.", ver="cambió la página", mas=1, resalta=("libros.is_empty", "cambió la página")),
        P("Mejor un error ruidoso que un archivo vacío que nadie revisa."),
        P("Y antes de guardar, un pequeño resumen.", vertodo=True, resalta="resumen(&libros)"),
    ]),
    E("codigo", archivo=C8 + "/src/main.rs", frag=("fn resumen", "^}"), pasos=[
        P("Resumen muestra por qué valió la pena convertir los precios en números. Con iteradores sacamos el promedio, el más barato, el más caro, y cuántos tienen cinco estrellas.", hasta=".count();"),
        P("Fold recorre la lista llevando un acumulado: aquí, el menor o el mayor precio visto hasta el momento.", resalta=("let barato", "let caro")),
        P("Y lo imprime en tres líneas.", todo=True),
    ]),
    E("terminal", titulo="terminal · recolector", pasos=[
        P("Corre las pruebas. Ahora son cinco, con dos nuevas para robots.", cmd="cargo test", sal="cap8-test.txt", sel=lambda ls: [l for l in sin_compilar(ls) if l.strip() and "Running" not in l]),
        P("Todas aprobadas."),
    ]),
    E("terminal", titulo="terminal · recolector", pasos=[
        P("Hasta hoy compilamos en modo de desarrollo, que compila rápido pero ejecuta lento. Para entregar se usa release, que optimiza de verdad.", cmd="cargo build --release", sal="cap8-release.txt", sel=lambda ls: ls[:3] + ["⋮"] + ls[-3:], lento=True),
        P("Veintitrés segundos de compilación. Veamos el resultado.", cmd="ls -lh target/release/recolector", sal="cap8-ls.txt"),
        P("Un solo archivo, de ocho megas. No necesita Rust, ni Python, ni nada instalado: lo copias a otra máquina con el mismo sistema, y corre."),
    ]),
    E("terminal", titulo="terminal · recolector", pasos=[
        P("Ejecútalo directamente.", cmd="./target/release/recolector", sal="cap8-run.txt"),
        P("Revisó robots, recorrió las cincuenta páginas en menos de cinco segundos, y guardó el archivo."),
        P("Y nos cuenta que el precio promedio es de treinta y cinco libras, que van de diez a casi sesenta, y que ciento noventa y seis libros tienen cinco estrellas."),
    ]),
    E("flujo", titulo="El programa completo", flechas=False,
      nodos=[("main.rs", "opciones, recorrido y resumen"), ("cliente.rs", "red: nombre, límite de tiempo y reintentos"),
             ("extraer.rs", "del HTML al struct Libro"), ("guardar.rs y robots.rs", "salida y permisos")],
      pasos=[
        P("Miremos el programa completo desde arriba. Main lee las opciones, organiza el recorrido y muestra el resumen.", nodo=0),
        P("Cliente se ocupa de la red: el nombre, el límite de tiempo y los reintentos.", nodo=1),
        P("Extraer convierte HTML en libros, y es el único archivo que sabe cómo está escrita la página.", nodo=2),
        P("Guardar y robots se encargan de la salida y de los permisos. Cinco archivos pequeños, cada uno con una sola tarea. Por eso, al cambiar de sitio, casi todo el trabajo cae en uno solo.", nodo=3),
    ]),
    E("flujo", titulo="Qué sigue", flechas=False,
      nodos=[("Otro sitio", "cambian los selectores y el struct; el resto queda"),
             ("Páginas con JavaScript", "busca en la pestaña Red la API que entrega JSON"),
             ("Todos los días", "programa el binario de release con cron"),
             ("Siempre", "permiso, robots, pausa y nombre")],
      pasos=[
        P("¿Qué sigue? Para otro sitio, lo que cambia es poco: los selectores, y los campos del struct. El resto del programa queda igual.", nodo=0),
        P("Si la página arma su contenido con JavaScript, el HTML llega vacío. Antes de pensar en un navegador automático, abre la pestaña de red: casi siempre hay una API que entrega los datos en JSON, y reqwest la lee igual.", nodo=1),
        P("Para ejecutarlo cada día, basta programar el binario de release con cron, o con el programador de tareas.", nodo=2),
        P("Y las cuatro reglas del primer capítulo siguen mandando: permiso, robots, pausa y nombre.", nodo=3),
    ]),
    E("cierre", titulo="Curso completo",
      logros=["Pide, extrae y pagina", "Reintenta, guarda y se explica solo", "Un binario de 8,1 MB, listo para usar"],
      reto="Adáptalo a quotes.toscrape.com: frase, autor y etiquetas.",
      proximo="",
      pasos=[
        P("Empezaste con un proyecto vacío, y terminas con una herramienta real, hecha en Rust: pide, extrae, pagina, reintenta, guarda, y se explica sola."),
        P("Tu reto final: adáptalo a {quotes.toscrape.com|quotes punto toscrape punto com}, el sitio hermano, y saca la frase, el autor y las etiquetas."),
        P("Todo el código está en el repositorio, un capítulo por carpeta. Ahora, cámbiale el sitio, y hazlo tuyo."),
    ]),
]))
