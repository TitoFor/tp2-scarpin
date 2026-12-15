import csv
import json
import math
from pathlib import Path
import re

CAMPOS_REQUERIDOS = ("isrc", "titulo", "artista", "genero", "bpm", "duracion")
BPM_MIN = 40
BPM_MAX = 240

PATRON_ISRC = re.compile(r"[A-Z]{2}[A-Z0-9]{3}[0-9]{2}[0-9]{5}")
PATRON_DURACION = re.compile(r"[0-9]{1,2}:[0-9]{2}")

def validar_esquema(registros: list[dict]) -> None:
    if not isinstance(registros, list):
        raise ValueError("Los registros deben recibirse como una lista.")

    for indice, fila in enumerate(registros, start=1):
        if not isinstance(fila, dict):
            raise ValueError(f"El registro #{indice} no es un diccionario.")
        faltantes = [c for c in CAMPOS_REQUERIDOS if c not in fila]
        if faltantes:
            raise ValueError(
                f"El registro #{indice} no cumple el esquema; faltan: {', '.join(faltantes)}."
            )


def normalizar_campos(registros: list[dict]) -> list[dict]:
    normalizados = []
    for fila in registros:
        isrc = fila["isrc"].strip().upper() if isinstance(fila["isrc"], str) else ""
        titulo = fila["titulo"].strip() if isinstance(fila["titulo"], str) else ""
        artista = fila["artista"].strip() if isinstance(fila["artista"], str) else ""
        genero = fila["genero"].strip().title() if isinstance(fila["genero"], str) else ""
        duracion = fila["duracion"].strip() if isinstance(fila["duracion"], str) else ""

        normalizados.append(
            {
                "isrc": isrc,
                "titulo": titulo,
                "artista": artista,
                "genero": genero,
                "bpm": fila["bpm"],
                "duracion": duracion,
            }
        )
    return normalizados

def _parsear_bpm(valor: object) -> int | None:
    if type(valor) is int:
        bpm = valor
    elif isinstance(valor, str) and re.fullmatch(r"-?[0-9]+", valor.strip()):
        bpm = int(valor.strip())
    else:
        return None

    if BPM_MIN <= bpm <= BPM_MAX:
        return bpm
    return None

def _parsear_duracion_segundos(texto: str) -> int | None:
    if not PATRON_DURACION.fullmatch(texto):
        return None

    minutos_str, segundos_str = texto.split(":")
    minutos = int(minutos_str)
    segundos = int(segundos_str)

    if not (0 <= segundos <= 59):
        return None

    total = minutos * 60 + segundos
    return total if total > 0 else None

def limpiar_datos(registros: list[dict]) -> tuple[list[dict], list[dict]]:
    validos: list[dict] = []
    rechazos: list[dict] = []
    isrc_vistos: set[str] = set()

    for indice, fila in enumerate(registros, start=1):
        motivos: list[str] = []

        if not PATRON_ISRC.fullmatch(fila["isrc"]):
            motivos.append("ISRC con formato inválido")
        elif fila["isrc"] in isrc_vistos:
            motivos.append("ISRC duplicado")

        if not fila["titulo"]:
            motivos.append("título vacío o faltante")
        if not fila["artista"]:
            motivos.append("artista vacío o faltante")
        if not fila["genero"]:
            motivos.append("género vacío o faltante")

        bpm = _parsear_bpm(fila["bpm"])
        if bpm is None:
            motivos.append(f"BPM inválido o fuera de rango ({BPM_MIN}-{BPM_MAX})")

        duracion_seg = _parsear_duracion_segundos(fila["duracion"])
        if duracion_seg is None:
            motivos.append("duración inválida (se espera mm:ss > 00:00 con ss <= 59)")

        if motivos:
            rechazos.append(
                {
                    "registro": indice,
                    "isrc": fila["isrc"] or "(vacío)",
                    "titulo": fila["titulo"] or "(vacío)",
                    "motivo": "; ".join(motivos),
                }
            )
            continue

        isrc_vistos.add(fila["isrc"])
        validos.append(
            {
                "isrc": fila["isrc"],
                "titulo": fila["titulo"],
                "artista": fila["artista"],
                "genero": fila["genero"],
                "bpm": bpm,
                "duracion": fila["duracion"],
                "duracion_seg": duracion_seg,
            }
        )

    return validos, rechazos

def formatear_mm_ss(total_segundos: int) -> str:
    minutos, segundos = divmod(total_segundos, 60)
    return f"{minutos:02d}:{segundos:02d}"


