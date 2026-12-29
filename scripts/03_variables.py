"""Variables para la ECV 2025. Ejecutar con Python 3. Solo se guardan agregados."""
from decimal import Decimal
from pathlib import Path
from runpy import run_path

base = Path(__file__).resolve().parent
preparar = run_path(str(base / '02_calidad.py'))['preparar_jovenes']
grupos = ('Inferior', 'Intermedio', 'Superior')

def terciles(datos):
    # Cuantil empírico: primer valor que alcanza la fracción de peso acumulado.
    pares = sorted((x['renta_equivalente'], Decimal(str(x['peso']))) for x in datos
                   if x['renta_equivalente'] is not None and x['peso'] > 0)
    total = sum(w for _, w in pares)
    acumulado = 0
    cortes = []
    for valor, peso in pares:
        acumulado += peso
        while len(cortes) < 2 and 3 * acumulado >= (len(cortes)+1) * total:
            cortes.append(valor)
    if len(cortes) != 2 or cortes[0] == cortes[1]:
        raise ValueError('No hay dos cortes distintos para formar los tres grupos')
    return tuple(cortes)

def crear_variables():
    datos = [x for x in preparar() if x['peso'] > 0]
    cortes = terciles(datos)
    for x in datos:
        renta = x['renta_equivalente']
        x['grupo_renta'] = None if renta is None else grupos[sum(renta > c for c in cortes)]
        x['grupo_edad'] = '18-25' if x['edad'] <= 25 else '26-34'
        # Se conserva trabaja (PL032) del paso 2, además del código laboral original.
        x['motivo_economico'] = x['motivo'] in ('2','3','4') if x['convivencia_valida'] else None
        x['barrera_compra'] = x['motivo'] in ('3','4') if x['convivencia_valida'] else None
        x['barrera_alquiler'] = x['motivo']=='2' if x['convivencia_valida'] else None
        x['precio_excesivo'] = x['razon']=='1' if x['busqueda_valida'] else None
    return datos, cortes

def numero(n):
    return format(n, ',.2f').translate(str.maketrans(',.', '.,'))

if __name__ == '__main__':
    datos, cortes = crear_variables()
    total = sum(x['peso'] for x in datos)
    filas = ['ECV 2025 | Jóvenes de 18 a 34 años al cierre de 2025',
             f'Muestra con PB040 positivo: {len(datos)} personas.',
             'Renta anual de 2024 por unidad de consumo (HY020 / HX240).',
             'Terciles nacionales de jóvenes ponderados por PB040 antes de filtrar.',
             'Cada corte pertenece al tramo inferior. Los empates permanecen juntos.',
             'Cortes en euros (solo se redondean al mostrar): ' + ' y '.join(map(numero,cortes)),
             '', 'Grupo | Personas | % ponderado | PMG8 válidas | PMG6 válidas']
    for g in (*grupos, None):
        parte = [x for x in datos if x['grupo_renta']==g]
        porcentaje = 100*sum(x['peso'] for x in parte)/total
        filas.append(f"{g or 'Sin renta informada'} | {len(parte)} | {numero(porcentaje)} | "
                     f"{sum(x['convivencia_valida'] for x in parte)} | {sum(x['busqueda_valida'] for x in parte)}")
    for i,c in enumerate(cortes,1):
        antes = sum(x['peso'] for x in datos if x['renta_equivalente'] is not None and x['renta_equivalente'] < c)
        hasta = antes + sum(x['peso'] for x in datos if x['renta_equivalente']==c)
        validos = sum(x['peso'] for x in datos if x['renta_equivalente'] is not None)
        assert antes < validos*i/3 <= hasta
    assert all((x['motivo_economico'] is None)==(not x['convivencia_valida']) for x in datos)
    assert all(x['motivo_economico']==(x['barrera_compra'] or x['barrera_alquiler']) for x in datos)
    filas += ['', 'Edad: 18-25 y 26-34. Trabaja: PL032=1, sin información si vacío o 7.',
              'PMG8: alquiler (2), compra (3 o 4). El ahorro (5) queda separado.',
              'PMG6: precio excesivo (1) entre búsquedas válidas sin mudanza.',
              'Las respuestas no aplicables o ausentes quedan sin clasificar.',
              'Los recuentos son muestrales. Las dos preguntas pueden compartir personas.']
    informe = '\n'.join(filas)
    (base/'03_resumen_variables.txt').write_text(informe,encoding='utf-8-sig')
    print(informe)
