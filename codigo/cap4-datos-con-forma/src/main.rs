mod extraer;

use anyhow::Result;
use reqwest::Url;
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
    let respuesta =
        cliente.get(pagina.clone()).send().await?;
    let html =
        respuesta.error_for_status()?.text().await?;

    let libros = extraer::libros(&html, &pagina);
    for libro in &libros {
        println!(
            "{:>6.2}  {}★  {}",
            libro.precio, libro.estrellas, libro.titulo
        );
    }
    println!("{} libros de viajes", libros.len());
    println!("{:#?}", libros[0]);
    Ok(())
}
