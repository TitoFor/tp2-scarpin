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