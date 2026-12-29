"""ECV 2025. Ejecutar con Python 3. Los microdatos se procesan en memoria."""
import csv
import io
import zipfile
from pathlib import Path
from collections import Counter

base = Path(__file__).resolve().parent
import os
fuente = Path(os.environ["ECV_2025_DIR"])

def leer(letra, campos):
    with zipfile.ZipFile(fuente / f"ECV_T{letra}_2025.zip") as z:
        nombre, = [n for n in z.namelist() if n.lower().endswith(".csv")]
        with io.TextIOWrapper(z.open(nombre), encoding="utf-8-sig") as f:
            for fila in csv.DictReader(f):
                yield tuple(fila[c].strip() for c in campos.split())

def indice(letra, campos):
    resultado = {}
    for clave, *datos in leer(letra, campos):
        if int(clave) in resultado:
            raise ValueError(f"Clave duplicada en T{letra}")
        resultado[int(clave)] = datos
    return resultado

def preparar():
    regiones = indice("d", "DB030 DB040")
    hogares = indice("h", "HB030 HY020 HB120 HS120 HH021 HH060 HX240")
    personas = indice("r", "RB030")
    detalles = indice("p", "PB030 PB140 PB040 PB150 PL032 PMG8 PMG4 PMG5 PMG6 PMG3")
    if regiones.keys() != hogares.keys() or not detalles.keys() <= personas.keys():
        raise ValueError("Hay identificadores sin correspondencia")
    jovenes = []
    for clave, (anio, peso, sexo, trabajo, motivo, misma, busca, razon, pago) in detalles.items():
        # Los dos últimos dígitos identifican a la persona dentro del hogar.
        hogar = clave // 100
        region, = regiones[hogar]
        renta, miembros, fin_mes, tenencia, alquiler, unidades = hogares[hogar]
        edad = 2025 - int(anio)
        if not 18 <= edad <= 34:
            continue
        convivencia = motivo in set("1234567")
        busqueda = misma == "1" and busca == "1" and razon in set("123456")
        jovenes.append(dict(region=region, edad=edad, peso=float(peso), sexo=sexo,
            actividad=trabajo, renta=renta, miembros=miembros, fin_mes=fin_mes,
            tenencia=tenencia, alquiler=alquiler, pago=pago, motivo=motivo,
            unidades=unidades, misma=misma, busca=busca,
            razon=razon, convivencia_valida=convivencia, busqueda_valida=busqueda))
    return jovenes, len(hogares), len(personas), len(detalles)

if __name__ == "__main__":
    datos, h, r, p = preparar()
    a = [x for x in datos if x["convivencia_valida"]]
    b = [x for x in datos if x["busqueda_valida"]]
    resumen = {
        "Hogares únicos": h, "Personas en el fichero básico": r,
        "Personas en el fichero detallado": p, "Jóvenes de 18 a 34 años": len(datos),
        "Hogares con jóvenes (recuento único)":len(set(int(k)//100 for k,y in leer("p","PB030 PB140") if 18<=2025-int(y)<=34)),
        "Jóvenes con peso positivo":sum(x["peso"]>0 for x in datos),
        "Respuestas válidas sobre convivencia (PMG8)":len(a),
        "De ellas, personas que trabajan":sum(x["actividad"]=="1" for x in a),
        "Búsqueda sin mudanza con motivo válido (PMG4 a PMG6)":len(b),
        "Personas presentes en ambos grupos":sum(x["busqueda_valida"] for x in a),
        "Territorios observados":len(Counter(x["region"] for x in datos))}
    texto = "ECV 2025 | Control de la muestra sin ponderar\n\n" + "\n".join(f"{k}: {v}" for k,v in resumen.items())
    texto += "\n\nEdad al 31/12/2025. Los grupos se solapan. Una respuesta vacía en PMG8 no demuestra emancipación.\n"
    (base / "01_control_muestra.txt").write_text(texto,encoding="utf-8-sig")
    print(texto)
