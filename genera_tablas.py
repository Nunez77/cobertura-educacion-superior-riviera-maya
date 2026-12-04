"""Tablas y cifras de prosa de `cobertura-educacion-superior-riviera-maya`, 4-dic-2026. Ninguna cifra se teclea.

INSUMOS (insumos/, verificados contra insumos/SHA256SUMS.txt antes de leerse; si no cuadran, aborta):
  anuies_norte_demanda_programa_ciclo.csv        ANUIES por programa y ciclo (salida de demanda_oferta.py del VPS);
  anuies_norte_qroo_resumen_municipio_nivel.csv  matrícula por municipio y nivel, 2020-2021 y 2025-2026;
  demanda_oferta.py                              el script que los produjo. Los tres, mismo hash que en
                                                 datos/educacion-superior-riviera-maya/insumos.
  pobproy_quinq1.csv                             CONAPO, proyección municipal 1990-2040 por sexo y grupo quinquenal,
                                                 población a mitad de año (datos.gob.mx; entregado por Fernando el 4-dic).
  cpv2020_b_qroo_01_poblacion.xlsx                INEGI, Censo 2020, cuestionario básico, Quintana Roo, tabulado 03
                                                 (edad desplegada), sólo para el cotejo de Método.

DECISIONES
  1. Riviera Maya = Playa del Carmen (Solidaridad en las fuentes), Puerto Morelos y Tulum; Cancún = Benito Juárez.
  2. Filtros de demanda_oferta.py: fuera los registros «sin convocatoria» y «solicitudes = lugares».
  3. Sostenimiento de la ANUIES: PÚBLICO (pública) y PARTICULAR (privada).
  4. Solicitudes sin inscripción = solicitudes de nuevo ingreso menos nuevo ingreso; lugares sin cubrir = lugares
     ofertados menos nuevo ingreso; por programa y ciclo, cero si el resultado es negativo (columnas no_admitidos y
     lugares_sin_cubrir del insumo). La ANUIES no registra admitidos.
  5. Cobertura: matrícula de técnico superior y licenciatura (universitaria y tecnológica, y normal) por cada 100
     personas de 20 a 24 años de CONAPO (grupo quinquenal tal cual, hombres más mujeres). Matrícula de 2020 = ciclo
     2020-2021; de 2025 = ciclo 2025-2026. La matrícula es la de las escuelas del municipio.
  6. Porcentajes y tasas a un decimal sobre el cociente exacto.
Uso: python3 -I genera_tablas.py   (escribe t*.tsv y cifras_prosa.tsv)
"""
import csv, hashlib, os, re, sys, zipfile
import xml.etree.ElementTree as ET
from collections import defaultdict

AQUI = os.path.dirname(os.path.abspath(__file__))
INS = os.path.join(AQUI, 'insumos')
SELLO = {}
for l in open(os.path.join(INS, 'SHA256SUMS.txt'), encoding='utf-8'):
    if l.strip() and not l.startswith('#'):
        h, n = l.rstrip('\n').split(None, 1)
        SELLO[n.strip().removeprefix('./')] = h


def ruta(nombre):
    p = os.path.join(INS, nombre)
    if SELLO.get(nombre) != hashlib.sha256(open(p, 'rb').read()).hexdigest():
        sys.exit(f'ABORTA sello: {nombre}')
    return p


def escribe(nombre, filas):
    with open(os.path.join(AQUI, nombre), 'w', encoding='utf-8', newline='') as f:
        csv.writer(f, delimiter='\t', lineterminator='\n').writerows(filas)


f0 = lambda x: f'{x:,.0f}'
pct = lambda a, b: f'{a / b * 100:.1f} %' if b else 'n. a.'
tasa = lambda a, b: f'{a / b * 100:.1f}'
CIFRAS = []
cifra = lambda k, v: CIFRAS.append((k, v)) or v

