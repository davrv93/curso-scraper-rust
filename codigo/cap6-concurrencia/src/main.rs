mod cliente;
mod extraer;

use anyhow::Result;
use extraer::Libro;
use futures::stream::{self, StreamExt, TryStreamExt};
use reqwest::{Client, Url};
use std::time::{Duration, Instant};
use tokio::time::sleep;

const CATALOGO: &str =
    "https://books.toscrape.com/catalogue/";
const PAGINAS: u32 = 50;
const A_LA_VEZ: usize = 4;
const PAUSA: Duration = Duration::from_millis(200);

async fn una_pagina(
    cliente: &Client,
    base: &Url,
    numero: u32,
) -> Result<Vec<Libro>> {
    let url =
        base.join(&format!("page-{numero}.html"))?;
    let html = cliente::bajar(cliente, &url).await?;
    sleep(PAUSA).await;
    Ok(extraer::libros(&html, &url))
}

#[tokio::main]
async fn main() -> Result<()> {
    let cliente = cliente::nuevo()?;
    let base = Url::parse(CATALOGO)?;

    let reloj = Instant::now();
    let paginas: Vec<Vec<Libro>> =
        stream::iter(1..=PAGINAS)
            .map(|numero| {
                una_pagina(&cliente, &base, numero)
            })
            .buffered(A_LA_VEZ)
            .try_collect()
            .await?;

    let libros: Vec<Libro> =
        paginas.into_iter().flatten().collect();
    println!(
        "{} libros de {PAGINAS} páginas en {:.1?}",
        libros.len(),
        reloj.elapsed()
    );
    Ok(())
}
