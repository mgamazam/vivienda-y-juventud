"""Python 3. Genera el mapa, los datos territoriales y los indicadores territoriales."""
import csv, json, statistics
from pathlib import Path
from runpy import run_path
from collections import defaultdict
from decimal import Decimal
base = Path(__file__).resolve().parent
url = 'https://gisco-services.ec.europa.eu/distribution/v2/nuts/geojson/NUTS_RG_03M_2024_4326_LEVL_2.geojson'
def leer(nombre):
    return json.loads((base/nombre).read_text(encoding='utf-8-sig'))
def guardar(nombre,obj):
    (base/nombre).write_text(json.dumps(obj,ensure_ascii=False,allow_nan=False),encoding='utf8')
geo = base/'05_nuts.geojson'
figuras=[f for f in leer(geo.name)['features'] if f['properties']['CNTR_CODE']=='ES']
codigos={f['properties']['NUTS_ID'] for f in figuras}
assert len(figuras)==len(codigos)==19
tablas=leer('04_indicadores.json')['tablas']
with (base/'Precios_2025.csv').open(encoding='utf-8-sig') as archivo:
    precios=list(csv.DictReader(archivo,delimiter=';'))
assert len(precios)==20 and {r['Codigo'] for r in precios}==codigos|{'ES'}
# Recalcular alquiler por hogar, sin repetirlo por cada joven.
m=run_path(str(base/'01_preparar.py'))
reg=m['indice']('d','DB030 DB040 DB090')
alquileres=defaultdict(list)
for h,ten,importe in m['leer']('h','HB030 HH021 HH060'):
    zona,peso=reg[int(h)]
    if ten=='3' and importe and Decimal(importe)>0 and Decimal(peso)>0:
        for k in (zona,'ES'):
            alquileres[k].append((Decimal(importe),Decimal(peso)))
def mediana(pares):
    total=sum(w for _,w in pares)
    acum=0
    for valor,w in sorted(pares):
        acum+=w
        if 2*acum>=total:
            return valor
datos={}
for r in precios:
    k,nombre,compra,alquiler,n=r.values()
    assert len(alquileres[k])==int(n) and mediana(alquileres[k])==Decimal(alquiler.replace(',','.'))
    perfil={} if k=='ES' else {'territorio':nombre}
    item=dict(nombre=nombre,compra=int(compra) if compra else None,alquiler=float(mediana(alquileres[k])),hogares=int(n))
    for pregunta in ('PMG8','PMG6'):
        t,=[t for t in tablas if t['pregunta']==pregunta and t['perfil']==perfil]
        item[pregunta]=dict(n=t['n'],porcentaje=t['principal']['porcentaje'])
        if pregunta=='PMG8':
            v=list(t['detalle'].values())
            item.update(barrera_alquiler=v[1]['porcentaje'],barrera_compra=v[2]['porcentaje']+v[3]['porcentaje'])
            assert abs(item['barrera_alquiler']+item['barrera_compra']-item['PMG8']['porcentaje'])<1e-8
    datos[k]=item
assert {k for k,d in datos.items() if not d['compra']}=={'ES63','ES64'}
for f in figuras:
    k=f['properties']['NUTS_ID']
    f['id']=k
    f['properties']={'codigo':k,**datos[k]}
mapa=dict(type='FeatureCollection',features=figuras,fuente=url,credito='© EuroGeographics for the administrative boundaries')
guardar('05_mapa.geojson',mapa)
guardar('05_territorios.json',datos)
print(len(figuras),'territorios. Alquileres validados:',len(alquileres['ES']))
