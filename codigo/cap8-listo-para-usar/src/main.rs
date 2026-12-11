mod cliente;
mod extraer;
mod guardar;
mod robots;

use anyhow::{Result, bail};
use clap::Parser;
use extraer::Libro;
use futures::stream::{self, StreamExt, TryStreamExt};
use reqwest::{Client, Url};
use std::path::PathBuf;
use std::time::{Duration, Instant};
use tokio::time::sleep;

const CATALOGO: &str =
    "https://books.toscrape.com/catalogue/";

/// Recolecta el catálogo de books.toscrape.com
#[derive(Parser)]
#[command(version)]
struct Opciones {
    /// Cuántas páginas del catálogo recorrer (hay 50)
    #[arg(long, default_value_t = 50)]
    paginas: u32,

    /// Cuántas peticiones van al mismo tiempo
    #[arg(long, default_value_t = 4)]
    a_la_vez: usize,

    /// Pausa después de cada petición, en milisegundos
    #[arg(long, default_value_t = 200)]
    pausa_ms: u64,

    /// Archivo de salida: .csv o .json
    #[arg(long, default_value = "libros.csv")]
    salida: PathBuf,
}

async fn una_pagina(
    cliente: &Client,
    base: &Url,
    numero: u32,
    pausa: Duration,
) -> Result<Vec<Libro>> {
    let url =
        base.join(&format!("page-{numero}.html"))?;
    let html = cliente::bajar(cliente, &url).await?;
    sleep(pausa).await;
    Ok(extraer::libros(&html, &url))
}

fn resumen(libros: &[Libro]) {
    let precios =
        libros.iter().map(|libro| libro.precio);
    let promedio = precios.clone().sum::<f64>()
        / libros.len() as f64;
    let barato =
        precios.clone().fold(f64::MAX, f64::min);
    let caro = precios.fold(f64::MIN, f64::max);
    let cinco = libros
        .iter()
        .filter(|l| l.estrellas == 5)
        .count();

    println!("Precio promedio: £{promedio:.2}");
    println!("Precios: de £{barato:.2} a £{caro:.2}");
    println!("Con cinco estrellas: {cinco}");
}

#[tokio::main]
async fn main() -> Result<()> {
    let opciones = Opciones::parse();
    let cliente = cliente::nuevo()?;
    let base = Url::parse(CATALOGO)?;
    let pausa =
        Duration::from_millis(opciones.pausa_ms);

    if !robots::revisar(&cliente, &base).await? {
        bail!("robots.txt no permite recorrer {base}");
    }

    let reloj = Instant::now();
    let paginas: Vec<Vec<Libro>> =
        stream::iter(1..=opciones.paginas)
            .map(|n| {
                una_pagina(&cliente, &base, n, pausa)
            })
            .buffered(opciones.a_la_vez)
            .try_collect()
            .await?;

    let libros: Vec<Libro> =
        paginas.into_iter().flatten().collect();
    println!(
        "{} libros de {} páginas en {:.1?}",
        libros.len(),
        opciones.paginas,
        reloj.elapsed()
    );

    if libros.is_empty() {
        bail!("no hay libros: ¿cambió la página?");
    }
    resumen(&libros);
    guardar::guardar(&libros, &opciones.salida)?;
    println!(
        "Guardado en {}",
        opciones.salida.display()
    );
    Ok(())
}
