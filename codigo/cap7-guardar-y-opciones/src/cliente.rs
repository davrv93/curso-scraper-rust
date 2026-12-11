use anyhow::Result;
use reqwest::{Client, Url};
use std::time::Duration;
use tokio::time::sleep;

const INTENTOS: u32 = 3;

pub fn nuevo() -> Result<Client> {
    let cliente = Client::builder()
        .user_agent("recolector/0.1 (curso de Rust)")
        .timeout(Duration::from_secs(10))
        .build()?;
    Ok(cliente)
}

async fn pedir(
    cliente: &Client,
    url: &Url,
) -> reqwest::Result<String> {
    let respuesta =
        cliente.get(url.clone()).send().await?;
    respuesta.error_for_status()?.text().await
}

/// Un 404 no mejora por insistir; un corte de red, sí.
fn vale_reintentar(error: &reqwest::Error) -> bool {
    match error.status() {
        Some(estado) => estado.is_server_error(),
        None => true,
    }
}

pub async fn bajar(
    cliente: &Client,
    url: &Url,
) -> Result<String> {
    let mut espera = Duration::from_millis(500);
    let mut intento = 1;
    loop {
        match pedir(cliente, url).await {
            Ok(html) => return Ok(html),
            Err(error)
                if intento < INTENTOS
                    && vale_reintentar(&error) =>
            {
                eprintln!("  reintento en {espera:?}");
                sleep(espera).await;
                espera *= 2;
                intento += 1;
            }
            Err(error) => return Err(error.into()),
        }
    }
}
