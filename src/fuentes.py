"""Módulo de lectura de fuentes de datos (CSV y JSON) para DJ Mixer."""

from abc import ABC, abstractmethod
import csv
import json
from pathlib import Path


class FuenteDatos(ABC):
    """Contrato común para lectores de catálogos de pistas musicales."""

    @abstractmethod
    def cargar(self, ruta: Path | str) -> list[dict]:
        """Lee un archivo y devuelve una lista homogénea de diccionarios.

        Debe propagar una excepción clara si el archivo no existe, no puede
        leerse o su estructura raíz es inválida.
        """
        raise NotImplementedError


class FuenteCSV(FuenteDatos):
    """Lector de catálogos de pistas en formato CSV (UTF-8)."""

    def cargar(self, ruta: Path | str) -> list[dict]:
        """Carga registros desde un archivo CSV con encabezados."""
        ruta_path = Path(ruta)
        with ruta_path.open(mode="r", encoding="utf-8", newline="") as archivo:
            lector = csv.DictReader(archivo, strict=True)
            if not lector.fieldnames:
                raise ValueError(
                    f"El archivo CSV '{ruta_path}' está vacío o no tiene encabezados."
                )
            return [dict(fila) for fila in lector]


class FuenteJSON(FuenteDatos):
    """Lector de catálogos de pistas en formato JSON (UTF-8)."""

    def cargar(self, ruta: Path | str) -> list[dict]:
        """Carga registros desde un archivo JSON que contiene una lista de objetos."""
        ruta_path = Path(ruta)
        with ruta_path.open(mode="r", encoding="utf-8") as archivo:
            datos = json.load(archivo)

        if not isinstance(datos, list):
            raise ValueError(
                f"El archivo JSON '{ruta_path}' debe contener una lista en la raíz."
            )

        for indice, elemento in enumerate(datos, start=1):
            if not isinstance(elemento, dict):
                raise ValueError(
                    f"El elemento #{indice} del JSON '{ruta_path}' debe ser un objeto."
                )

        return datos
