from abc import ABC, abstractmethod
import csv
import json
from pathlib import Path


class FuenteDatos(ABC):

    @abstractmethod
    def cargar(self, ruta: Path | str) -> list[dict]:
        raise NotImplementedError


class FuenteCSV(FuenteDatos):

    def cargar(self, ruta: Path | str) -> list[dict]:
        ruta_path = Path(ruta)
        with ruta_path.open(mode="r", encoding="utf-8", newline="") as archivo:
            lector = csv.DictReader(archivo, strict=True)
            if not lector.fieldnames:
                raise ValueError(
                    f"El archivo CSV '{ruta_path}' está vacío o no tiene encabezados."
                )
            return [dict(fila) for fila in lector]


class FuenteJSON(FuenteDatos):

    def cargar(self, ruta: Path | str) -> list[dict]:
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
