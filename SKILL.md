---
name: Comunit_Cursos
description: Proyecto del generador de cursos ComunIT. Produce PPTX (plantilla oficial) + libreto Markdown a partir de un JSON con la investigacion del curso. Respeta la identidad de marca (amarillo #F5D218, gris #32373C, Segoe UI/Calibri) sin alterar el layout de la plantilla.
---

# Comunit_Cursos — Proyecto

Generador automatizado de diapositivas y libreto para cursos de capacitacion de
ComunIT. El skill global vive en `~/.claude/skills/comunit-cursos/SKILL.md` y se
activa automaticamente cuando pides crear un curso; este archivo documenta el
proyecto para uso manual.

## Estructura

```
Comunit_Cursos/
├── Plantillas comunit.pptx          # Plantilla oficial (no modificar)
├── Comunit_ejemplosalida.pptx       # Ejemplo de salida previo (referencia)
├── brand.md                          # Guia de identidad de marca ComunIT
├── SKILL.md                          # Este archivo
├── scripts/
│   ├── build_course.py               # Generador PPTX + libreto
│   └── course_input.schema.md        # Esquema del JSON de entrada
├── examples/
│   └── ejemplo_curso.json            # Ejemplo funcional (Power Automate)
├── out/                              # PPTX generados
└── libretos/                         # Libretos .md generados
```

## Uso rapido

```bash
# Generar un curso
python scripts/build_course.py examples/ejemplo_curso.json

# Con plantilla y salida custom
python scripts/build_course.py mi_curso.json --template "Plantillas comunit.pptx" --out-dir out
```

Outputs:

- `out/Plantillas comunit_{Titulo}.pptx`
- `libretos/Libreto_{Titulo}.md`

## Como funciona

1. **Entrada**: JSON con `titulo`, `temas[]` (titulo + bullets + libreto opcional), y
   opcionalmente `objetivo`, `publico_objetivo`, `duracion_total_min`, `agenda`, `cierre`.
   Ver [scripts/course_input.schema.md](scripts/course_input.schema.md).

2. **Proceso**:
   - Slide 1 (Portada) → se escribe el titulo del curso.
   - Slide 2 (Agenda) → se escribe la lista de items con minutos.
   - Slide 3 (Reglas) → se deja intacta.
   - Slide 4 (Tema generico) → se duplica una vez por tema y se diligencia con
     titulo + bullets; copias se insertan antes del cierre.
   - Slide final (Cierre/contacto) → se deja intacta.
   - Libreto Markdown se genera con un bloque por diapositiva: **Se muestra** + **Guion**.

3. **Salida**: ambos archivos listos para dictar la sesion.

## Regla criticas

- **No modificar `Plantillas comunit.pptx`** — es la fuente de identidad visual.
- **Respetar la guia de marca** (ver [brand.md](brand.md)): colores, fuentes, tono.
- **Contenido aplicable**: publico adulto, metodologia andragogica — nada de teoria abstracta.

## Dependencias

- Python 3.10+
- `python-pptx >= 1.0`

```bash
pip install python-pptx
```

## Cuando usar este skill (manual)

Cuando necesites crear diapositivas para un curso y un libreto para dictarlo,
sobre cualquier tema tech: desarrollo, infraestructura, Power Platform,
analitica, cloud, data, IA aplicada. La activacion automatica la maneja el
skill global `~/.claude/skills/comunit-cursos/SKILL.md`.

## Ejemplos de entrada/salida

- Entrada: [examples/ejemplo_curso.json](examples/ejemplo_curso.json)
- Salida PPTX de referencia: `Comunit_ejemplosalida.pptx`
- Salida generada: `out/Plantillas comunit_Introduccion_a_Power_Automate.pptx` + `libretos/Libreto_Introduccion_a_Power_Automate.md`
