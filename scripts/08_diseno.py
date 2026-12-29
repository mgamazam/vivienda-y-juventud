"""Ensambla index.html a partir de las plantillas y los agregados locales."""
from pathlib import Path
import json
web=Path(__file__).resolve().parents[1]
p=web/'plantillas'
def data(n):return (web/'datos'/n).read_text(encoding='utf8')
old=(p/'05_plantilla.html').read_text(encoding='utf-8-sig')
end=old[old.index('<main>'):].replace("document.querySelector('svg')","document.querySelector('main svg')").replace('__MAPA__',data('mapa.geojson')).replace('__DATOS__',data('territorios.json'))
end=end.replace('<h2>Simula una compra</h2>','<h2 id="simula">¿Cuánto tardarías?</h2>').replace('function actualiza(){','function actualiza(){').replace("document.addEventListener('input',actualiza)", "document.querySelector('main').addEventListener('input',actualiza)")
end=end.replace('</article>', '<div id="tiempo"></div></article>').replace("}\ndocument.querySelector('main').addEventListener", """ const ahorro=el('ahorro').valueAsNumber;
 const meses=s&&ahorro>0?Math.ceil(Math.round(s[1]*100)/Math.round(ahorro*100)):0;
 el('tiempo').innerHTML=meses>0&&Number.isFinite(meses)&&el('ahorro').validity.valid?'<p>'+num(meses)+' meses de ahorro</p><div class="years" aria-hidden="true">'+Array.from({length:Math.min(30,Math.ceil(meses/12))},(_,i)=>'<i style="--v:'+Math.min(100,(meses-i*12)*100/12)+'%"></i>').join('')+'</div><small>Cada bloque completo representa un año.'+(meses>360?' Se muestran los primeros 30 años.':'')+'</small>':'';
}
document.querySelector('main').addEventListener""")
end=end.replace('<footer>', '<section class="close"><em>¿Y si ya tienes trabajo?</em><p>De cada diez jóvenes que trabajan y viven con sus padres, cuatro señalan el alquiler, la entrada o la hipoteca como principal motivo para quedarse.</p><a href="#inicio">Volver al inicio ↑</a></section><footer id="fuentes">')
art="""<svg viewBox="0 0 560 575" aria-hidden="true"><defs><clipPath id="arc"><path d="M24 530V270a256 256 0 0 1 512 0v260Z"/></clipPath><pattern id="rail" width="9" height="32" patternUnits="userSpaceOnUse"><rect width="2" height="32" fill="#192f39"/></pattern></defs>
<g clip-path="url(#arc)"><rect width="560" height="550" fill="#f3d9b4"/><circle cx="185" cy="170" r="87" fill="#ec7549"/>
<path fill="#d2a580" d="M0 289h65v-29h58v59h45v-38h85v260H0Z"/>
<path fill="#a5b6a3" d="M0 321h95v-21h82v240H0Z"/>
<path fill="#a44030" d="M146 540V227L277 157v383Z"/><path fill="#e5926a" d="M277 157h303v393H277Z"/>
<path fill="#253b3c" d="M137 223l137-74h300v12H277l-140 74Z"/>
<path fill="#f7be8d" d="M300 149V98h148v51Z"/><path fill="#ab4832" d="M300 98l-47 24v27h47Z"/>
<path d="M296 98h155M352 98V42m-23 13h49m-41 10h32M68 164q12-8 22 3 6-14 19-11m-2-26q10-6 18 2 7-11 17-8" fill="none" stroke="#203d3d" stroke-width="3"/>"""
for i in range(3):
 for j in range(3):
  x=[175,305,429][j];y=195+i*119+(48 if not j else 0)
  color=['#25464a','#f7d99a','#2e5656','#18383c','#214144','#ffd67d','#385354','#fff0af','#254749'][3*i+j]
  art+=f'<g transform="translate({x} {y})"><rect width="72" height="86" fill="{color}"/><path stroke="#203a3b" stroke-width="4" d="M36 0v86M0 24h72"/><path fill="#fff1cd" d="M-5-6h82v7H-5Z"/>'
  if (i,j)==(1,2):art+='<path d="M14 0v28" stroke="#203a3b" stroke-width="2"/><path fill="#a34832" d="M2 37l7-12h11l7 12Z"/><circle cx="48" cy="45" r="8" fill="#243f3d"/><path fill="#243f3d" d="M34 79q-1-30 14-29 17 0 17 29Z"/>'
  if (i+j)%3==0:art+='<path fill="#26604f" d="M18 72Q-9 60 3 43q12 4 15 24Q7 38 21 29q9 13 0 38 9-24 20-19 1 14-23 24Z"/><path fill="#d2643c" d="M6 67h26l-4 17H10Z"/>'
  art+='<rect x="-11" y="58" width="94" height="29" fill="url(#rail)"/><path stroke="#192f39" stroke-width="4" d="M-12 57h96M-15 87h103"/><path fill="#ffe1b3" d="M-16 89H89v6H-16Z"/></g>'
