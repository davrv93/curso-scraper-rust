use anyhow::Result;
use reqwest::Url;
use scraper::{Html, Selector};
use std::time::Duration;

const SITIO: &str = "https://books.toscrape.com/";
const VIAJES: &str =
    "catalogue/category/books/travel_2/index.html";

#[tokio::main]
async fn main() -> Result<()> {
    let cliente = reqwest::Client::builder()
        .user_agent("recolector/0.1 (curso de Rust)")
        .timeout(Duration::from_secs(10))
        .build()?;

    let pagina = Url::parse(SITIO)?.join(VIAJES)?;
    let respuesta = cliente.get(pagina).send().await?;
    let html =
        respuesta.error_for_status()?.text().await?;

    let documento = Html::parse_document(&html);
    let cada_libro =
        Selector::parse("article.product_pod").unwrap();
    let el_titulo = Selector::parse("h3 a").unwrap();
    let el_precio =
        Selector::parse(".price_color").unwrap();

    for libro in documento.select(&cada_libro) {
        let titulo = libro
            .select(&el_titulo)
            .next()
            .and_then(|enlace| enlace.attr("title"))
            .unwrap_or("(sin título)");
        let precio: String = libro
            .select(&el_precio)
            .next()
            .map(|nodo| nodo.text().collect())
            .unwrap_or_default();

        println!("{precio:>7}  {titulo}");
    }
    Ok(())
}
