mod extraer;

use anyhow::Result;
use reqwest::{Client, Url};
use std::time::{Duration, Instant};
use tokio::time::sleep;

const INICIO: &str = "https://books.toscrape.com/";
const PAUSA: Duration = Duration::from_millis(200);

async fn bajar(
    cliente: &Client,
    url: &Url,
) -> Result<String> {
    let respuesta =
        cliente.get(url.clone()).send().await?;
    let html =
        respuesta.error_for_status()?.text().await?;
    Ok(html)
}

#[tokio::main]
async fn main() -> Result<()> {
    let cliente = Client::builder()
        .user_agent("recolector/0.1 (curso de Rust)")
        .timeout(Duration::from_secs(10))
        .build()?;

    let reloj = Instant::now();
    let mut pagina = Url::parse(INICIO)?;
    let mut libros = Vec::new();
    let mut visitadas = 0;

    loop {
        let html = bajar(&cliente, &pagina).await?;
        libros.extend(extraer::libros(&html, &pagina));
        visitadas += 1;
        println!(
            "página {visitadas}: van {} libros",
            libros.len()
        );

        match extraer::siguiente(&html, &pagina) {
            Some(otra) => pagina = otra,
            None => break,
        }
        sleep(PAUSA).await;
    }

    println!(
        "{} libros de {visitadas} páginas en {:.1?}",
        libros.len(),
        reloj.elapsed()
    );
    Ok(())
}
