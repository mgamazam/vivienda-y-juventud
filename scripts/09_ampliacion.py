from pathlib import Path
from runpy import run_path
import json
base=Path(__file__).resolve().parent
leer=run_path(str(base/'01_preparar.py'))['leer']
def calcular():
    grupos={'18–25':[], '26–34':[], '35–44':[]}
    for y,w,misma,busca,motivo,pago in leer('p','PB140 PB040 PMG4 PMG5 PMG6 PMG3'):
        edad=2025-int(y)
        if not 18<=edad<=44 or float(w)<=0: continue
        g=list(grupos)[0 if edad<=25 else 1 if edad<=34 else 2]
        grupos[g].append((float(w),motivo if misma==busca=='1' else '',pago))
    def tasa(filas,i,validos,si):
        pares=[(x[0],x[i]) for x in filas if x[i] in validos]
        return dict(n=len(pares),pct=100*sum(w for w,k in pares if k in si)/sum(w for w,k in pares))
    salida={}
    for g,filas in grupos.items():
        salida[g]=dict(precio=tasa(filas,1,list('123456'),['1']),requisitos=tasa(filas,1,list('123456'),['4']),pago=tasa(filas,2,['1','6'],['1']))
    assert sum(salida[k]['precio']['n'] for k in list(grupos)[:2])==1240
    return salida
if __name__=='__main__':print(calcular())
