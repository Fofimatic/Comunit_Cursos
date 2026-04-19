# Esquema del JSON de entrada — `build_course.py`

El generador espera un archivo JSON con la siguiente estructura. Solo los campos
marcados como **obligatorios** son requeridos; el resto se completan con valores
razonables por defecto.

## Estructura

```json
{
  "titulo": "string",                    // OBLIGATORIO
  "objetivo": "string",                  // opcional, pero recomendado
  "publico_objetivo": "string",          // opcional, default: "Adultos profesionales (andragogia)"
  "duracion_total_min": 60,              // opcional, default: 60
  "agenda": [                            // opcional; si se omite se autogenera
    { "item": "string", "min": 5 }
  ],
  "temas": [                             // OBLIGATORIO (minimo 1)
    {
      "titulo": "string",                // titulo visible en la diapositiva
      "contenido": ["bullet 1", "bullet 2"],
      "imagen_sugerida": "string",       // opcional, se menciona en el libreto
      "libreto": "string"                // opcional; si se omite se genera uno default
    }
  ],
  "cierre": {                            // opcional
    "mensaje": "string",
    "preguntas": ["string", "string"]
  }
}
```

## Mapeo a diapositivas

| Slide | Contenido de la plantilla | Que se diligencia |
|-------|---------------------------|-------------------|
| 1     | Portada ComunIT           | `titulo` del curso |
| 2     | Agenda                    | Items de `agenda` con minutos |
| 3     | Reglas de la capacitacion | Estatica — no se modifica |
| 4..N  | Plantilla de tema (se duplica) | `titulo` + bullets de `contenido` por cada elemento de `temas` |
| final | Cierre / contacto ComunIT | Estatica — no se modifica |

## Reglas de contenido (identidad ComunIT)

1. **Lenguaje claro y aplicable**: evita jergas y teorias abstractas. El publico
   son adultos profesionales — metodologia andragogica: aprendemos haciendo.
2. **Tono consultivo y empatico**: ver
   [brand.md](brand.md) para guia de voz y colores corporativos.
3. **No alterar la plantilla**: el script solo modifica texto de placeholders.
   Colores, layout, fuentes e imagenes se heredan intactos de
   `Plantillas comunit.pptx`.
4. **Bullets**: maximo 4-5 por diapositiva. Si un tema tiene mas puntos, mejor
   dividirlo en dos temas.
5. **Tiempo**: si `agenda` se omite, el script distribuye el tiempo restante
   equitativamente entre los temas tras reservar 5 min portada + 10 min reglas
   + 5 min cierre.

## Campo `libreto` por tema

Si lo provees, el texto se usa tal cual en el archivo de libreto Markdown. Usa
doble salto de linea (`\n\n`) para separar parrafos. Si lo omites, el generador
produce un guion default a partir del titulo y los bullets.

## Ejemplo minimo

```json
{
  "titulo": "Fundamentos de Power BI",
  "temas": [
    { "titulo": "¿Que es Power BI?", "contenido": ["Concepto", "Casos de uso"] },
    { "titulo": "Primer dashboard", "contenido": ["Conectar a datos", "Crear visual"] }
  ]
}
```

Con lo anterior el generador:
- Duracion total = 60 min (default)
- Agenda autogenerada: portada 5 + reglas 10 + 2 temas × 20 min + cierre 5
- Dos diapositivas de contenido + libreto default por tema