class Setlist:

    def __init__(self, limite_minutos: int) -> None:
        if type(limite_minutos) is not int or limite_minutos <= 0:
            raise ValueError("El límite de duración debe ser un entero positivo en minutos.")
        self.limite_minutos = limite_minutos
        self.limite_segundos = limite_minutos * 60
        self._pistas: list[dict] = []
        self._isrc_incluidos: set[str] = set()
        self._duracion_total_seg = 0

    def agregar_pista(self, pista: dict) -> bool:
        isrc = pista["isrc"]
        duracion_seg = pista["duracion_seg"]

        if isrc in self._isrc_incluidos:
            return False
        if self._duracion_total_seg + duracion_seg > self.limite_segundos:
            return False

        self._pistas.append(dict(pista))
        self._isrc_incluidos.add(isrc)
        self._duracion_total_seg += duracion_seg
        return True

    def pistas(self) -> list[dict]:
        return [dict(p) for p in self._pistas]

    def duracion_total_seg(self) -> int:
        return self._duracion_total_seg

    def tiempo_restante_seg(self) -> int:
        return self.limite_segundos - self._duracion_total_seg

    def bpm_promedio(self) -> float | None:
        if not self._pistas:
            return None
        return sum(p["bpm"] for p in self._pistas) / len(self._pistas)

    def resumen(self) -> dict:
        promedio = self.bpm_promedio()
        return {
            "cantidad_pistas": len(self._pistas),
            "limite_minutos": self.limite_minutos,
            "duracion_total_seg": self._duracion_total_seg,
            "duracion_total": formatear_mm_ss(self._duracion_total_seg),
            "tiempo_restante": formatear_mm_ss(self.tiempo_restante_seg()),
            "bpm_promedio": round(promedio, 2) if promedio is not None else None,
            "generos": sorted({p["genero"] for p in self._pistas}),
        }

def filtrar_pistas(
    pistas: list[dict],
    genero: str | None = None,
    artista: str | None = None,
    bpm_min: int | None = None,
    bpm_max: int | None = None,
) -> list[dict]:
    if bpm_min is not None and type(bpm_min) is not int:
        raise ValueError("bpm_min debe ser un entero.")
    if bpm_max is not None and type(bpm_max) is not int:
        raise ValueError("bpm_max debe ser un entero.")
    if bpm_min is not None and bpm_max is not None and bpm_min > bpm_max:
        raise ValueError("bpm_min no puede ser mayor que bpm_max.")

    genero_norm = genero.strip().lower() if genero else None
    artista_norm = artista.strip().lower() if artista else None

    resultado = []
    for pista in pistas:
        if genero_norm and pista["genero"].lower() != genero_norm:
            continue
        if artista_norm and artista_norm not in pista["artista"].lower():
            continue
        if bpm_min is not None and pista["bpm"] < bpm_min:
            continue
        if bpm_max is not None and pista["bpm"] > bpm_max:
            continue
        resultado.append(dict(pista))
    return resultado

def armar_setlist(
    pistas: list[dict],
    limite_minutos: int,
    genero: str | None = None,
    artista: str | None = None,
    bpm_min: int | None = None,
    bpm_max: int | None = None,
) -> Setlist:
    candidatas = filtrar_pistas(
        pistas,
        genero=genero,
        artista=artista,
        bpm_min=bpm_min,
        bpm_max=bpm_max,
    )

    candidatas.sort(key=lambda p: (p["bpm"], p["duracion_seg"], p["isrc"]))

    setlist = Setlist(limite_minutos)

    for pista in candidatas:
        setlist.agregar_pista(pista)
    return setlist

def verificar_setlist(setlist: Setlist) -> None:
    pistas = setlist.pistas()
    isrcs = [p["isrc"] for p in pistas]

    if len(isrcs) != len(set(isrcs)):
        raise ValueError("El setlist contiene códigos ISRC duplicados.")
    if setlist.duracion_total_seg() > setlist.limite_segundos:
        raise ValueError("El setlist excede el límite de tiempo permitido.")
    promedio = setlist.bpm_promedio()
    if promedio is not None and not math.isfinite(promedio):
        raise ValueError("El BPM promedio no es un número finito válido.")

def guardar_resultado(setlist: Setlist, ruta_salida: Path | str) -> None:
    ruta = Path(ruta_salida)
    ruta.parent.mkdir(parents=True, exist_ok=True)

    contenido = {
        "resumen": setlist.resumen(),
        "pistas": setlist.pistas(),
    }

    with ruta.open(mode="w", encoding="utf-8") as archivo:
        json.dump(contenido, archivo, ensure_ascii=False, indent=2, allow_nan=False)

def guardar_rechazos(rechazos: list[dict], ruta_rechazos: Path | str) -> None:
    ruta = Path(ruta_rechazos)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    campos = ["registro", "isrc", "titulo", "motivo"]

    with ruta.open(mode="w", encoding="utf-8", newline="") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=campos)
        escritor.writeheader()
        escritor.writerows(rechazos)