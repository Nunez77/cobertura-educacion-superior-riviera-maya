# Cobertura de educación superior y pública contra privada en la Riviera Maya

Datos y código de las tablas y gráficas de la pieza del Riviera Maya Economic Pulse sobre cobertura de educación
superior e instituciones públicas y privadas en la Riviera Maya (Playa del Carmen, Puerto Morelos y Tulum), con
Cancún como comparación.

## Qué hay aquí

```
genera_tablas.py   Genera las diez tablas, los datos de las tres gráficas y las cifras de prosa desde insumos/,
                   verificando el sello de cada insumo antes de leerlo
insumos/           Derivados de la base del Pulse sobre la ANUIES (los mismos de educacion-superior-riviera-maya),
                   la proyección municipal de CONAPO y el tabulado de población por edad del Censo 2020 de
                   Quintana Roo (INEGI), sellados (SHA256SUMS.txt); demanda_oferta.py documenta los filtros de ANUIES
data/              Las tablas de la pieza en CSV (t1 a t10), los datos de las gráficas (g1 a g3) y cifras_prosa.csv
```

| Archivo | Contenido |
|---|---|
| `t1_cobertura_2020.csv` | Matrícula de técnico superior y licenciatura 2020-2021, jóvenes de 20 a 24 años en 2020 (CONAPO) y estudiantes por cada 100, por municipio |
| `t2_cobertura_2025.csv` | Lo mismo con la matrícula 2025-2026 y la población de 2025 |
| `t3_sin_cubrir_riviera.csv` | Lugares de nuevo ingreso ofrecidos y sin cubrir, pública y privada, por ciclo, Riviera Maya |
| `t4_sin_cubrir_cancun.csv` | Lo mismo para Benito Juárez |
| `t5_sin_inscripcion_riviera.csv` | Solicitudes y solicitudes sin inscripción, pública y privada, por ciclo, Riviera Maya |
| `t6_sin_inscripcion_cancun.csv` | Lo mismo para Benito Juárez |
| `t7` a `t10` | Lugares ofrecidos y sin cubrir por campo amplio y sostenimiento, con el número de programas: Riviera Maya y Benito Juárez, 2025-2026 y 2024-2025 |
| `g1` a `g3` | Datos de las gráficas: estudiantes por cada 100 jóvenes, y lugares sin cubrir por ciclo y sostenimiento |

## Reproducir

```sh
cd insumos && shasum -a 256 -c <(grep -v '^#' SHA256SUMS.txt) && cd ..
python3 -I genera_tablas.py     # escribe t*.tsv, g*.tsv y cifras_prosa.tsv junto al script
```

Los TSV que escribe el script son, celda por celda, los CSV de `data/`.

## Notas de método

- **Cobertura:** matrícula de técnico superior universitario, licenciatura universitaria y tecnológica y licenciatura
  en educación normal, por cada 100 personas de 20 a 24 años. Población de CONAPO (proyección municipal 1990-2040,
  grupo quinquenal tal cual, hombres más mujeres, mitad de año), sin estimar edades sueltas. Matrícula de 2020 = ciclo
  2020-2021; de 2025 = ciclo 2025-2026.
- **La matrícula es la de las escuelas del municipio, no la de sus residentes.** Mide la oferta frente a la población
  joven, no cuántos jóvenes del municipio estudian. No es una tasa de cobertura por edad.
- **Cotejo:** el Censo 2020 (15 de marzo de 2020) da menos jóvenes de 20 a 24 que CONAPO 2020 en los cinco
  municipios; las cifras están en `cifras_prosa.csv` (claves `censo_*` y `conapo_menos_censo_*`).
- **Sostenimiento:** el de la ANUIES, público o particular («privado»).
- **La ANUIES no registra admitidos.** Solicitudes sin inscripción = solicitudes de nuevo ingreso menos nuevo ingreso
  (`SNI - NI`); lugares sin cubrir = lugares ofertados menos nuevo ingreso (`LO_REAL - NI`); por programa y ciclo,
  cero si el nuevo ingreso es mayor. Las solicitudes no son personas.
- Se excluyen los registros sin convocatoria y los que reportan las mismas solicitudes que lugares con un nuevo
  ingreso menor, como en `insumos/demanda_oferta.py`.

## Fuentes

ANUIES, anuario estadístico (consulta pública por programa). CONAPO, proyecciones de la población de los municipios
de México 1990-2040 (datos.gob.mx). INEGI, Censo de Población y Vivienda 2020, tabulados del cuestionario básico,
Quintana Roo.

## Licencias

Código: MIT (`LICENSE`). Datos derivados: CC BY 4.0 (`LICENSE-DATA`). Los archivos de CONAPO e INEGI en `insumos/`
se reproducen tal como los publican sus fuentes, bajo sus propios términos de uso.
