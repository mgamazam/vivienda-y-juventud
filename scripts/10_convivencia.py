from pathlib import Path
from runpy import run_path
import json
base=Path(__file__).resolve().parent
def calcular():
    leer=run_path(str(base/'01_preparar.py'))['leer']
    miembros={int(k) for k, in leer('r','RB030')}
    grupos={k:[] for k in ['Total','18–25','26–34']}
    for k,y,w,a,b,f,g,v in leer('p','PB030 PB140 PB040 PB160 PB170 PB160_F PB170_F PMG8'):
        edad=2025-int(y)
        if not 18<=edad<=34 or float(w)<=0: continue
        for ref,flag in [(a,f),(b,g)]:
            if ref:
                assert flag=='1' and int(ref) in miembros and int(ref)//100==int(k)//100 and int(ref)!=int(k)
            else: assert flag=='-2'
        for grupo in ('Total','18–25' if edad<=25 else '26–34'):
            grupos[grupo].append((float(w),bool(a or b),bool(v)))
    resultado={}
    for grupo,filas in grupos.items():
        resultado[grupo]=dict(n=len(filas),pct=100*sum(w for w,en,_ in filas if en)/sum(w for w,_,_ in filas),identificado=sum(en for _,en,_ in filas),sin_respuesta=sum(en and not v for _,en,v in filas),sin_vinculo=sum(v and not en for _,en,v in filas))
    return resultado
if __name__=='__main__':print(calcular())