art+='''<path fill="#184b45" d="M0 530q-4-85 58-92-18-62 32-64 44 3 40 62 47 20 33 94Z"/><path stroke="#e9c591" stroke-width="3" fill="none" d="M84 532l8-129m-5 80-36-25m37 10 26-31"/></g></svg>'''
doc=(p/'08_diseno.html').read_text(encoding='utf-8-sig').replace('@@ART@@',art).replace('@@TABLES@@',data('indicadores.json'))+end
assert 'const meses=s&&' in doc

edades=json.loads(data('edades.json'))
extra=(p/'09_capitulos.html').read_text(encoding='utf-8-sig').replace('@@ED@@',json.dumps(edades)).replace('@@ZONAS@@',data('territorios.json'))
barrio,selector=(p/'18_despues.html').read_text(encoding='utf-8-sig').split('<!--LOGICA-->')
extra=extra[:extra.index('<section class="extra" id="despues">')]+barrio+extra[extra.index('<section class="extra" id="contraste">'):]
extra=extra[:extra.index('for(const [target,key]')]+selector+extra[extra.index(' id(target).innerHTML'):]
territorios,comparador=(p/'19_territorios.html').read_text(encoding='utf-8-sig').replace('@@REG@@',json.loads(data('fuentes.json'))['compra']).split('<!--LOGICA-->')
extra=extra[:extra.index('<section class="extra" id="contraste">')]+territorios+extra[extra.index('<script>'):]
extra=extra[:extra.index("let elegido='ES61'")]+comparador+extra[extra.rindex('})();'):]
doc=doc.replace('<div id="mapa">',extra+'<div id="mapa">').replace('04 / Territorio &nbsp; + &nbsp; 05 / Tu simulación','04 / Mapa &nbsp; + &nbsp; 05 / Tu simulación').replace('Volvemos a quienes viven con sus progenitores. El mapa','El mapa')
doc=doc.replace('Juventud - España','Juventud - España').replace('18–34 AÑOS','18–34 AÑOS')
doc=doc.replace('¿Cómo cambia según el perfil?', '¿Cómo cambia según el perfil?').replace('<details><summary>Comparar situaciones laborales</summary>','<p>Entre quienes trabajan y tienen de 26 a 34 años, la proporción más alta se observa en el tramo intermedio de renta (48,0 %). La relación con los recursos del hogar no sigue una escalera uniforme.</p><details open><summary>Comparar situaciones laborales</summary>').replace('<details><summary>Ver los seis motivos','<details open><summary>Ver los seis motivos')
doc=doc.replace('<section class="close">','''<section class="extra" id="metodologia"><span class="k">Cómo leer los resultados</span><details><summary>Muestra, ponderación y límites de la encuesta</summary><p>La edad se calcula al finalizar 2025. En la ECV, 8.364 jóvenes de 18 a 34 años respondieron por qué conviven con sus progenitores (PMG8). Otros análisis emplean las 1.240 respuestas sobre búsqueda sin mudanza (PMG6). Hay 815 personas en ambos grupos. El capítulo que amplía la edad hasta los 44 años usa PMG6 y PMG3 por separado.</p><p>Los porcentajes se calculan con el peso personal PB040 de las respuestas válidas. Los recuentos indican cuántas personas respondieron, sin aplicar esos pesos. El peso DB090 se aplica a hogares al estimar la mediana del alquiler. La renta equivalente anual se obtiene dividiendo la renta disponible del hogar en 2024 por sus unidades de consumo. Consideramos que trabaja quien declara una actividad por cuenta propia o ajena (PL032). Los tres tramos se fijan con terciles nacionales ponderados de jóvenes de 18 a 34 años.</p><p>Se cuenta el motivo principal declarado. Las cifras no miden la tasa de emancipación. Las diferencias entre grupos son descriptivas y las muestras pequeñas tienen mayor incertidumbre.</p></details></section><section class="close">''')
casas=json.loads(data('convivencia.json'))
cap=(p/'10_capitulos.html').read_text(encoding='utf-8-sig').replace('@@CASAS@@',json.dumps(casas)).replace('@@TABLES@@',data('indicadores.json'))
fachada,interaccion=(p/'15_renta.html').read_text(encoding='utf-8-sig').split('<!--LOGICA-->')
cap=cap[:cap.index('<section class="cap" id="rentas">')]+fachada+cap[cap.index('<section class="cap" id="genero">'):]
cap=cap[:cap.index("botones('rbtn'")]+interaccion+cap[cap.index("botones('gbtn'"):]
balcones,control=(p/'16_balcones.html').read_text(encoding='utf-8-sig').split('<!--LOGICA-->')
cap=cap[:cap.index('<section class="cap" id="genero">')]+balcones+cap[cap.index('<!--JS-->'):]
cap=cap[:cap.index("botones('gbtn'")]+control+cap[cap.rindex('})();'):]
intro,rest=cap.split('<!--EDAD-->')
comparar,rest=rest.split('<!--RENTA-->')
rentas,js=rest.split('<!--JS-->')
doc=doc.replace('href="#motivos"','href="#convivir"').replace('</header>','</header>'+intro)
doc=doc.replace('01 / Seguir','02 / Seguir').replace('02 / Empleo','04 / Empleo').replace('03 / Buscar','07 / Buscar').replace('03 / Más','08 / Más').replace('04 / Comparar','09 / Comparar').replace('04 / Mapa &nbsp; + &nbsp; 05 / Tu simulación','10 / Mapa &nbsp; + &nbsp; 11 / Tu simulación')
def insertar(titulo,bloque):
    global doc
    pos=doc.rindex('<section',0,doc.index(titulo))
    doc=doc[:pos]+bloque+doc[pos:]
