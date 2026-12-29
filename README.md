# ¿Por qué cuesta tanto emanciparse?

**Visualización interactiva:** https://mgamazam.github.io/vivienda-y-juventud/

¿Basta con tener trabajo para poder irse de casa? Este proyecto interactivo explora por qué jóvenes de 18 a 34 años en España siguen viviendo con sus progenitores y qué obstáculos encuentran quienes buscan otra vivienda.

**María del Carmen Gamaza Muñoz**  
M2.859 - Visualización de datos  
Universitat Oberta de Catalunya

## Recorrido

La historia parte de mi experiencia al buscar vivienda en Cádiz. A lo largo de once capítulos, exploro por qué muchos jóvenes siguen viviendo con sus padres y cómo varían sus motivos según la edad, la situación laboral, la renta del hogar y el sexo. También analizo qué les impidió mudarse a quienes buscaron otra vivienda y si estas dificultades persisten después de los 34 años.

¿Cuánto cuesta alquilar o comprar una vivienda en distintas partes de España? El recorrido termina con un mapa para comparar comunidades autónomas y un simulador para estimar cuánto tiempo haría falta para reunir la entrada de una vivienda, tanto en solitario como entre dos personas.

## Ejecución local

La web está desarrollada con HTML, CSS, JavaScript y SVG. El archivo `index.html` incluye los estilos, las ilustraciones, los datos agregados y la cartografía. Se puede abrir directamente en el navegador. Para servirlo por HTTP, abre una terminal en esta carpeta y ejecuta con Python 3 instalado

```sh
python -m http.server 8000 --bind 127.0.0.1
```