REG = {'Riviera Maya': ['Solidaridad', 'Puerto Morelos', 'Tulum'], 'Cancún': ['Benito Juárez']}
SOS = {'PÚBLICO': 'Pública', 'PARTICULAR': 'Privada'}
EXCL = {'sin convocatoria', 'solicitudes = lugares'}
NOM = {'Solidaridad': 'Playa del Carmen', 'Puerto Morelos': 'Puerto Morelos', 'Tulum': 'Tulum',
       'Benito Juárez': 'Cancún (Benito Juárez)', 'Cozumel': 'Cozumel'}

# ---------- ANUIES por programa ----------
todos = list(csv.DictReader(open(ruta('anuies_norte_demanda_programa_ciclo.csv'), encoding='utf-8')))
pc = [r for r in todos if r['calidad'] not in EXCL]
reg_de = lambda r: next((k for k, m in REG.items() if r['municipio'] in m), None)
CICLOS = sorted({r['ciclo'] for r in pc})
if CICLOS != ['2020-2021', '2021-2022', '2022-2023', '2023-2024', '2024-2025', '2025-2026']:
    sys.exit(f'ABORTA ciclos inesperados: {CICLOS}')
K = ['solicitudes', 'lugares', 'nuevo_ingreso', 'no_admitidos', 'lugares_sin_cubrir']


def suma(filas):
    v = dict.fromkeys(K, 0)
    for r in filas:
        for k in K:
            v[k] += int(r[k])
    v['n'] = len(filas)
    return v


def corte(reg, ciclo=None, sos=None, campo=None, inst=None):
    return suma([r for r in pc if reg_de(r) == reg and (ciclo is None or r['ciclo'] == ciclo)
                 and (sos is None or r['sostenimiento'] == sos) and (campo is None or r['campo_amplio'] == campo)
                 and (inst is None or r['institucion'] == inst)])


# comprobación: pública + privada = total en cada región y ciclo, y el 20.1% de la pieza publicada
for reg in REG:
    for c in CICLOS + [None]:
        tot = corte(reg, c)
        pu, pr = corte(reg, c, 'PÚBLICO'), corte(reg, c, 'PARTICULAR')
        if any(pu[k] + pr[k] != tot[k] for k in K):
            sys.exit(f'ABORTA pública + privada no da el total: {reg} {c}')
rv = corte('Riviera Maya')
if f'{rv["lugares_sin_cubrir"] / rv["lugares"] * 100:.1f}' != '20.1':
    sys.exit('ABORTA el total de la Riviera no reproduce el 20.1% de educacion-superior-riviera-maya')

SEIS = 'Seis ciclos'
for n, reg, cab, a, b in [
        (3, 'Riviera Maya', 'sin_cubrir_riviera', 'lugares', 'lugares_sin_cubrir'),
        (4, 'Cancún', 'sin_cubrir_cancun', 'lugares', 'lugares_sin_cubrir'),
        (5, 'Riviera Maya', 'sin_inscripcion_riviera', 'solicitudes', 'no_admitidos'),
        (6, 'Cancún', 'sin_inscripcion_cancun', 'solicitudes', 'no_admitidos')]:
    if a == 'lugares':
        t = [['Ciclo', 'Sostenimiento', 'Lugares ofrecidos', 'Lugares sin cubrir', '% sin cubrir']]
    else:
        t = [['Ciclo', 'Sostenimiento', 'Solicitudes', 'Solicitudes sin inscripción', '% sin inscripción']]
    for c in CICLOS + [None]:
        for so, nom in SOS.items():
            v = corte(reg, c, so)
            t.append([c or SEIS, nom, f0(v[a]), f0(v[b]), pct(v[b], v[a])])
    escribe(f't{n}_{cab}.tsv', t)