insertar('04 / Empleo',comparar)
insertar('07 / Buscar',rentas+js)
a=doc.index('<h3>¿Cómo cambia según el perfil?')
b=doc.index('<details open><summary>Comparar situaciones',a)
doc=doc[:a]+'<h3>El peso de los motivos económicos</h3><p>De quienes trabajan y conviven con sus progenitores, el 28,9 % cita el alquiler, el 9,8 % la entrada y el 1,8 % los requisitos de la hipoteca.</p>'+doc[b:]
doc=doc[:doc.index("selector('perfiles'")]+doc[doc.index("get('laboral').innerHTML"):]
doc=doc.replace('<em>¿Y si ya tienes trabajo?</em>','<em>Volver a la pregunta inicial</em><p>Cuando empecé a buscar casa, me pregunté si tener un trabajo bastaría para independizarme. Los datos me ayudaron a entender cuántas personas comparten esa preocupación.</p>').replace('<a href="#inicio">','<p>La edad marca una diferencia. La renta familiar, en cambio, no sigue una pauta uniforme. Y el precio sigue siendo el obstáculo más citado por quienes buscaron sin mudarse, incluso entre los 35 y los 44 años.</p><a href="#inicio">')
doc=doc[:doc.index('<header class="hero">')]+(p/'12_viaje.html').read_text(encoding='utf-8-sig')+doc[doc.index('</header>')+9:]
doc=doc.replace('Casa propia','Vivienda y juventud').replace('href="#convivir">La historia','href="#viaje">La historia')
doc=doc.replace('01 / El hogar familiar','01 / El hogar familiar')
doc+=(p/'12_viaje.js.html').read_text(encoding='utf-8-sig')+'</body></html>'
doc=doc.replace('</body>',(p/'13_graficos.html').read_text(encoding='utf-8-sig')+'</body>')
empleo=[t for t in json.loads(data('indicadores.json'))['tablas'] if t['pregunta']=='PMG8' and set(t['perfil'])<= {'edad','empleo'} and ('edad' not in t['perfil'] or t['perfil'].get('empleo')=='Trabaja')]
fragmento=(p/'14_empleo.html').read_text(encoding='utf-8-sig').replace('@@EMPLEO@@',json.dumps(empleo))
doc=doc.replace('</body>',fragmento+'</body>')
busca=[t for t in json.loads(data('indicadores.json'))['tablas'] if t['pregunta']=='PMG6' and len(t['perfil'])<=1]
busca.sort(key=lambda t:len(t['perfil']))
a=doc.rindex('<section',0,doc.index('07 / Buscar sin mudarse'))
b=doc.index('</section>',a)+len('</section>')
doc=doc[:a]+(p/'17_buscar.html').read_text(encoding='utf-8-sig').replace('@@BUSCA@@',json.dumps(busca))+doc[b:]
doc='\n'.join(line for line in doc.split('\n') if not line.startswith("get('busqueda').innerHTML"))
plano,explorar=(p/'20_mapa.html').read_text(encoding='utf-8-sig').split('<!--LOGICA-->')
doc=doc[:doc.index('<div id="mapa">')]+plano+doc[doc.index('<label>Superficie'):]
doc=doc.replace("document.querySelector('main svg')","document.getElementById('espana10')")
a=doc.index('for(const f of mapa.features){',doc.index("zona.value='ES61'"))
doc=doc[:a]+explorar+doc[doc.index('function simular(',a):]
doc=doc.replace('num(d.PMG8.porcentaje)','uno10(d.PMG8.porcentaje)').replace('num(datos.ES.PMG8.porcentaje)','uno10(datos.ES.PMG8.porcentaje)')
simulador,calculos=(p/'21_simulador.html').read_text(encoding='utf-8-sig').split('<!--LOGICA-->')
doc=doc[:doc.index('<main id="simula">')]+simulador+doc[doc.index('</main>')+7:]
doc=doc[:doc.index('<section class="close">')]+doc[doc.index('<footer id="fuentes">'):]
a=doc.index('function simular(')
doc=doc[:a]+calculos+doc[doc.index('</script>',a):]
doc=doc.replace('main path','#mapaAntiguo path')
doc=doc.replace('</body>',(p/'23_lectura.html').read_text(encoding='utf-8-sig')+'</body>')
doc=doc.replace('</body>',(p/'24_navegacion.html').read_text(encoding='utf-8-sig')+'</body>')
doc=doc.replace('</body>',(p/'25_acabado.html').read_text(encoding='utf-8-sig')+'</body>')
fuentes=json.loads(data('fuentes.json'))
notas=(p/'26_fuentes.html').read_text(encoding='utf-8-sig')
for marca,clave in [('ECV','ecv'),('COMPRA','compra'),('GEO','cartografia'),('USO','condiciones')]:
    notas=notas.replace('@@'+marca+'@@',fuentes[clave])