En Windows también puedes usar `py -m http.server 8000 --bind 127.0.0.1`. Abre [la web local](http://127.0.0.1:8000/) y pulsa Ctrl+C en la terminal para detener el servidor. La visualización funciona sin instalar bibliotecas adicionales.

## Estructura del proyecto

| Ruta | Contenido |
|---|---|
| [index.html](index.html) | Web lista para abrir o publicar en GitHub Pages desde la raíz. |
| [datos/](datos/) | Seis archivos de resultados y metadatos, y la tabla de precios utilizada como entrada y control. |
| [scripts/](scripts/) | Preparación, validación, análisis estadístico y generación de la web. |
| [plantillas/](plantillas/) | Fragmentos de HTML, CSS, SVG y JavaScript que forman la página. Los números corresponden a etapas de desarrollo. |
| [LICENSE](LICENSE) | Licencia del código propio. |

## Reconstruir la web

Desde la raíz del proyecto, usa Python 3.11 o posterior. Solo se utiliza la biblioteca estándar. En Windows puedes sustituir `python` por `py -3`.

```sh
python scripts/08_diseno.py
```

Este comando lee los agregados y las plantillas locales y sustituye `index.html`. Funciona sin conexión y sin los ZIP del INE. Para conservar cambios en el diseño, edita las plantillas y vuelve a generar la página. Por ejemplo, [19_territorios.html](plantillas/19_territorios.html) controla el comparador del capítulo 9.

## Verificar los resultados con los datos originales

Este paso es opcional. Se necesitan dos entradas externas, disponibles en las fuentes que se indican al final.

1. Descarga los microdatos transversales de la ECV 2025 del INE. Extrae el paquete principal en una carpeta llamada `datos_2025` junto a la carpeta del repositorio. Conserva los ZIP interiores `ECV_Td_2025.zip`, `ECV_Th_2025.zip`, `ECV_Tr_2025.zip` y `ECV_Tp_2025.zip` con sus CSV.
2. Guarda el GeoJSON europeo de GISCO enlazado en las fuentes como `NUTS_RG_03M_2024_4326_LEVL_2.geojson` junto a la carpeta del repositorio. Es el fichero original de Europa, distinto del mapa de España que genera el proyecto.

Ajusta las rutas si guardaste los archivos en otro lugar. Desde la raíz, ejecuta el siguiente comando sin la opción de optimización `-O`, para mantener activas las comprobaciones.

```sh
python scripts/recalcular.py "../datos_2025" "../NUTS_RG_03M_2024_4326_LEVL_2.geojson"
```

Por defecto, el programa trabaja en una carpeta temporal y compara los seis resultados con los publicados. Si encuentra diferencias termina con un error e indica los archivos afectados. Revisa las diferencias antes de añadir `--actualizar` al final del comando. Esa opción sustituye los resultados que hayan cambiado. Después ejecuta `python scripts/08_diseno.py` para incorporar los cambios a la web.

### Qué hace cada etapa

| Scripts | Función |
|---|---|
| 01, 02 y 03 | Leen los CSV, enlazan personas y hogares, comprueban los registros y crean variables derivadas y terciles de renta equivalente. |
| 04 | Ejecuta las funciones anteriores y calcula recuentos y porcentajes ponderados por perfil. |
| 05 | Selecciona los 19 territorios españoles, incorpora los precios de compra y contrasta las medianas de alquiler con la ECV. |
| 06 | Prepara los agregados, separa los resultados territoriales y conserva perfiles nacionales con al menos 50 respuestas. |
| 09 y 10 | Calculan los indicadores por edad hasta los 44 años y la convivencia con progenitores identificados en el hogar. |
| 08 | Construye la página final con los resultados y las plantillas. |

Usa [recalcular.py](scripts/recalcular.py) para ejecutar las etapas estadísticas en orden. Los scripts numerados de análisis dependen del entorno temporal que prepara este programa.

### Archivos de datos

- [Precios_2025.csv](datos/Precios_2025.csv) contiene los importes de compra recogidos del anuario y los valores de control de alquiler y tamaño muestral. Usa punto y coma como separador y coma decimal. Los precios de compra se toman de esta tabla y no se extraen automáticamente del PDF.
- [indicadores.json](datos/indicadores.json) incluye los perfiles, las respuestas a PMG8 y PMG6 y los cortes de renta.
- [convivencia.json](datos/convivencia.json) resume los vínculos familiares identificados mediante PB160 y PB170.
- [edades.json](datos/edades.json) recoge dificultades de búsqueda y pago del alquiler por grupo de edad.
- [territorios.json](datos/territorios.json) reúne los indicadores y precios de España y de cada territorio. Los precios de compra de Ceuta y Melilla figuran sin dato.
- [mapa.geojson](datos/mapa.geojson) contiene las geometrías de España y los indicadores asociados a cada territorio.
- [fuentes.json](datos/fuentes.json) documenta procedencia, atribuciones y supuestos del simulador.

## Cómo interpretar las cifras

- Los porcentajes se ponderan con PB040 sobre las respuestas válidas de cada grupo y pregunta. Los recuentos de respuestas se muestran sin ponderar.
- El indicador económico agrupa las respuestas 2, 3 y 4 de PMG8. Ahorrar para mudarse se considera un motivo distinto. PMG6 recoge los motivos de quienes buscaron vivienda sin mudarse.
- La renta equivalente se obtiene dividiendo la renta disponible del hogar de 2024 (HY020) entre las unidades de consumo (HX240). Representa el contexto familiar.
- El alquiler es la mediana mensual ponderada con DB090 entre hogares con alquiler de mercado (HH021 igual a 3) e importe positivo (HH060). La compra se expresa como precio medio por metro cuadrado. Las comparaciones territoriales son descriptivas.
- El simulador mantiene constantes el precio y el ahorro mensual. Excluye gastos, impuestos e intereses. Estima el tiempo para reunir la entrada, sin evaluar la concesión de la hipoteca.

La sección **Detrás de los datos** detalla la preparación y las limitaciones. El repositorio incluye los agregados, los scripts estadísticos y las plantillas. Los microdatos individuales se mantienen fuera del repositorio.

## Accesibilidad

Pulsa Tab al inicio para acceder a los datos o al índice. Escape cierra el índice. El mapa ofrece una clasificación alternativa y la web respeta la preferencia de movimiento reducido del dispositivo.

## Fuentes y atribuciones

- Instituto Nacional de Estadística. [Encuesta de Condiciones de Vida 2025, microdatos y diseños de registro](https://www.ine.es/dyngs/INEbase/es/operacion.htm?c=Estadistica_C&cid=1254736176807&idp=1254735976608&menu=resultados&secc=1254736195153) y [módulo sobre dificultades de acceso a la vivienda](https://www.ine.es/dyngs/Prensa/m3ECV2025.htm).
- Colegio de Registradores. [Estadística Registral Inmobiliaria, Anuario 2025, página 25](https://www.registradores.org/documents/33383/148210/ERI%2BAnuario%2B2025.pdf/f15ee835-3246-6132-11d0-6495dfeee415?t=1774598855046#page=25).
- Eurostat, GISCO. [Límites regionales NUTS 2024, nivel 2](https://gisco-services.ec.europa.eu/distribution/v2/nuts/geojson/NUTS_RG_03M_2024_4326_LEVL_2.geojson). © EuroGeographics por los límites administrativos. [Condiciones de uso de la cartografía](https://ec.europa.eu/eurostat/en/web/gisco/geodata/statistical-units).

## Licencia

La [licencia MIT](LICENSE) se aplica al código propio de la visualización. Los datos y la cartografía de terceros conservan sus respectivas condiciones de uso.
