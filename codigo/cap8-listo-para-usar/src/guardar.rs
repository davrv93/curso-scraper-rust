use crate::extraer::Libro;
use anyhow::{Result, bail};
use std::fs::File;
use std::path::Path;

fn a_csv(libros: &[Libro], ruta: &Path) -> Result<()> {
    let mut escritor = csv::Writer::from_path(ruta)?;
    for libro in libros {
        escritor.serialize(libro)?;
    }
    escritor.flush()?;
    Ok(())
}

fn a_json(libros: &[Libro], ruta: &Path) -> Result<()> {
    let archivo = File::create(ruta)?;
    serde_json::to_writer_pretty(archivo, libros)?;
    Ok(())
}

pub fn guardar(
    libros: &[Libro],
    ruta: &Path,
) -> Result<()> {
    let extension =
        ruta.extension().and_then(|e| e.to_str());
    match extension {
        Some("csv") => a_csv(libros, ruta),
        Some("json") => a_json(libros, ruta),
        _ => bail!(
            "la salida debe terminar en .csv o .json"
        ),
    }
}
