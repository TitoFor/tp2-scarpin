import argparse
import json
from pathlib import Path
import sys

from src.fuentes import FuenteCSV, FuenteDatos, FuenteJSON
from src.pipeline import (
    armar_setlist,
    guardar_rechazos,
    guardar_resultado,
    limpiar_datos,
    normalizar_campos,
    validar_esquema,
    verificar_setlist,
)


def seleccionar_fuente(ruta: Path, formato: str | None = None) -> FuenteDatos:
    ext = formato.lower() if formato else ruta.suffix.lower().lstrip(".")
    if ext == "csv":
        return FuenteCSV()
    if ext == "json":
        return FuenteJSON()
    raise ValueError(f"Formato no soportado: '{ext}'. Use 'csv' o 'json'.")


def construir_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="DJ Mixer: limpia un catálogo de pistas y arma un setlist reproducible."
    )
    parser.add_argument(
        "--entrada",
        default="data/canciones.csv",
        help="Ruta al archivo de entrada CSV o JSON (por defecto: data/canciones.csv).",
    )
    parser.add_argument(
        "--formato",
        choices=("csv", "json"),
        default=None,
        help="Formato del archivo de entrada (si se omite, se infiere por extensión).",
    )
    parser.add_argument(
        "--limite",
        type=int,
        default=20,
        help="Duración máxima del setlist en minutos (entero > 0, por defecto: 20).",
    )
    parser.add_argument("--genero", default=None, help="Filtrar por género musical.")
    parser.add_argument("--artista", default=None, help="Filtrar por texto en artista.")
    parser.add_argument("--bpm-min", type=int, default=None, help="BPM mínimo permitido.")
    parser.add_argument("--bpm-max", type=int, default=None, help="BPM máximo permitido.")
    parser.add_argument(
        "--salida",
        default="outputs/setlist.json",
        help="Ruta de salida JSON para el setlist (por defecto: outputs/setlist.json).",
    )
    parser.add_argument(
        "--rechazos",
        default="outputs/rechazos.csv",
        help="Ruta de salida CSV para pistas rechazadas (por defecto: outputs/rechazos.csv).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = construir_parser()
    args = parser.parse_args(argv)
    ruta_entrada = Path(args.entrada)

    try:
        fuente = seleccionar_fuente(ruta_entrada, args.formato)
        registros = fuente.cargar(ruta_entrada)
        validar_esquema(registros)
        registros_norm = normalizar_campos(registros)
        validos, rechazos = limpiar_datos(registros_norm)
        setlist = armar_setlist(
            validos,
            limite_minutos=args.limite,
            genero=args.genero,
            artista=args.artista,
            bpm_min=args.bpm_min,
            bpm_max=args.bpm_max,
        )
        verificar_setlist(setlist)
        guardar_resultado(setlist, args.salida)
        guardar_rechazos(rechazos, args.rechazos)
    except (FileNotFoundError, PermissionError, ValueError, json.JSONDecodeError, OSError) as exc:
        print(f"Error al procesar '{ruta_entrada}': {exc}", file=sys.stderr)
        return 1

    resumen = setlist.resumen()
    print(f"Catálogo procesado: {len(validos)} pistas válidas, {len(rechazos)} rechazadas.")
    if resumen["cantidad_pistas"] == 0:
        print("Resultado: sin pistas coincidentes para los filtros indicados.")
    else:
        print(
            f"Setlist generado: {resumen['cantidad_pistas']} pistas | "
            f"Duración: {resumen['duracion_total']} / {resumen['limite_minutos']:02d}:00 min | "
            f"BPM promedio: {resumen['bpm_promedio']} BPM"
        )
    print(f"Salidas guardadas en '{args.salida}' y '{args.rechazos}'.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())