# cifras de prosa: reparto de los lugares sin cubrir entre pública y privada
for reg, k in (('Riviera Maya', 'riv'), ('Cancún', 'cun')):
    pu, pr = corte(reg, None, 'PÚBLICO'), corte(reg, None, 'PARTICULAR')
    cifra(f'{k}_priv_pct_lugares_6', pct(pr['lugares'], pu['lugares'] + pr['lugares']))
    cifra(f'{k}_priv_pct_sin_cubrir_6', pct(pr['lugares_sin_cubrir'], pu['lugares_sin_cubrir'] + pr['lugares_sin_cubrir']))
    cifra(f'{k}_sin_cubrir_6', f0(pu['lugares_sin_cubrir'] + pr['lugares_sin_cubrir']))
    rep = []
    for c in CICLOS:
        a, b = corte(reg, c, 'PÚBLICO'), corte(reg, c, 'PARTICULAR')
        rep.append(b['lugares_sin_cubrir'] / (a['lugares_sin_cubrir'] + b['lugares_sin_cubrir']) * 100)
        cifra(f'{k}_priv_pct_sin_cubrir_{c}', f'{rep[-1]:.1f} %')
    cifra(f'{k}_priv_pct_sin_cubrir_min', f'{min(rep):.1f} %')
    cifra(f'{k}_priv_pct_sin_cubrir_max', f'{max(rep):.1f} %')
    cifra(f'{k}_ciclos_priv_mayoria', str(sum(x > 50 for x in rep)))
    # solicitudes sin inscripción: ciclos en que la pública tiene mayor proporción que la privada
    mas = sum(corte(reg, c, 'PÚBLICO')['no_admitidos'] / corte(reg, c, 'PÚBLICO')['solicitudes'] >
              corte(reg, c, 'PARTICULAR')['no_admitidos'] / corte(reg, c, 'PARTICULAR')['solicitudes'] for c in CICLOS)
    cifra(f'{k}_ciclos_pub_mas_sin_inscripcion', str(mas))

# Riviera: la privada sin 2020-2021, y la institución que concentra las solicitudes sin inscripción de ese ciclo
priv = [corte('Riviera Maya', c, 'PARTICULAR') for c in CICLOS[1:]]
r_pr = [x['no_admitidos'] / x['solicitudes'] * 100 for x in priv]
cifra('riv_priv_sin_insc_min_sin_2020', f'{min(r_pr):.1f} %')
cifra('riv_priv_sin_insc_max_sin_2020', f'{max(r_pr):.1f} %')
porinst = defaultdict(int)
for r in pc:
    if reg_de(r) == 'Riviera Maya' and r['ciclo'] == '2020-2021' and r['sostenimiento'] == 'PARTICULAR':
        porinst[r['institucion']] += int(r['no_admitidos'])
inst_max = max(porinst, key=porinst.get)
cifra('riv_2020_inst_max_sin_inscripcion', f0(porinst[inst_max]))

# Universidad Tecnológica de la Riviera Maya
UT = 'UNIVERSIDAD TECNOLÓGICA DE LA RIVIERA MAYA'
for c in ('2024-2025', '2025-2026'):
    v = corte('Riviera Maya', c, 'PÚBLICO', inst=UT)
    cifra(f'ut_lugares_{c}', f0(v['lugares']))
    cifra(f'ut_sin_cubrir_{c}', f0(v['lugares_sin_cubrir']))
    cifra(f'ut_nuevo_ingreso_{c}', f0(v['nuevo_ingreso']))
pub25 = corte('Riviera Maya', '2025-2026', 'PÚBLICO')['lugares_sin_cubrir']
cifra('ut_pct_de_sin_cubrir_pub_2025-2026', pct(corte('Riviera Maya', '2025-2026', 'PÚBLICO', inst=UT)['lugares_sin_cubrir'], pub25))

# ---------- campos, 2024-2025 y 2025-2026 ----------
n = 7
for reg, k in (('Riviera Maya', 'riviera'), ('Cancún', 'cancun')):
    for c in ('2025-2026', '2024-2025'):
        t = [['Campo de formación', 'Sostenimiento', 'Lugares ofrecidos', 'Lugares sin cubrir', '% sin cubrir', 'Programas']]
        for ca in sorted({r['campo_amplio'] for r in pc if reg_de(r) == reg and r['ciclo'] == c}):
            for so, nom in SOS.items():
                v = corte(reg, c, so, ca)
                if v['n']:
                    t.append([ca, nom, f0(v['lugares']), f0(v['lugares_sin_cubrir']), pct(v['lugares_sin_cubrir'], v['lugares']), str(v['n'])])
        escribe(f't{n}_campos_{k}_{c[:4]}_{c[7:]}.tsv', t)
        n += 1


