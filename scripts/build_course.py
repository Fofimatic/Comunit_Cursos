"""Generador de cursos ComunIT.

Toma un JSON con la investigacion del curso y produce:
  1. Un PPTX basado en `Plantillas comunit.pptx` con el contenido diligenciado,
     respetando la identidad de marca (no altera layout, fuentes ni colores).
  2. Un libreto en Markdown con el guion de cada diapositiva, pensado para que
     cualquier facilitador pueda dictar la sesion.

Uso:
    python build_course.py curso.json
    python build_course.py curso.json --template "Plantillas comunit.pptx" --out-dir out

Reglas de diseno:
  - Slide 1 (Portada): se actualiza el subtitulo con el titulo del curso.
  - Slide 2 (Agenda): se reescribe con items + tiempos.
  - Slide 3 (Reglas de la capacitacion): NO se toca (estatica).
  - Slide 4 (Tema generico): se duplica una vez por tema; cada copia recibe
    titulo + bullets de contenido.
  - Slide final (Cierre/contacto): NO se toca (estatica).
"""

from __future__ import annotations

import argparse
import copy
import json
import re
import sys
from pathlib import Path
from typing import Any

from pptx import Presentation
from pptx.util import Pt


# --- Constantes de marca -----------------------------------------------------
# Fuente oficial: https://comunit.co/ + logo oficial.
BRAND = {
    "nombre": "ComunIT",
    "tagline": "Tu aliado tecnologico",
    "claim": "Hacemos comun el acceso a las tecnologias de informacion",
    "colores": {
        "amarillo": "#F5D218",   # Color corporativo (acentos, logo)
        "gris_texto": "#32373C", # Texto principal
        "blanco": "#FFFFFF",     # Fondo
    },
    "tono": "Consultivo, empatico, orientado a soluciones reales",
}

# La plantilla ubica los temas entre la slide 3 (reglas) y la ultima (cierre).
IDX_PORTADA = 0
IDX_AGENDA = 1
IDX_REGLAS = 2         # no se modifica
IDX_TEMA_PROTO = 3     # se duplica por cada tema
# La ultima slide es el cierre; no se modifica.


# --- Utilidades de texto -----------------------------------------------------
def _sanitize_filename(text: str) -> str:
    text = re.sub(r"[^\w\s-]", "", text, flags=re.UNICODE).strip()
    text = re.sub(r"\s+", "_", text)
    return text[:80] or "curso"


def _replace_paragraph_text(paragraph, new_text: str, *, size_pt: float | None = None, bold: bool | None = None) -> None:
    """Reemplaza el texto de un parrafo preservando el formato del primer run."""
    runs = paragraph.runs
    if not runs:
        # Sin runs -> crear uno basico
        run = paragraph.add_run()
        run.text = new_text
        if size_pt:
            run.font.size = Pt(size_pt)
        if bold is not None:
            run.font.bold = bold
        return

    # Conservar el primer run, limpiar el resto.
    first = runs[0]
    first.text = new_text
    for run in runs[1:]:
        run.text = ""


def _set_text_frame(text_frame, lines: list[str], *, base_size_pt: float | None = None) -> None:
    """Reescribe un text_frame con la lista de lineas dadas, preservando estilo.

    Reusa el primer parrafo como plantilla de estilo y elimina los sobrantes del
    XML para evitar lineas en blanco residuales de la plantilla.
    """
    paragraphs = list(text_frame.paragraphs)
    if not paragraphs:
        return

    # Reusar el primer parrafo (mantiene estilo del theme).
    _replace_paragraph_text(paragraphs[0], lines[0] if lines else "")

    # Eliminar parrafos sobrantes del XML.
    txBody = text_frame._txBody
    for p in paragraphs[1:]:
        txBody.remove(p._p)

    # Agregar parrafos nuevos para el resto de lineas.
    for line in lines[1:]:
        p = text_frame.add_paragraph()
        run = p.add_run()
        run.text = line
        if base_size_pt:
            run.font.size = Pt(base_size_pt)


# --- Operaciones sobre la plantilla ------------------------------------------
def _get_shape_by_name(slide, name: str):
    for shape in slide.shapes:
        if shape.name == name:
            return shape
    return None


def _get_shape_by_text_contains(slide, needle: str):
    for shape in slide.shapes:
        if shape.has_text_frame and needle.lower() in shape.text_frame.text.lower():
            return shape
    return None


