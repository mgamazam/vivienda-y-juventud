"""Ejecutar tras 01–05. Publica únicamente agregados y geometrías locales."""
import json
from pathlib import Path
from math import isclose
base = Path(__file__).resolve().parent
out = base/'web'/'datos'
out.mkdir(parents=True, exist_ok=True)
def cargar(nombre):
    return json.loads((base/nombre).read_text(encoding='utf8'))
def guardar(nombre,obj):
    (out/nombre).write_text(json.dumps(obj,ensure_ascii=False,allow_nan=False,separators=(',',':')),encoding='utf8')
ind = cargar('04_indicadores.json')
zonas = cargar('05_territorios.json')
geo = cargar('05_mapa.geojson')
assert len(geo['features'])==19 and {f['id'] for f in geo['features']}==set(zonas)-{'ES'}
for f in geo['features']:
    f['properties']={'codigo':f['id'],'nombre':zonas[f['id']]['nombre']}
for q in ('PMG8','PMG6'):
    assert sum(d[q]['n'] for k,d in zonas.items() if k!='ES')==zonas['ES'][q]['n']
    for k,d in zonas.items():
        perfil={} if k=='ES' else {'territorio':d['nombre']}
        t,=[t for t in ind['tablas'] if t['pregunta']==q and t['perfil']==perfil]
        assert t['n']==d[q]['n'] and isclose(t['principal']['porcentaje'],d[q]['porcentaje'])
        if q=='PMG6' and k!='ES':
            del d[q]
# La búsqueda sin mudanza se presenta a escala nacional por la escasa muestra regional.
ind['tablas']=[t for t in ind['tablas'] if 'territorio' not in t['perfil'] and t['n']>=50]
for t in ind['tablas']:
    assert sum(v['n'] for v in t['detalle'].values())==t['n']
    assert isclose(sum(v['porcentaje'] for v in t['detalle'].values()),100)
    del t['suma_pesos']
ind['metodo'].append('Perfiles nacionales con al menos 50 respuestas por pregunta. Criterio editorial, no garantía estadística. Los territorios se consultan por separado en territorios.json.')
guardar('indicadores.json',ind)
guardar('territorios.json',zonas)
guardar('mapa.geojson',geo)
guardar('fuentes.json',dict(ecv='https://www.ine.es/dyngs/Prensa/m3ECV2025.htm',
    compra='https://www.registradores.org/documents/33383/148210/ERI%2BAnuario%2B2025.pdf/f15ee835-3246-6132-11d0-6495dfeee415?t=1774598855046#page=25',
    alquiler='Mediana mensual en euros. ECV 2025, HH021=3, HH060 positivo y peso de hogar DB090 positivo.',
    simulacion='Media de compra en euros/m² por superficie. Entrada porcentual. Meses de ahorro necesarios tras descontar los ahorros iniciales, con una o dos aportaciones mensuales, sin gastos, intereses ni cambios de precio.',
    cartografia=geo['fuente'],credito=geo['credito'],condiciones='https://ec.europa.eu/eurostat/en/web/gisco/geodata/statistical-units'))
print(len(ind['tablas']), 'perfiles por pregunta en conjunto;',len(zonas),'fichas incluida España')