# ---------- cobertura: CONAPO 20 a 24, y cotejo con el Censo 2020 ----------
def hoja(xlsx, nombre):
    z = zipfile.ZipFile(xlsx)
    ns = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
    sst = [''.join(t.text or '' for t in si.iter('{%s}t' % ns['m'])) for si in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si', ns)]
    wb = ET.fromstring(z.read('xl/workbook.xml'))
    rels = ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))
    rid = next(s.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id') for s in wb.find('m:sheets', ns) if s.get('name') == nombre)
    destino = next(r.get('Target') for r in rels if r.get('Id') == rid)
    for row in ET.fromstring(z.read('xl/' + destino.lstrip('/').removeprefix('xl/'))).iter('{%s}row' % ns['m']):
        d = {}
        for c in row.findall('m:c', ns):
            v = c.find('m:v', ns)
            if v is not None:
                d[re.match(r'[A-Z]+', c.get('r'))[0]] = sst[int(v.text)] if c.get('t') == 's' else v.text
        yield d


censo = defaultdict(dict)
for d in hoja(ruta('cpv2020_b_qroo_01_poblacion.xlsx'), '03'):
    m = re.match(r'\d{3} (.+)$', d.get('B', '') or '')
    e = re.match(r'(\d{2}) años$', d.get('C', '') or '')
    if m and e:
        censo[m[1]][int(e[1])] = int(float(d['D']))
    elif m and d.get('C') in ('Total', 'No especificado'):
        censo[m[1]][d['C']] = int(float(d['D']))
cn, cn_tot = defaultdict(int), defaultdict(int)
for r in csv.DictReader(open(ruta('pobproy_quinq1.csv'), encoding='utf-8')):
    if r['CLAVE_ENT'] == '23' and r['ANO'] in ('2020', '2025'):
        cn[(r['NOM_MUN'], r['ANO'])] += int(r['POB_20_24'])
        cn_tot[(r['NOM_MUN'], r['ANO'])] += int(r['POB_TOTAL'])
mat = {(r['municipio'], r['nivel']): r for r in csv.DictReader(open(ruta('anuies_norte_qroo_resumen_municipio_nivel.csv'), encoding='utf-8'))}
NIV = ['TÉCNICO SUPERIOR', 'LICENCIATURA UNIVERSITARIA Y TECNOLÓGICA', 'LICENCIATURA EN EDUCACIÓN NORMAL']
mt = lambda mu, c: sum(int(mat[(mu, nv)][c] or 0) for nv in NIV if (mu, nv) in mat)
mt_todos = lambda mu, c: int(mat[(mu, '')][c] or 0) if (mu, '') in mat else 0   # fila sin nivel = todos los niveles
MU = ['Solidaridad', 'Puerto Morelos', 'Tulum', 'Benito Juárez', 'Cozumel']
filas = {}
for mu in MU:
    filas[mu] = [mt(mu, 'matricula_2020_21'), cn[(mu, '2020')], mt(mu, 'matricula_2025_26'), cn[(mu, '2025')]]
    if 0 in filas[mu][1::2]:
        sys.exit(f'ABORTA sin población de 20 a 24: {mu}')
filas['Riviera Maya'] = [sum(filas[mu][i] for mu in REG['Riviera Maya']) for i in range(4)]
ORDEN = ['Solidaridad', 'Puerto Morelos', 'Tulum', 'Riviera Maya', 'Benito Juárez', 'Cozumel']
nom = lambda mu: NOM.get(mu, 'Riviera Maya, los tres municipios')
escribe('t1_cobertura_2020.tsv', [['Municipio', 'Matrícula 2020-2021', 'Jóvenes de 20 a 24, 2020', 'Por cada 100 jóvenes']] +
        [[nom(mu), f0(filas[mu][0]), f0(filas[mu][1]), tasa(filas[mu][0], filas[mu][1])] for mu in ORDEN])
escribe('t2_cobertura_2025.tsv', [['Municipio', 'Matrícula 2025-2026', 'Jóvenes de 20 a 24, 2025', 'Por cada 100 jóvenes']] +
        [[nom(mu), f0(filas[mu][2]), f0(filas[mu][3]), tasa(filas[mu][2], filas[mu][3])] for mu in ORDEN])
for mu in ORDEN:
    a20, p20, a25, p25 = filas[mu]
    k = 'riv' if mu == 'Riviera Maya' else mu
    cifra(f'jov_var_{k}', pct(p25 - p20, p20))
    cifra(f'mat_var_{k}', pct(a25 - a20, a20) if a20 else 'n. a.')
    if mu == 'Riviera Maya':
        continue
    ce = sum(censo[mu][e] for e in range(20, 25))
    cifra(f'censo_20_24_{mu}', f0(ce))
    cifra(f'censo_tasa_2020_{mu}', tasa(a20, ce))
    cifra(f'conapo_menos_censo_{mu}', f0(p20 - ce))
    cifra(f'conapo_menos_censo_pct_{mu}', pct(p20 - ce, ce))
    cifra(f'censo_total_{mu}', f0(censo[mu]['Total']))
    cifra(f'conapo_total_2020_{mu}', f0(cn_tot[(mu, '2020')]))
    cifra(f'conapo_menos_censo_total_pct_{mu}', pct(cn_tot[(mu, '2020')] - censo[mu]['Total'], censo[mu]['Total']))
    cifra(f'censo_no_especificado_{mu}', f0(censo[mu]['No especificado']))
    cifra(f'censo_no_especificado_pct_{mu}', pct(censo[mu]['No especificado'], censo[mu]['Total']))
ce_riv = sum(censo[mu][e] for mu in REG['Riviera Maya'] for e in range(20, 25))
cifra('censo_20_24_riv', f0(ce_riv))
cifra('censo_tasa_2020_riv', tasa(filas['Riviera Maya'][0], ce_riv))
cifra('conapo_menos_censo_riv', f0(filas['Riviera Maya'][1] - ce_riv))
cifra('conapo_menos_censo_pct_riv', pct(filas['Riviera Maya'][1] - ce_riv, ce_riv))
# matrícula de todos los niveles (la de educacion-superior-riviera-maya) y la de posgrado, para Método
for c, et in (('matricula_2020_21', '2020'), ('matricula_2025_26', '2025')):
    todos_niv = sum(mt_todos(mu, c) for mu in REG['Riviera Maya'])
    cifra(f'riv_matricula_todos_niveles_{et}', f0(todos_niv))
    cifra(f'riv_matricula_sin_tsu_lic_{et}', f0(todos_niv - filas['Riviera Maya'][0 if et == '2020' else 2]))
# ---------- datos de las gráficas (un TSV por gráfica; las mismas cifras que t1 a t4) ----------
escribe('g1_cobertura.tsv', [['Municipio', '2020', '2025']] +
        [[nom(mu).replace(', los tres municipios', ''), tasa(filas[mu][0], filas[mu][1]), tasa(filas[mu][2], filas[mu][3])] for mu in ORDEN])
for g, reg, cab in ((2, 'Riviera Maya', 'riviera'), (3, 'Cancún', 'cancun')):
    escribe(f'g{g}_sin_cubrir_{cab}.tsv', [['Ciclo', 'Pública', 'Privada']] +
            [[c, f0(corte(reg, c, 'PÚBLICO')['lugares_sin_cubrir']), f0(corte(reg, c, 'PARTICULAR')['lugares_sin_cubrir'])] for c in CICLOS])
escribe('cifras_prosa.tsv', [['clave', 'valor']] + CIFRAS)
TABLAS = sorted(f for f in os.listdir(AQUI) if re.match(r't\d+_.*\.tsv$', f))
print('tablas:', TABLAS)
print(f'cifras de prosa: {len(CIFRAS)}; institución de 2020-2021 con más solicitudes sin inscripción (privada): {inst_max}')