def _update_portada(slide, titulo: str) -> None:
    target = _get_shape_by_name(slide, "Subtitle 1") or _get_shape_by_text_contains(slide, "Titulo de la session")
    if target and target.has_text_frame:
        _set_text_frame(target.text_frame, [titulo])


def _update_agenda(slide, titulo: str, agenda: list[dict]) -> None:
    # Titulo de la slide queda "Agenda" (ya esta). Reescribimos el subtitulo con la lista.
    subt = _get_shape_by_name(slide, "Subtitle 2") or _get_shape_by_text_contains(slide, "Titulo de la session")
    if not subt or not subt.has_text_frame:
        return

    lines = [f"{item['item']} — {item['min']} min" for item in agenda]
    _set_text_frame(subt.text_frame, lines, base_size_pt=24)


def _duplicate_slide(prs, slide) -> Any:
    """Duplica una slide existente anadiendola al final de la presentacion."""
    # Clonar la parte XML y relaciones.
    new_slide = prs.slides.add_slide(slide.slide_layout)
    # Limpiar las shapes autogeneradas del layout.
    spTree = new_slide.shapes._spTree
    for child in list(spTree):
        # conservar los elementos no-shape (nvGrpSpPr, grpSpPr)
        if child.tag.endswith("}nvGrpSpPr") or child.tag.endswith("}grpSpPr"):
            continue
        spTree.remove(child)
    # Copiar cada shape de la slide original.
    for shape in slide.shapes:
        el = shape.element
        spTree.append(copy.deepcopy(el))
    return new_slide


def _move_slide_to_index(prs, slide, new_index: int) -> None:
    xml_slides = prs.slides._sldIdLst
    slides = list(xml_slides)
    # Encontrar el sldId que referencia la slide.
    target_rId = slide.slide_id
    match = None
    for sld in slides:
        if int(sld.get("id")) == target_rId:
            match = sld
            break
    if match is None:
        return
    xml_slides.remove(match)
    xml_slides.insert(new_index, match)


def _fill_tema(slide, titulo: str, contenido: list[str]) -> None:
    # Titulo.
    title_shape = _get_shape_by_name(slide, "Título 1") or _get_shape_by_text_contains(slide, "Titulo del tema")
    if title_shape and title_shape.has_text_frame:
        _set_text_frame(title_shape.text_frame, [titulo])

    # Contenido (subtitulo).
    body_shape = _get_shape_by_name(slide, "Subtítulo 2") or _get_shape_by_text_contains(slide, "Contenido del tema")
    if body_shape and body_shape.has_text_frame:
        lines = [f"• {item}" for item in contenido]
        _set_text_frame(body_shape.text_frame, lines or [""], base_size_pt=20)


def _remove_slide(prs, slide) -> None:
    """Elimina una slide de la presentacion."""
    xml_slides = prs.slides._sldIdLst
    slides = list(xml_slides)
    for sld in slides:
        rId = sld.get(
            "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
        )
        related = prs.part.related_part(rId) if rId else None
        if related is slide.part:
            xml_slides.remove(sld)
            prs.part.drop_rel(rId)
            return


