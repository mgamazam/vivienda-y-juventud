"""Auditoría de jóvenes de la ECV. Ejecutar con Python 3, sin dependencias."""
from pathlib import Path
from runpy import run_path
from decimal import Decimal

base = Path(__file__).resolve().parent
preparar = run_path(str(base / '01_preparar.py'))['preparar']
campos = {
    'sexo': ('PB150','12'), 'actividad': ('PL032','12345678'),
    'fin_mes': ('HS120','123456'), 'tenencia': ('HH021','12345'),
    'pago': ('PMG3','16'), 'misma': ('PMG4','16'), 'busca': ('PMG5','16'),
    'razon': ('PMG6','123456'), 'motivo': ('PMG8','1234567')}

def preparar_jovenes():
    datos = preparar()[0]
    for x in datos:
        for campo,(codigo,validos) in campos.items():
            if x[campo] and x[campo] not in set(validos):
                raise ValueError(f'Código inesperado en {codigo}')
        if x['peso'] < 0:
            raise ValueError('Peso negativo')
        uc = Decimal(x['unidades']) if x['unidades'] else None
        if uc is not None and not 1 <= uc <= int(x['miembros']):
            raise ValueError('Revisar unidades de consumo')
        x['renta_equivalente'] = Decimal(x['renta']) / uc if uc and x['renta'] else None
        x['trabaja'] = None if x['actividad'] in ('','7') else x['actividad']=='1'
    return datos

if __name__ == '__main__':
    datos = preparar_jovenes()
    activos = [x for x in datos if x['peso']>0]
    informe = ['ECV 2025 | Control de calidad de 18 a 34 años al cierre de 2025',
        'Recuentos de personas sin ponderar. Los campos del hogar se repiten entre convivientes.',
        f'Total: {len(datos)}. Con PB040 positivo: {len(activos)}.',
        'Códigos categóricos fuera del catálogo comprobado: 0.',
        '', 'Campos vacíos | total | con PB040 positivo']
    for k,c in [(k,v[0]) for k,v in campos.items()]+[('renta','HY020'),('unidades','HX240'),('alquiler','HH060'),('region','DB040')]:
        informe.append(f'{c} | {sum(not x[k] for x in datos)} | {sum(not x[k] for x in activos)}')
    informe += ['', 'Controles sobre personas con peso positivo']
    for titulo, prueba in [
        ('Alquiler sin importe en hogares inquilinos',lambda x:x['tenencia'] in ('3','4') and not x['alquiler']),
        ('Importe de alquiler fuera de hogares inquilinos',lambda x:x['tenencia'] not in ('3','4') and bool(x['alquiler'])),
        ('PMG6 informado sin cumplir el filtro de búsqueda',lambda x:bool(x['razon']) and not x['busqueda_valida']),
        ('Sin mudanza y con búsqueda, pero sin motivo',lambda x:x['misma']==x['busca']=='1' and not x['razon']),
        ('PMG8 válido sin actividad conocida',lambda x:x['convivencia_valida'] and x['trabaja'] is None),
        ('Renta equivalente no calculable',lambda x:x['renta_equivalente'] is None),
        ('Renta cero',lambda x:x['renta_equivalente']==0),
        ('Renta negativa',lambda x:x['renta_equivalente'] is not None and x['renta_equivalente']<0)]:
        informe.append(f'{titulo}: {sum(prueba(x) for x in activos)}')
    informe += ['', 'Renta equivalente anual de 2024 = HY020 / HX240 (escala OCDE modificada).',
        'Se conservan los ceros y negativos. El importe describe el contexto del hogar, no el sueldo individual.',
        'Excluir los vacíos solo de la pregunta afectada. Un blanco puede deberse al recorrido del cuestionario.',
        'No deducir emancipación de PMG8 vacío. Para comparar jóvenes usar PB040 positivo.',
        'Método: https://www.ine.es/daco/daco42/condivi/ecv_metodo.pdf']
    texto = '\n'.join(informe)
    (base/'02_control_calidad.txt').write_text(texto,encoding='utf-8-sig')
    print(texto)
