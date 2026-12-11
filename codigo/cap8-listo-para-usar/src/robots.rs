use anyhow::Result;
use reqwest::{Client, StatusCode, Url};

/// Lee las reglas para todos (`User-agent: *`)
/// y dice si la ruta está permitida.
pub fn permite(robots: &str, ruta: &str) -> bool {
    let mut para_todos = false;
    for linea in robots.lines() {
        let linea = linea
            .split('#')
            .next()
            .unwrap_or("")
            .trim();
        let Some((clave, valor)) =
            linea.split_once(':')
        else {
            continue;
        };
        let valor = valor.trim();
        match clave.trim().to_lowercase().as_str() {
            "user-agent" => para_todos = valor == "*",
            "disallow"
                if para_todos && !valor.is_empty() =>
            {
                if ruta.starts_with(valor) {
                    return false;
                }
            }
            _ => {}
        }
    }
    true
}

pub async fn revisar(
    cliente: &Client,
    inicio: &Url,
) -> Result<bool> {
    let url = inicio.join("/robots.txt")?;
    let respuesta = cliente.get(url).send().await?;
    if respuesta.status() == StatusCode::NOT_FOUND {
        println!("robots.txt: no existe, sin reglas");
        return Ok(true);
    }
    let reglas =
        respuesta.error_for_status()?.text().await?;
    Ok(permite(&reglas, inicio.path()))
}

#[cfg(test)]
mod pruebas {
    use super::permite;

    const REGLAS: &str =
        "User-agent: *\nDisallow: /privado/\n";

    #[test]
    fn respeta_lo_prohibido() {
        assert!(!permite(
            REGLAS,
            "/privado/clientes.html"
        ));
        assert!(permite(
            REGLAS,
            "/catalogue/page-1.html"
        ));
    }

    #[test]
    fn sin_reglas_todo_permitido() {
        assert!(permite("", "/catalogue/page-1.html"));
    }
}