# --- Agenda automatica -------------------------------------------------------
def _auto_agenda(titulo: str, duracion_total: int, temas: list[dict]) -> list[dict]:
    """Genera una agenda balanceada si el usuario no la entrega explicita."""
    n = len(temas)
    fijo = 5 + 10 + 5  # portada + reglas + cierre
    resto = max(duracion_total - fijo, n * 5)
    por_tema = max(resto // max(n, 1), 5)
    agenda = [
        {"item": titulo, "min": 5},
        {"item": "Reglas de la capacitacion", "min": 10},
    ]
    for tema in temas:
        agenda.append({"item": tema["titulo"], "min": por_tema})
    agenda.append({"item": "Cierre y preguntas", "min": 5})
    return agenda


# --- Libreto -----------------------------------------------------------------
def _render_libreto(course: dict, agenda: list[dict]) -> str:
    titulo = course["titulo"]
    objetivo = course.get("objetivo", "")
    publico = course.get("publico_objetivo", "Adultos profesionales (andragogia)")
    duracion = course.get("duracion_total_min", sum(a["min"] for a in agenda))
    temas = course["temas"]

    md: list[str] = []
    md.append(f"# Libreto — {titulo}")
    md.append("")
    md.append(f"**Duracion total:** {duracion} min  |  **Publico:** {publico}")
    if objetivo:
        md.append("")
        md.append(f"**Objetivo:** {objetivo}")
    md.append("")
    md.append("> Identidad de marca: ComunIT — tono consultivo, empatico y orientado a soluciones reales. Lenguaje claro, sin jerga innecesaria, con ejemplos aplicables al trabajo del participante.")
    md.append("")
    md.append("---")

    # Slide 1
    md.append("")
    md.append(f"## Diapositiva 1 — Portada ({agenda[0]['min']} min)")
    md.append("")
    md.append(f"**Se muestra:** Titulo del curso: *{titulo}*.")
    md.append("")
    md.append("**Guion:**")
    if objetivo:
        obj_txt = objetivo.rstrip(".").strip()
        intro_linea = f"Hoy el objetivo es claro: {obj_txt}."
    else:
        intro_linea = "Hoy vamos a recorrer este tema juntos, paso a paso."
    md.append(f"> Buenos dias / buenas tardes. Bienvenidos a la sesion *{titulo}*. Soy [nombre del facilitador]. {intro_linea} Antes de comenzar, les pido un minuto para revisar la agenda y las reglas que haran esta sesion mas productiva para todos.")

    # Slide 2 — Agenda
    md.append("")
    md.append(f"## Diapositiva 2 — Agenda ({agenda[1]['min']} min)")
    md.append("")
    md.append("**Se muestra:**")
    for item in agenda:
        md.append(f"- {item['item']} — {item['min']} min")
    md.append("")
    md.append("**Guion:**")
    md.append("> Esta es la ruta que vamos a seguir. Cada bloque tiene un tiempo asignado para respetar su agenda. Si en algun momento necesitan una pausa o quieren profundizar un tema, lo coordinamos. Recuerden: esta sesion es para ustedes, asi que participen con preguntas cuando algo no quede claro.")

    # Slide 3 — Reglas (estatica)
    md.append("")
    md.append("## Diapositiva 3 — Reglas de la capacitacion (estatica)")
    md.append("")
    md.append("**Se muestra:** Busca un cafe o agua, sigue los ejemplos (aprendemos haciendo), lo que no entiendas coméntalo.")
    md.append("")
    md.append("**Guion:**")
    md.append("> Tres reglas simples: primero, estan en su casa / oficina, asi que tengan un cafe o agua a la mano. Segundo, vamos a usar metodologia andragogica — aprendemos haciendo, siguiendo ejemplos reales. Y tercero, si algo no queda claro, comentenlo al instante; no hay preguntas tontas.")

    # Slides de temas
    for i, tema in enumerate(temas):
        min_tema = agenda[2 + i]["min"] if 2 + i < len(agenda) else 15
        md.append("")
        md.append(f"## Diapositiva {4 + i} — {tema['titulo']} ({min_tema} min)")
        md.append("")
        md.append("**Se muestra:**")
        for bullet in tema.get("contenido", []):
            md.append(f"- {bullet}")
        if tema.get("imagen_sugerida"):
            md.append(f"- *(Imagen sugerida: {tema['imagen_sugerida']})*")
        md.append("")
        md.append("**Guion:**")
        guion = tema.get("libreto") or _guion_default(tema)
        for parrafo in guion.split("\n\n"):
            md.append(f"> {parrafo.strip()}")
            md.append(">")
        if md[-1] == ">":
            md.pop()

    # Slide final — Cierre (estatica)
    md.append("")
    md.append(f"## Diapositiva {4 + len(temas)} — Cierre y contacto (estatica)")
    md.append("")
    md.append("**Se muestra:** Datos de contacto ComunIT (ventas@comunit.co, +57 300 876 9660, 604 444 93 58).")
    md.append("")
    md.append("**Guion:**")
    cierre = course.get("cierre", {})
    mensaje = cierre.get("mensaje") or f"Hemos recorrido los puntos clave de {titulo}. La idea es que puedan aplicarlo en su dia a dia, no que memoricen teoria."
    md.append(f"> {mensaje} Gracias por su tiempo. Si tienen dudas despues de la sesion, aqui estan los canales de ComunIT para seguir acompanandolos.")
    if cierre.get("preguntas"):
        md.append("")
        md.append("**Preguntas de cierre sugeridas:**")
        for q in cierre["preguntas"]:
            md.append(f"- {q}")

    md.append("")
    return "\n".join(md)


def _guion_default(tema: dict) -> str:
    titulo = tema["titulo"]
    bullets = tema.get("contenido", [])
    intro = f"Vamos a entrar a *{titulo}*. La idea aqui es que, al salir de este bloque, puedan reconocer y aplicar los conceptos centrales en un escenario real."
    if not bullets:
        return intro
    cuerpo = " ".join(
        f"Primero, {bullets[0].lower()}. " if i == 0 else
        f"Luego, {b.lower()}. " if i < len(bullets) - 1 else
        f"Y para cerrar, {b.lower()}."
        for i, b in enumerate(bullets)
    )
    outro = "Antes de seguir: ¿tienen algun caso en su trabajo donde esto ya les esta pasando? Compartanlo y lo aterrizamos."
    return f"{intro}\n\n{cuerpo}\n\n{outro}"


# --- Pipeline principal ------------------------------------------------------
def build_course(
    course: dict,
    template_path: Path,
    out_dir: Path,
    libreto_dir: Path,
) -> tuple[Path, Path]:
    titulo = course["titulo"]
    temas = course.get("temas") or []
    if not temas:
        raise ValueError("El JSON del curso debe incluir al menos un tema en 'temas'.")

    duracion_total = course.get("duracion_total_min", 60)
    agenda = course.get("agenda") or _auto_agenda(titulo, duracion_total, temas)

    prs = Presentation(str(template_path))
    slides = list(prs.slides)
    if len(slides) < 5:
        raise ValueError(
            f"La plantilla debe tener al menos 5 diapositivas (tiene {len(slides)}). "
            "Revisa 'Plantillas comunit.pptx'."
        )

    # 1. Portada
    _update_portada(slides[IDX_PORTADA], titulo)

    # 2. Agenda
    _update_agenda(slides[IDX_AGENDA], titulo, agenda)

    # 3. Reglas: no tocar.

    # 4. Temas: la slide 4 es el prototipo. Rellenar con el primer tema; para los
    #    demas, duplicar e insertar antes del cierre.
    proto = slides[IDX_TEMA_PROTO]
    cierre_slide = slides[-1]

    _fill_tema(proto, temas[0]["titulo"], temas[0].get("contenido", []))

    cierre_index_original = len(list(prs.slides)) - 1  # posicion del cierre
    for tema in temas[1:]:
        nueva = _duplicate_slide(prs, proto)
        _fill_tema(nueva, tema["titulo"], tema.get("contenido", []))
        # Mover la nueva slide justo antes del cierre.
        new_total = len(list(prs.slides))
        _move_slide_to_index(prs, nueva, new_total - 2)

    # Guardar PPTX
    out_dir.mkdir(parents=True, exist_ok=True)
    libreto_dir.mkdir(parents=True, exist_ok=True)

    safe = _sanitize_filename(titulo)
    pptx_out = out_dir / f"Plantillas comunit_{safe}.pptx"
    libreto_out = libreto_dir / f"Libreto_{safe}.md"

    prs.save(str(pptx_out))

    libreto_md = _render_libreto(course, agenda)
    libreto_out.write_text(libreto_md, encoding="utf-8")

    return pptx_out, libreto_out


# --- CLI ---------------------------------------------------------------------
def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generador de cursos ComunIT (PPTX + libreto).")
    parser.add_argument("input_json", type=Path, help="Archivo JSON con el curso.")
    parser.add_argument(
        "--template",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "Plantillas comunit.pptx",
        help="Ruta a la plantilla PPTX.",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "out",
        help="Carpeta de salida para el PPTX.",
    )
    parser.add_argument(
        "--libreto-dir",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "libretos",
        help="Carpeta de salida para el libreto .md.",
    )
    args = parser.parse_args(argv)

    if not args.input_json.exists():
        print(f"[error] no existe {args.input_json}", file=sys.stderr)
        return 2
    if not args.template.exists():
        print(f"[error] no existe la plantilla {args.template}", file=sys.stderr)
        return 2

    course = json.loads(args.input_json.read_text(encoding="utf-8"))
    pptx_out, libreto_out = build_course(
        course=course,
        template_path=args.template,
        out_dir=args.out_dir,
        libreto_dir=args.libreto_dir,
    )

    print(f"[ok] PPTX:    {pptx_out}")
    print(f"[ok] Libreto: {libreto_out}")
    print(f"[info] Marca: {BRAND['nombre']} — {BRAND['tagline']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
