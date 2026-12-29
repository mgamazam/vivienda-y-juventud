"""Recalcula los seis ficheros de datos de la visualización en un directorio temporal."""
import argparse
import json
import os
from pathlib import Path
from runpy import run_path
from shutil import copyfile
from tempfile import TemporaryDirectory

SCRIPTS = Path(__file__).resolve().parent
DATOS = SCRIPTS.parent / "datos"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ecv", type=Path, help="Carpeta externa con los cuatro ZIP de la ECV")
    parser.add_argument("nuts", type=Path, help="GeoJSON europeo NUTS 2024 de nivel 2")
    parser.add_argument("--actualizar", action="store_true", help="Sustituir los agregados tras validar")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Ejecuta Python sin -O para mantener los controles estadísticos.")
    for entrada in [args.nuts, *(args.ecv / f"ECV_T{k}_2025.zip" for k in "dhrp")]:
        if not entrada.is_file():
            parser.error(f"Falta el fichero {entrada}")
    os.environ["ECV_2025_DIR"] = str(args.ecv.resolve())
    with TemporaryDirectory() as carpeta:
        tmp = Path(carpeta)
        for script in SCRIPTS.glob("[0-9][0-9]_*.py"):
            if script.name != "08_diseno.py":
                copyfile(script, tmp / script.name)
        copyfile(args.nuts, tmp / "05_nuts.geojson")
        copyfile(DATOS / "Precios_2025.csv", tmp / "Precios_2025.csv")
        # La etapa 04 llama a las funciones de 01, 02 y 03.
        for nombre in ("04_indicadores", "05_mapa", "06_datos_web"):
            run_path(str(tmp / (nombre + ".py")), run_name="__main__")
        salida = tmp / "web" / "datos"
        for nombre, destino in [("09_ampliacion", "edades"), ("10_convivencia", "convivencia")]:
            resultado = run_path(str(tmp / (nombre + ".py")))["calcular"]()
            (salida / (destino + ".json")).write_text(
                json.dumps(resultado, ensure_ascii=False, allow_nan=False), encoding="utf8")
        cambios = []
        for nombre in ("indicadores.json", "territorios.json", "mapa.geojson",
                       "fuentes.json", "edades.json", "convivencia.json"):
            nuevo = json.loads((salida / nombre).read_text("utf8"))
            archivo = DATOS / nombre
            if not archivo.exists() or nuevo != json.loads(archivo.read_text("utf8")):
                cambios.append(nombre)
        if cambios and not args.actualizar:
            raise SystemExit("Resultados distintos en " + ", ".join(cambios))
        if args.actualizar:
            for nombre in cambios:
                copyfile(salida / nombre, DATOS / nombre)
            print("Ficheros actualizados", len(cambios))
        else:
            print("Verificación correcta. Coinciden los seis ficheros.")


if __name__ == "__main__":
    main()
