"""Generate a shareable, completely synthetic regression case."""
import platform
from . import __version__
from .replay import interleave


def trial(pairs=3, missing=False, bug=False):
    front, back = list(range(1, pairs*2, 2)), list(range(2*pairs, 2 if missing else 0, -2))
    expected = "STOP" if missing else list(range(1, pairs*2+1))
    piles = (front, back)
    if bug:
        observed = [p for pair in zip(*piles) for p in pair]
    else:
        try:
            observed = [piles[s][p] for s, p, _ in interleave(len(front), len(back))]
        except ValueError:
            observed = "STOP"
    return dict(inputs=piles, expected=expected, actual=observed, passed=expected == observed)


def report(missing=False):
    before = trial(missing=missing, bug=True)
    after = trial(missing=missing)
    flag = " --missing" if missing else ""
    title = "La última cara desaparece" if missing else "Los reversos se intercalan en orden incorrecto"
    ticks = chr(96)*3
    return f"""# {title}

Caso sintético de regresión para Trazo {__version__} · Python {platform.python_version()} · {platform.system()}.
El fallo se inyecta en el ejemplo. El estado del documento de la persona queda fuera del informe.

## Pasos

1. Desde el repositorio con las dependencias instaladas, cargar las pilas ficticias {before['inputs'][0]} y {before['inputs'][1]}.
2. Probar la variante que empareja las pilas directamente.
3. Repetir con inversión de reversos y comprobación de tamaños.

{ticks}sh
python -m trazo reproduce{flag} --bug
python -m trazo reproduce{flag}
{ticks}

## Comprobación

- Esperado · {before['expected']}
- Con fallo inyectado · {before['actual']} (código 1)
- Con la regla actual · {after['actual']} (código {0 if after['passed'] else 1})

STOP indica una parada sin guardar archivo. Repetir ambas órdenes antes de cerrar la incidencia.
"""
