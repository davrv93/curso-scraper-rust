use anyhow::Result;
use std::time::Duration;

const INICIO: &str = "https://books.toscrape.com/";

#[tokio::main]
async fn main() -> Result<()> {
    let cliente = reqwest::Client::builder()
        .user_agent("recolector/0.1 (curso de Rust)")
        .timeout(Duration::from_secs(10))
        .build()?;

    let respuesta = cliente.get(INICIO).send().await?;
    println!("Estado: {}", respuesta.status());

    let html =
        respuesta.error_for_status()?.text().await?;
    println!("Recibí {} bytes de HTML", html.len());
    Ok(())
}
