# Documentación de datos — DJ Mixer (TP2)

## Procedencia y licencia
- **Origen:** Conjunto de datos sintético generado específicamente para este trabajo práctico (sin datos reales protegidos ni información sensible).
- **Responsable:** Dante Scarpin.
- **Licencia / condiciones de uso:** Uso académico libre para Programación Orientada a Datos (UCA Rosario, 2026).
- **Fecha de generación:** 2026-12-14.

## Unidad de análisis
Cada fila (en CSV) u objeto (en JSON) representa **una pista musical** identificada de forma única por su código `isrc`.

## Variables, tipos y unidades
| Variable | Tipo esperado | Unidad / Formato | Regla de validez |
| :--- | :--- | :--- | :--- |
| `isrc` | `str` | Código ISO 3901 (12 caracteres: `CCXXXYYNNNNN`) | Obligatorio, patrón `^[A-Z]{2}[A-Z0-9]{3}[0-9]{2}[0-9]{5}$` (normalizado a mayúsculas) y único en el catálogo. |
| `titulo` | `str` | Texto no vacío | Obligatorio, no vacío tras limpiar espacios. |
| `artista` | `str` | Texto no vacío | Obligatorio, no vacío tras limpiar espacios. |
| `genero` | `str` | Texto no vacío | Obligatorio, normalizado (p. ej. capitalización consistente). |
| `bpm` | `int` | Pulsaciones por minuto (`BPM`) | Entero estricto (`type(v) is int`), en rango `[40, 240]`. |
| `duracion` | `str` | `mm:ss` | Patrón `^[0-9]{1,2}:[0-9]{2}$`, con segundos `00..59` y duración total `> 0` segundos. |

## Archivos y equivalencia
- `canciones.csv` y `canciones.json` contienen exactamente las mismas 60 observaciones (pistas válidas + casos con errores y duplicados simulados) para verificar que `FuenteCSV` y `FuenteJSON` producen resultados equivalentes.

## Limitaciones
- Los títulos, artistas y códigos ISRC son ficticios/sintéticos.
- No incluye archivos de audio reales ni metadatos de tonalidad o energía.
