#!/usr/bin/env python3
"""Estandariza los textos del catálogo con las reglas de data/catalogo.json → "estandar".

- Nombre de la entidad: solo si estandar.entidad tiene valor (hoy vacío: cada texto conserva
  la forma de su documento original).
- Tildes en las palabras de los objetos (estandar.tildes).
- Un solo nombre por código de rubro (estandar.rubros).

Uso:  python3 tools/estandarizar.py [ruta/catalogo.json]   (muestra y aplica los cambios)
Las mismas reglas las aplica el programa al importar un Word (src/importar.js).
"""
import json, re, sys
from pathlib import Path

RUTA = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / 'data' / 'catalogo.json')
ENT_RE = r'(?:E\.?\s?S\.?\s?E\.?|EMPRESA SOCI?AL DEL ESTADO)\s+HOSPITA?L?\s+LOCAL\s+(?:DE\s+)?MAR[IÍ]A\s+LA\s+BAJA(?:\s*[-–]\s*BOL[IÍ]VAR)?'


CORTE_RE = r'\s+(?:\d+\.\d+\.?\s*OBLIGACIONES GENERALES.*|CONTRATANTE:\s*1\).*)$'


def objeto(txt, E):
    # Si el Word tenía pegada la sección siguiente (obligaciones), se corta.
    nuevo = re.sub(CORTE_RE, '', txt, flags=re.S)
    if E.get('entidad'):
        nuevo = re.sub(ENT_RE, E['entidad'], nuevo)
    for mal, bien in E['tildes'].items():
        nuevo = re.sub(r'(?<![A-ZÁÉÍÓÚÑ])' + mal + r'(?![A-ZÁÉÍÓÚÑ])', bien, nuevo)
    for mal, bien in E.get('frases', {}).items():
        nuevo = nuevo.replace(mal, bien)
    return re.sub(r'\s+', ' ', nuevo).strip()


def main():
    d = json.loads(RUTA.read_text(encoding='utf-8'))
    E = d['estandar']
    cambios = 0
    for p in d['perfiles']:
        o = objeto(p['objeto'], E)
        if o != p['objeto']:
            print(f"· {p['nombre']}\n    antes: {p['objeto'][:150]}\n    ahora: {o[:150]}")
            p['objeto'] = o; cambios += 1
        # nombre de la entidad también dentro de obligaciones, alcances y demás textos
        for campo in (('obligaciones', 'alcances', 'necesidad', 'conveniencia', 'consideraciones') if E.get('entidad') else ()):
            nuevo = [re.sub(ENT_RE, E['entidad'], x, flags=re.I) for x in p.get(campo, [])]
            if nuevo != p.get(campo, []):
                print(f"· {p['nombre']}: entidad en {campo}")
                p[campo] = nuevo; cambios += 1
        r = E['rubros'].get(p['rubro'])
        if r and p['rubroNombre'] != r:
            print(f"· {p['nombre']}: rubro «{p['rubroNombre']}» → «{r}»")
            p['rubroNombre'] = r; cambios += 1
    RUTA.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'{cambios} cambios en {RUTA}')


if __name__ == '__main__':
    main()