doc=doc[:doc.index('<section class="extra" id="metodologia">')]+notas+doc[doc.index('</footer>')+9:]
doc=doc.replace('</body>',(p/'27_pasos.html').read_text(encoding='utf-8-sig')+'</body>')
# La portada y el favicon comparten el dibujo de la barra fija.
from urllib.parse import quote
inicio_svg=doc.index('<svg',doc.index('id="inicio24"'))
casa_svg=doc[inicio_svg:doc.index('</svg>',inicio_svg)+6]
doc=doc.replace('<b>Vivienda y juventud</b>', '<b>'+casa_svg+'Vivienda y juventud</b>',1)
icono=casa_svg.replace('aria-hidden="true"', 'xmlns="http://www.w3.org/2000/svg" width="32" height="32"')
doc=doc.replace('</title>', '</title><link rel="icon" type="image/svg+xml" sizes="any" href="data:image/svg+xml,'+quote(icono,safe='')+'">',1)
doc=doc.replace('<nav id="inicio">','<a class="salto29" href="#convivir">Saltar a los datos</a><button type="button" class="salto29" id="indice29" aria-haspopup="dialog">Abrir índice de capítulos</button><nav id="inicio">',1)
doc=doc.replace(',main',',:where(#simula)').replace('main svg{',':where(#simula) svg{')
doc=doc.replace('<main id="simula">','<div id="simula">').replace('</main>','</div>')
doc=doc.replace('</header>','</header><div role="main">',1).replace('<footer id="fuentes">','</div><footer id="fuentes">',1)
doc=doc.replace('aria-label="Volver a la portada"','aria-label="Vivienda y juventud, volver a la portada"')
doc=doc.replace('aria-expanded="false" aria-label="'+chr(39)+'+k+', 'aria-expanded="false" aria-description="'+chr(39)+'+k+')
doc=doc.replace("o.b.setAttribute('aria-label',grupo+", "o.b.setAttribute('aria-description',grupo+")
doc=doc.replace("b.setAttribute('aria-label',edad+' años - '","b.setAttribute('aria-label',porcentaje+' '+edad+' años - '")
doc=doc.replace('</body>',(p/'29_acceso.html').read_text(encoding='utf-8-sig')+'</body>')
if '@@' in doc or '__MAPA__' in doc or '__DATOS__' in doc:
    raise ValueError('Quedan marcadores sin sustituir')
(web/'index.html').write_text(doc,encoding='utf8',newline='\n')




