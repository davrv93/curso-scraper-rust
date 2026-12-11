use reqwest::Url;
use scraper::{ElementRef, Html, Selector};

#[derive(Debug, Clone, PartialEq)]
pub struct Libro {
    pub titulo: String,
    pub precio: f64,
    pub estrellas: u8,
    pub disponible: bool,
    pub enlace: String,
}

fn selector(css: &str) -> Selector {
    Selector::parse(css).expect("selector CSS válido")
}

/// "£51.77" -> 51.77
pub fn leer_precio(texto: &str) -> Option<f64> {
    let limpio: String = texto
        .chars()
        .filter(|c| c.is_ascii_digit() || *c == '.')
        .collect();
    limpio.parse().ok()
}

/// "star-rating Three" -> 3
pub fn leer_estrellas(clases: &str) -> u8 {
    match clases.split_whitespace().last() {
        Some("One") => 1,
        Some("Two") => 2,
        Some("Three") => 3,
        Some("Four") => 4,
        Some("Five") => 5,
        _ => 0,
    }
}

fn texto(
    nodo: ElementRef,
    css: &str,
) -> Option<String> {
    let hallado = nodo.select(&selector(css)).next()?;
    let junto: String = hallado.text().collect();
    Some(junto.trim().to_string())
}

fn un_libro(
    nodo: ElementRef,
    pagina: &Url,
) -> Option<Libro> {
    let enlace =
        nodo.select(&selector("h3 a")).next()?;
    let titulo = enlace.attr("title")?.to_string();
    let destino =
        pagina.join(enlace.attr("href")?).ok()?;
    let precio =
        leer_precio(&texto(nodo, ".price_color")?)?;
    let estrellas = nodo
        .select(&selector(".star-rating"))
        .next()
        .and_then(|p| p.attr("class"))
        .map(leer_estrellas)
        .unwrap_or(0);
    let disponible = texto(nodo, ".availability")
        .is_some_and(|t| t.contains("In stock"));

    Some(Libro {
        titulo,
        precio,
        estrellas,
        disponible,
        enlace: destino.to_string(),
    })
}

pub fn libros(html: &str, pagina: &Url) -> Vec<Libro> {
    let documento = Html::parse_document(html);
    documento
        .select(&selector("article.product_pod"))
        .filter_map(|nodo| un_libro(nodo, pagina))
        .collect()
}

pub fn siguiente(
    html: &str,
    pagina: &Url,
) -> Option<Url> {
    let documento = Html::parse_document(html);
    let enlace = documento
        .select(&selector("li.next a"))
        .next()?;
    pagina.join(enlace.attr("href")?).ok()
}

#[cfg(test)]
mod pruebas {
    use super::*;

    const MUESTRA: &str = r#"
      <article class="product_pod">
        <p class="star-rating Three"></p>
        <h3><a href="un-libro_1/index.html"
           title="Un libro de prueba">Un libro...</a></h3>
        <p class="price_color">£51.77</p>
        <p class="instock availability">In stock</p>
      </article>
      <li class="next"><a href="page-2.html">next</a></li>
    "#;

    fn pagina() -> Url {
        Url::parse("https://ejemplo.test/catalogue/")
            .unwrap()
    }

    #[test]
    fn precio_con_simbolo() {
        assert_eq!(leer_precio("£51.77"), Some(51.77));
        assert_eq!(leer_precio("gratis"), None);
    }

    #[test]
    fn estrellas_en_palabras() {
        assert_eq!(
            leer_estrellas("star-rating Three"),
            3
        );
        assert_eq!(leer_estrellas("star-rating"), 0);
    }

    #[test]
    fn saca_un_libro_completo() {
        let hallados = libros(MUESTRA, &pagina());
        assert_eq!(hallados.len(), 1);
        let libro = &hallados[0];
        assert_eq!(libro.titulo, "Un libro de prueba");
        assert_eq!(libro.precio, 51.77);
        assert_eq!(libro.estrellas, 3);
        assert!(libro.disponible);
        assert!(
            libro
                .enlace
                .ends_with("un-libro_1/index.html")
        );
    }

    #[test]
    fn encuentra_la_pagina_siguiente() {
        let sig =
            siguiente(MUESTRA, &pagina()).unwrap();
        assert!(
            sig.as_str()
                .ends_with("/catalogue/page-2.html")
        );
    }
}
