"""ECV 2025. Ejecutar con Python 3. Genera tablas descriptivas sin microdatos."""
from pathlib import Path
from runpy import run_path
import csv, json
from math import fsum, isclose
from collections import defaultdict

base = Path(__file__).resolve().parent
datos, cortes = run_path(str(base/'03_variables.py'))['crear_variables']()
with (base/'Precios_2025.csv').open(encoding='utf-8-sig') as f:
    zonas = {r['Codigo']:r['Territorio'] for r in csv.DictReader(f,delimiter=';')}
act = {'1':'Trabaja','2':'En paro','3':'Jubilación','4':'Incapacidad permanente',
       '5':'Estudia','6':'Cuidados y hogar','7':'Sin información','8':'Otra inactividad','':'Sin información'}
for x in datos:
    x['territorio'] = zonas[x['region']]
    x['sexo'] = {'1':'Hombres','2':'Mujeres'}[x['sexo']]
    x['empleo'] = act[x['actividad']]
    x['edad'] = x['grupo_edad']
    x['renta'] = x['grupo_renta']

categorias = {
    'PMG8':['No se ha planteado independizarse','No puede pagar el alquiler',
            'No puede afrontar la entrada','No cumple las condiciones hipotecarias',
            'Está ahorrando','Prefiere convivir pudiendo independizarse','Otro motivo'],
    'PMG6':['Precio excesivo','Peor ubicación','Vivienda inadecuada',
            'No cumple los requisitos de alquiler o compra','Otro uso, como inversión','Otra razón']}
tablas = []
def resumir(pregunta, muestra, perfil):
    campo = 'motivo' if pregunta=='PMG8' else 'razon'
    total = fsum(x['peso'] for x in muestra)
    def medida(casos):
        return {'n':len(casos),'porcentaje':100*fsum(x['peso'] for x in casos)/total}
    valores = {nombre:medida([x for x in muestra if x[campo]==str(i)])
               for i,nombre in enumerate(categorias[pregunta],1)}
    assert sum(v['n'] for v in valores.values())==len(muestra)
    assert isclose(sum(v['porcentaje'] for v in valores.values()),100)
    if pregunta=='PMG8':
        principal = medida([x for x in muestra if x['motivo_economico']])
        assert isclose(principal['porcentaje'],sum(v['porcentaje'] for v in list(valores.values())[1:4]))
    else:
        principal = valores['Precio excesivo']
    tablas.append(dict(pregunta=pregunta,perfil=perfil,n=len(muestra),suma_pesos=total,
                       principal=principal,detalle=valores))

for pregunta, filtro in [('PMG8','convivencia_valida'),('PMG6','busqueda_valida')]:
    universo = [x for x in datos if x[filtro]]
    for ocupados in [False,True]:
        if ocupados and pregunta=='PMG6':
            continue
        filas = [x for x in universo if not ocupados or x['trabaja']]
        dimensiones = [(),('edad',),('sexo',),('renta',),('edad','renta'),('edad','sexo')]
        if not ocupados:
            dimensiones += [('empleo',),('territorio',)]
        for dims in dimensiones:
            grupos = defaultdict(list)
            for x in filas:
                grupos[tuple(x[k] for k in dims)].append(x)
            assert sum(map(len,grupos.values()))==len(filas)
            for clave,grupo in sorted(grupos.items()):
                perfil = {'empleo':'Trabaja'} if ocupados else {}
                perfil.update(zip(dims,clave))
                if not ocupados and perfil=={'empleo':'Trabaja'} and pregunta=='PMG8':
                    continue
                resumir(pregunta,grupo,perfil)

notas = ['ECV 2025 | Jóvenes de 18 a 34 años al cierre de 2025. Renta equivalente de 2024.',
         'PMG8: principal motivo económico (2, 3 o 4) entre respuestas válidas de convivientes.',
         'PMG6: precio excesivo entre quienes buscaron en los últimos 12 meses sin mudarse y respondieron.',
         'Cada porcentaje usa PB040 en numerador y denominador del mismo perfil y pregunta.',
         'n = respuestas sin ponderar. Las bases se solapan. Los perfiles pequeños son exploratorios.',
         'Los terciles nacionales se mantienen fijos. Estimaciones descriptivas sin ajuste causal.']
salida = dict(metodo=notas,cortes_euros=list(map(float,cortes)),tablas=tablas)
(base/'04_indicadores.json').write_text(json.dumps(salida,ensure_ascii=False,indent=2),encoding='utf-8')
lineas = notas + ['','Pregunta | Perfil | n válido | n del motivo | % ponderado']
for t in tablas:
    etiqueta = ' / '.join(t['perfil'].values()) or 'España'
    def linea(nombre,v):
        return f"{t['pregunta']} | {nombre} | {t['n']} | {v['n']} | {v['porcentaje']:.2f} %".replace('.',',')
    lineas.append(linea(etiqueta,t['principal']))
    if not t['perfil'] or t['perfil']=={'empleo':'Trabaja'}:
        for nombre,v in t['detalle'].items():
            lineas.append(linea('  '+etiqueta+' - '+nombre,v))
texto = '\n'.join(lineas)
(base/'04_resultados.txt').write_text(texto,encoding='utf-8-sig')
print(texto)
