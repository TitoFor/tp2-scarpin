import json
import math
from pathlib import Path
import tempfile
import unittest

from src.fuentes import FuenteCSV, FuenteJSON
from src.pipeline import (
    Setlist,
    armar_setlist,
    guardar_rechazos,
    guardar_resultado,
    limpiar_datos,
    normalizar_campos,
    validar_esquema,
    verificar_setlist,
)


class TestDJMixer(unittest.TestCase):
    def test_caso_normal_limpieza_y_setlist(self) -> None:
        crudos = [
            {
                "isrc": " arabc2400001 ",
                "titulo": "Pista Uno",
                "artista": "DJ A",
                "genero": "house",
                "bpm": "120",
                "duracion": "04:00",
            },
            {
                "isrc": "USXYZ2400002",
                "titulo": "Pista Dos",
                "artista": "DJ B",
                "genero": "House",
                "bpm": 130,
                "duracion": "05:00",
            },
        ]
        validar_esquema(crudos)
        validos, rechazos = limpiar_datos(normalizar_campos(crudos))

        self.assertEqual(len(validos), 2)
        self.assertEqual(len(rechazos), 0)

        setlist = armar_setlist(validos, limite_minutos=10, genero="House")
        verificar_setlist(setlist)
        resumen = setlist.resumen()

        self.assertEqual(resumen["cantidad_pistas"], 2)
        self.assertEqual(resumen["duracion_total_seg"], 540)
        self.assertTrue(math.isclose(setlist.bpm_promedio(), 125.0))

    def test_entradas_invalidas_y_limites(self) -> None:
        crudos = [
            {
                "isrc": "ARABC2400001",
                "titulo": "Válida",
                "artista": "DJ A",
                "genero": "House",
                "bpm": 124,
                "duracion": "04:00",
            },
            {
                "isrc": "ARABC2400001",
                "titulo": "Duplicada",
                "artista": "DJ A",
                "genero": "House",
                "bpm": 124,
                "duracion": "04:00",
            },
            {
                "isrc": "MAL-123",
                "titulo": "ISRC Malo",
                "artista": "DJ B",
                "genero": "Pop",
                "bpm": True,
                "duracion": "03:75",
            },
            {
                "isrc": "USERR2400004",
                "titulo": "Duración Cero",
                "artista": "DJ C",
                "genero": "Pop",
                "bpm": 110,
                "duracion": "00:00",
            },
        ]
        validos, rechazos = limpiar_datos(normalizar_campos(crudos))

        self.assertEqual(len(validos), 1)
        self.assertEqual(len(rechazos), 3)
        self.assertIn("duplicado", rechazos[0]["motivo"].lower())
        self.assertIn("isrc", rechazos[1]["motivo"].lower())
        self.assertIn("bpm", rechazos[1]["motivo"].lower())
        self.assertIn("duración", rechazos[1]["motivo"].lower())

        with self.assertRaises(ValueError):
            Setlist(0)

        setlist_vacio = armar_setlist(validos, limite_minutos=10, genero="Techno")
        self.assertEqual(setlist_vacio.resumen()["cantidad_pistas"], 0)
        self.assertIsNone(setlist_vacio.bpm_promedio())

    def test_propiedades_invariantes_y_equivalencia_csv_json(self) -> None:
        """Comprueba equivalencia exacta CSV vs JSON y propiedades del setlist."""
        raiz = Path(__file__).resolve().parent.parent
        datos_csv = FuenteCSV().cargar(raiz / "data" / "canciones.csv")
        datos_json = FuenteJSON().cargar(raiz / "data" / "canciones.json")

        val_csv, rec_csv = limpiar_datos(normalizar_campos(datos_csv))
        val_json, rec_json = limpiar_datos(normalizar_campos(datos_json))

        self.assertEqual(len(val_csv), 52)
        self.assertEqual(len(rec_csv), 8)
        self.assertEqual(val_csv, val_json)
        self.assertEqual(rec_csv, rec_json)

        set_csv = armar_setlist(val_csv, limite_minutos=20, bpm_min=115, bpm_max=135)
        set_json = armar_setlist(val_json, limite_minutos=20, bpm_min=115, bpm_max=135)

        verificar_setlist(set_csv)
        self.assertEqual(set_csv.pistas(), set_json.pistas())
        self.assertLessEqual(set_csv.duracion_total_seg(), 20 * 60)

        with tempfile.TemporaryDirectory() as tmpdir:
            ruta_out = Path(tmpdir) / "setlist.json"
            ruta_rec = Path(tmpdir) / "rechazos.csv"
            guardar_resultado(set_csv, ruta_out)
            guardar_rechazos(rec_csv, ruta_rec)

            # Idempotencia al re-ejecutar sobre la misma ruta
            guardar_resultado(set_csv, ruta_out)
            exportado = json.loads(ruta_out.read_text(encoding="utf-8"))
            self.assertEqual(len(exportado["pistas"]), len(set_csv.pistas()))
            self.assertTrue(ruta_rec.exists())

    def test_falla_fatal_archivo_inexistente(self) -> None:
        with self.assertRaises(FileNotFoundError):
            FuenteCSV().cargar("data/no_existe.csv")


if __name__ == "__main__":
    unittest.main()