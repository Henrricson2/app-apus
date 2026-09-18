from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, PageBreak,
    Table, TableStyle, KeepTogether, Flowable, HRFlowable
)
from reportlab.lib.colors import HexColor
from pathlib import Path


OUT = Path("data/exports/Presupuesto_Henrricson_Expediente_Tecnico.pdf")
OUT.parent.mkdir(parents=True, exist_ok=True)


# Brand palette: professional navy with teal, orange and warm gold accents.
NAVY = HexColor("#17324D")
NAVY_2 = HexColor("#214E6B")
TEAL = HexColor("#218C84")
TEAL_LIGHT = HexColor("#E6F3F1")
ORANGE = HexColor("#E9783F")
GOLD = HexColor("#E8B44C")
RED = HexColor("#C84C4C")
INK = HexColor("#263746")
MUTED = HexColor("#5F7180")
LIGHT = HexColor("#F5F7F8")
LIGHT_BLUE = HexColor("#EAF1F6")
LINE = HexColor("#D6E0E6")
WHITE = colors.white


styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name="CoverBrand", parent=styles["Normal"], fontName="Helvetica-Bold",
    fontSize=10, leading=12, textColor=WHITE, alignment=TA_CENTER,
    tracking=1.8, spaceAfter=10
))
styles.add(ParagraphStyle(
    name="CoverTitle", parent=styles["Normal"], fontName="Helvetica-Bold",
    fontSize=28, leading=31, textColor=WHITE, alignment=TA_CENTER,
    spaceAfter=10
))
styles.add(ParagraphStyle(
    name="CoverSub", parent=styles["Normal"], fontName="Helvetica",
    fontSize=12, leading=17, textColor=HexColor("#DCE8EF"), alignment=TA_CENTER,
    spaceAfter=6
))
styles.add(ParagraphStyle(
    name="CoverMeta", parent=styles["Normal"], fontName="Helvetica",
    fontSize=9.5, leading=13, textColor=HexColor("#E4EEF3"), alignment=TA_CENTER
))
styles.add(ParagraphStyle(
    name="DocTitle", parent=styles["Normal"], fontName="Helvetica-Bold",
    fontSize=23, leading=27, textColor=NAVY, alignment=TA_LEFT, spaceAfter=8
))
styles.add(ParagraphStyle(
    name="DocSub", parent=styles["Normal"], fontName="Helvetica",
    fontSize=10.5, leading=14, textColor=MUTED, alignment=TA_LEFT, spaceAfter=14
))
styles.add(ParagraphStyle(
    name="H1x", parent=styles["Heading1"], fontName="Helvetica-Bold",
    fontSize=16.5, leading=20, textColor=NAVY, spaceBefore=4, spaceAfter=9,
    keepWithNext=True
))
styles.add(ParagraphStyle(
    name="H2x", parent=styles["Heading2"], fontName="Helvetica-Bold",
    fontSize=12, leading=15, textColor=TEAL, spaceBefore=9, spaceAfter=5,
    keepWithNext=True
))
styles.add(ParagraphStyle(
    name="H3x", parent=styles["Heading3"], fontName="Helvetica-Bold",
    fontSize=10.2, leading=13, textColor=NAVY_2, spaceBefore=7, spaceAfter=3,
    keepWithNext=True
))
styles.add(ParagraphStyle(
    name="Bodyx", parent=styles["BodyText"], fontName="Helvetica",
    fontSize=8.8, leading=12.4, textColor=INK, spaceAfter=5
))
styles.add(ParagraphStyle(
    name="BodySmall", parent=styles["BodyText"], fontName="Helvetica",
    fontSize=7.8, leading=10.5, textColor=INK, spaceAfter=3
))
styles.add(ParagraphStyle(
    name="BodyMuted", parent=styles["BodyText"], fontName="Helvetica-Oblique",
    fontSize=8.2, leading=11.2, textColor=MUTED, spaceAfter=5
))
styles.add(ParagraphStyle(
    name="Bulletx", parent=styles["BodyText"], fontName="Helvetica",
    fontSize=8.7, leading=12, leftIndent=12, firstLineIndent=-8,
    textColor=INK, bulletIndent=0, spaceAfter=2
))
styles.add(ParagraphStyle(
    name="CalloutTitle", parent=styles["BodyText"], fontName="Helvetica-Bold",
    fontSize=9.6, leading=12, textColor=NAVY, spaceAfter=3
))
styles.add(ParagraphStyle(
    name="CalloutBody", parent=styles["BodyText"], fontName="Helvetica",
    fontSize=8.5, leading=11.8, textColor=INK, spaceAfter=0
))
styles.add(ParagraphStyle(
    name="TableHead", parent=styles["BodyText"], fontName="Helvetica-Bold",
    fontSize=7.4, leading=9.2, textColor=WHITE, alignment=TA_LEFT
))
styles.add(ParagraphStyle(
    name="TableCell", parent=styles["BodyText"], fontName="Helvetica",
    fontSize=7.1, leading=9.3, textColor=INK, alignment=TA_LEFT
))
styles.add(ParagraphStyle(
    name="TableCellSmall", parent=styles["BodyText"], fontName="Helvetica",
    fontSize=6.55, leading=8.3, textColor=INK, alignment=TA_LEFT
))
styles.add(ParagraphStyle(
    name="TableCellBold", parent=styles["BodyText"], fontName="Helvetica-Bold",
    fontSize=7.1, leading=9.3, textColor=NAVY, alignment=TA_LEFT
))
styles.add(ParagraphStyle(
    name="NumberBig", parent=styles["Normal"], fontName="Helvetica-Bold",
    fontSize=21, leading=24, textColor=ORANGE, alignment=TA_CENTER
))
styles.add(ParagraphStyle(
    name="NumberLabel", parent=styles["Normal"], fontName="Helvetica-Bold",
    fontSize=7.5, leading=9, textColor=NAVY, alignment=TA_CENTER
))


def p(text, style="Bodyx"):
    return Paragraph(text, styles[style])


def bullet(text):
    return Paragraph("- " + text, styles["Bulletx"])


def h1(text):
    return Paragraph(text, styles["H1x"])


def h2(text):
    return Paragraph(text, styles["H2x"])


def h3(text):
    return Paragraph(text, styles["H3x"])


def cell(text, bold=False, small=False):
    style = "TableCellSmall" if small else ("TableCellBold" if bold else "TableCell")
    return Paragraph(str(text), styles[style])


def head(text):
    return Paragraph(str(text), styles["TableHead"])


def make_table(data, widths, header=True, row_bands=True, small=False, valign="TOP"):
    converted = []
    for ri, row in enumerate(data):
        converted.append([
            head(x) if header and ri == 0 else cell(x, small=small)
            for x in row
        ])
    t = Table(converted, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    cmds = [
        ("VALIGN", (0, 0), (-1, -1), valign),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("GRID", (0, 0), (-1, -1), 0.35, LINE),
    ]
    if header:
        cmds.append(("BACKGROUND", (0, 0), (-1, 0), NAVY))
    if row_bands:
        start = 1 if header else 0
        for r in range(start, len(converted)):
            if (r - start) % 2 == 0:
                cmds.append(("BACKGROUND", (0, r), (-1, r), LIGHT))
    t.setStyle(TableStyle(cmds))
    return t


def callout(title, body, color=TEAL, bg=TEAL_LIGHT):
    inner = [[p(title, "CalloutTitle")], [p(body, "CalloutBody")]]
    t = Table(inner, colWidths=[171 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("BOX", (0, 0), (-1, -1), 0.7, color),
        ("LINEBEFORE", (0, 0), (0, -1), 4, color),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return KeepTogether([t])


def metric_cards(items):
    cols = [42 * mm for _ in items]
    cards = []
    for value, label in items:
        c = Table([[p(value, "NumberBig")], [p(label, "NumberLabel")]], colWidths=[42 * mm])
        c.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), WHITE),
            ("BOX", (0, 0), (-1, -1), 0.7, LINE),
            ("TOPPADDING", (0, 0), (-1, 0), 8),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 2),
            ("TOPPADDING", (0, 1), (-1, 1), 2),
            ("BOTTOMPADDING", (0, 1), (-1, 1), 8),
        ]))
        cards.append(c)
    outer = Table([cards], colWidths=cols, hAlign="LEFT")
    outer.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
    ]))
    return outer


class BrandBand(Flowable):
    def __init__(self, height=16 * mm):
        Flowable.__init__(self)
        self.height = height
        self.width = 171 * mm

    def draw(self):
        c = self.canv
        c.saveState()
        c.setFillColor(NAVY)
        c.roundRect(0, 0, self.width, self.height, 4, fill=1, stroke=0)
        c.setFillColor(ORANGE)
        c.roundRect(0, 0, 4 * mm, self.height, 4, fill=1, stroke=0)
        c.setFillColor(WHITE)
        c.setFont("Helvetica-Bold", 10)
        c.drawString(12 * mm, self.height / 2 - 3, "PH")
        c.setFont("Helvetica-Bold", 8)
        c.drawString(29 * mm, self.height / 2 - 2, "PRESUPUESTO HENRRICSON")
        c.setFont("Helvetica", 7)
        c.setFillColor(HexColor("#DCE8EF"))
        c.drawRightString(self.width - 8 * mm, self.height / 2 - 2, "Expediente tecnico funcional y conceptual")
        c.restoreState()


class TechnicalDocTemplate(BaseDocTemplate):
    def __init__(self, filename, **kwargs):
        BaseDocTemplate.__init__(self, filename, pagesize=A4, **kwargs)
        # Horizontal frame bounds follow the configured margins, so a custom
        # leftMargin/rightMargin passed to the constructor actually takes effect
        # (previously these were hardcoded and silently ignored custom margins).
        frame_x = self.leftMargin
        frame_width = self.pagesize[0] - self.leftMargin - self.rightMargin
        # Vertical bounds stay fixed rather than derived from topMargin/bottomMargin:
        # they are sized to fit between the custom navy header band and footer band
        # painted in draw_page(), plus a safety buffer. If the header/footer bands
        # change size, update frame_y/frame_height together with draw_page().
        frame_y = 17 * mm
        frame_height = 260 * mm
        frame = Frame(frame_x, frame_y, frame_width, frame_height, id="normal", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        # Draw the identity band at the end of the page so a split table or
        # continuation flowable can never paint over the header.
        self.addPageTemplates([PageTemplate(id="main", frames=frame, onPageEnd=draw_page)])


def draw_page(c, doc):
    c.saveState()
    if doc.page != 1:
        c.setFillColor(NAVY)
        c.rect(0, A4[1] - 13 * mm, A4[0], 13 * mm, fill=1, stroke=0)
        c.setFillColor(WHITE)
        c.setFont("Helvetica-Bold", 7.2)
        c.drawString(20 * mm, A4[1] - 8.4 * mm, "PRESUPUESTO HENRRICSON")
        c.setFont("Helvetica", 7)
        c.drawRightString(A4[0] - 20 * mm, A4[1] - 8.4 * mm, "EXPEDIENTE TECNICO")
    # Reserve a clean footer band so long tables or split paragraphs cannot
    # cover the page identity information.
    c.setFillColor(WHITE)
    c.rect(0, 0, A4[0], 15 * mm, fill=1, stroke=0)
    c.setStrokeColor(LINE)
    c.setLineWidth(0.5)
    c.line(20 * mm, 13 * mm, A4[0] - 20 * mm, 13 * mm)
    c.setFillColor(MUTED)
    c.setFont("Helvetica", 7)
    c.drawString(20 * mm, 8 * mm, "Version 1.0 | 22 de julio de 2026 | Documento base para analisis y desarrollo")
    c.drawRightString(A4[0] - 20 * mm, 8 * mm, f"Pagina {doc.page}")
    c.restoreState()


def cover(story):
    # Full-page cover assembled as a table so it remains robust in ReportLab.
    logo = Table([[p("PH", "CoverBrand")]], colWidths=[37 * mm], rowHeights=[28 * mm])
    logo.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), ORANGE),
        ("BOX", (0, 0), (-1, -1), 0, ORANGE),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
    ]))
    cover_body = [
        logo,
        Spacer(1, 18 * mm),
        p("PRESUPUESTO HENRRICSON", "CoverTitle"),
        p("Expediente tecnico funcional y conceptual", "CoverSub"),
        Spacer(1, 5 * mm),
        p("Aplicacion para gestionar recursos, precios, actividades, analisis de precios unitarios y presupuestos de subestaciones y lineas electricas de alta, media y baja tension", "CoverSub"),
        Spacer(1, 22 * mm),
        p("Subestaciones | Lineas AT/MT/BT | Construccion | Ampliacion | Reparacion | Mantenimiento | Pruebas", "CoverMeta"),
        Spacer(1, 10 * mm),
        p("Version 1.0", "CoverMeta"),
        p("22 de julio de 2026", "CoverMeta"),
        p("Documento de definicion del producto", "CoverMeta"),
    ]
    cover_table = Table([[cover_body]], colWidths=[171 * mm], rowHeights=[241 * mm])
    cover_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("LEFTPADDING", (0, 0), (-1, -1), 21 * mm),
        ("RIGHTPADDING", (0, 0), (-1, -1), 21 * mm),
        ("TOPPADDING", (0, 0), (-1, -1), 12 * mm),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 12 * mm),
    ]))
    story.append(cover_table)
    story.append(PageBreak())


def add_section(story, number, title):
    story.append(h1(f"{number}. {title}"))
    story.append(HRFlowable(width="100%", thickness=1.2, color=ORANGE, spaceBefore=0, spaceAfter=9))


def add_bullets(story, items):
    for item in items:
        story.append(bullet(item))


def build_story():
    story = []
    cover(story)

    story.append(BrandBand())
    story.append(Spacer(1, 7 * mm))
    story.append(p("EXPEDIENTE TECNICO", "DocTitle"))
    story.append(p("Presupuesto Henrricson - aplicativo especializado para presupuestos y APUs de subestaciones electricas", "DocSub"))
    story.append(metric_cards([
        ("01", "Producto"),
        ("05", "Catalogos base"),
        ("07", "Procesos clave"),
        ("33", "Secciones"),
    ]))
    story.append(Spacer(1, 7 * mm))
    story.append(callout(
        "Proposito del documento",
        "Definir de manera completa y comprensible el alcance, funcionamiento, reglas, modulos, datos, flujos y criterios de aceptacion de Presupuesto Henrricson. Este expediente sirve como base para planificar, validar y posteriormente desarrollar la aplicacion.",
        color=ORANGE, bg=HexColor("#FFF1E9")
    ))
    story.append(Spacer(1, 6 * mm))
    story.append(h2("Control del documento"))
    story.append(make_table([
        ["Campo", "Definicion"],
        ["Nombre del producto", "Presupuesto Henrricson"],
        ["Tipo de documento", "Expediente tecnico funcional y conceptual"],
        ["Version", "1.0 - Documento inicial de definicion"],
        ["Fecha", "22 de julio de 2026"],
        ["Alcance geografico de referencia", "Colombia, sujeto a validacion normativa y comercial"],
        ["Sector", "Construccion, ampliacion, reparacion y mantenimiento de subestaciones y lineas electricas de alta, media y baja tension"],
        ["Estado", "Base para investigacion, validacion con usuarios y posterior desarrollo"],
    ], [53 * mm, 118 * mm]))
    story.append(Spacer(1, 5 * mm))
    story.append(callout(
        "Nota de alcance",
        "La aplicacion administra costos, recursos, actividades, APUs y presupuestos. No sustituye el diseno electrico, la aprobacion tecnica, la supervision profesional ni la evaluacion de conformidad exigida por la normativa aplicable.",
        color=RED, bg=HexColor("#FDECEC")
    ))

    story.append(PageBreak())

    add_section(story, "1", "Resumen ejecutivo")
    story.append(p("Presupuesto Henrricson sera una aplicacion especializada para elaborar presupuestos rapidos y detallados de proyectos relacionados con subestaciones y lineas electricas de alta, media y baja tension. Su valor principal sera centralizar los materiales, la mano de obra, los equipos, el transporte y las actividades con APU, evitando registros duplicados y permitiendo actualizar precios de manera controlada."))
    story.append(p("El sistema debe permitir que un recurso se registre una sola vez, que sea reutilizado por varias actividades y que conserve su historial de precios. Las actividades/APUs deberan enlazarse con los catalogos maestros, de modo que el presupuesto sea trazable: cada valor debe poder explicar que recurso lo origina, en que cantidad, con que precio y en que fecha."))
    story.append(p("El aplicativo debe manejar dos velocidades de trabajo: un modo preliminar para obtener una estimacion en pocos minutos, y un modo detallado para preparar una oferta formal, revisar supuestos, validar precios y generar informes."))
    story.append(h2("Propuesta de valor"))
    add_bullets(story, [
        "Reducir el tiempo entre la solicitud del cliente y el primer presupuesto.",
        "Evitar la duplicacion de materiales, equipos, mano de obra, transporte y actividades.",
        "Actualizar precios sin alterar historicamente los presupuestos ya aprobados.",
        "Reutilizar APUs y paquetes de trabajo especializados en subestaciones.",
        "Mostrar el origen de cada costo y las condiciones bajo las cuales fue calculado.",
        "Convertir presupuestos preliminares en presupuestos detallados sin rehacer el trabajo.",
    ])

    add_section(story, "2", "Identificacion del problema")
    story.append(p("En proyectos de subestaciones, la preparacion del presupuesto suele depender de archivos dispersos, hojas de calculo, cotizaciones, experiencia individual y actividades que se vuelven a escribir cada vez. Esta forma de trabajo puede generar repeticion de materiales, precios vencidos, unidades inconsistentes, perdida de historial y dificultad para reutilizar APUs."))
    story.append(h2("Problemas que debe resolver la aplicacion"))
    story.append(make_table([
        ["Problema", "Consecuencia", "Respuesta de Presupuesto Henrricson"],
        ["Materiales repetidos", "Catalogo desordenado y precios inconsistentes", "Codigo unico, validacion de duplicados y registro central"],
        ["Precios en varios archivos", "Presupuestos con valores diferentes para el mismo recurso", "Catalogo de precios con historial, fecha, region y fuente"],
        ["APUs reconstruidos desde cero", "Tiempo perdido y errores de transcripcion", "Biblioteca reutilizable de APUs y paquetes de trabajo"],
        ["Presupuestos antiguos modificados", "Se pierde la trazabilidad de la oferta original", "Congelamiento de precios y versionamiento"],
        ["Cotizaciones sin estructura", "Dificultad para comparar proveedores", "Registro de ofertas, proveedores y disponibilidad"],
        ["Informacion preliminar incompleta", "El presupuesto no puede iniciarse a tiempo", "Modo preliminar con supuestos y datos pendientes"],
    ], [43 * mm, 55 * mm, 73 * mm], small=True))

    add_section(story, "3", "Objetivos del producto")
    story.append(h2("Objetivo general"))
    story.append(p("Diseñar y desarrollar una aplicacion especializada que permita administrar recursos unicos, precios, actividades, APUs y presupuestos de subestaciones y lineas electricas de alta, media y baja tension de manera rapida, trazable, reutilizable y facil de actualizar."))
    story.append(h2("Objetivos especificos"))
    add_bullets(story, [
        "Crear catalogos maestros independientes para Materiales, Mano de obra, Equipos y Transporte.",
        "Garantizar que cada recurso tenga un registro unico y controlado.",
        "Permitir el registro, consulta, actualizacion e inactivacion de recursos.",
        "Relacionar las Actividades/APUs con los cuatro catalogos maestros.",
        "Permitir crear nuevos APUs, versionarlos, aprobarlos y reutilizarlos.",
        "Actualizar precios manualmente, por carga masiva y a partir de cotizaciones.",
        "Conservar el historial de precios y de cambios.",
        "Generar presupuestos preliminares y detallados.",
        "Mostrar disponibilidad, proveedor, fecha y fuente del precio.",
        "Generar informes profesionales y exportables.",
    ])

    add_section(story, "4", "Alcance del producto")
    story.append(h2("Incluido en el alcance"))
    add_bullets(story, [
        "Proyectos de subestaciones nuevas.",
        "Ampliaciones y modernizaciones.",
        "Reparaciones y cambios de equipos.",
        "Mantenimiento preventivo y correctivo.",
        "Montaje electromecanico.",
        "Obras civiles asociadas.",
        "Pruebas, puesta en servicio y energizacion como actividades presupuestables.",
        "Construccion, ampliacion, mantenimiento y reparacion de lineas electricas de alta, media y baja tension.",
        "Actividades de postes, estructuras, cimentaciones, conductores, retenidas, puesta a tierra, cruces y pruebas de lineas.",
        "Catalogos unicos y reutilizables.",
        "Presupuestos por capitulos, actividades y APUs.",
        "Precios por proveedor, region y fecha.",
    ])
    story.append(h2("Fuera del alcance inicial"))
    add_bullets(story, [
        "Diseno automatico de la subestacion.",
        "Calculo de cortocircuito, coordinacion de protecciones o mallas de puesta a tierra.",
        "Operacion de equipos energizados.",
        "Aprobacion normativa automatica.",
        "Facturacion electronica y contabilidad completa.",
        "Control avanzado de inventario en bodega.",
        "Integracion automatica con todos los proveedores del mercado.",
    ])
    story.append(callout(
        "Regla de alcance",
        "La aplicacion puede registrar especificaciones tecnicas y listas de verificacion, pero las decisiones de diseno, seguridad y conformidad deben ser revisadas por profesionales competentes.",
        color=GOLD, bg=HexColor("#FFF8E7")
    ))

    add_section(story, "5", "Usuarios y perfiles")
    story.append(make_table([
        ["Perfil", "Responsabilidades", "Permisos principales"],
        ["Administrador", "Configura catalogos, usuarios, permisos y parametros", "Acceso total y auditoria"],
        ["Presupuestador", "Crea proyectos, selecciona APUs, actualiza cantidades y genera ofertas", "Crear y editar presupuestos"],
        ["Especialista tecnico", "Revisa actividades, rendimientos, equipos y pruebas", "Crear y revisar APUs"],
        ["Compras / costos", "Registra cotizaciones, proveedores y precios", "Gestionar precios y fuentes"],
        ["Aprobador", "Valida APUs y presupuestos antes de su uso formal", "Aprobar, devolver o bloquear"],
        ["Consulta", "Visualiza informacion sin modificarla", "Solo lectura"],
    ], [36 * mm, 73 * mm, 62 * mm]))
    story.append(p("Los permisos deben aplicarse tanto al modulo como a la accion: consultar, crear, editar, inactivar, importar, aprobar, exportar y eliminar. La eliminacion definitiva debe estar restringida y, en la mayoria de los casos, sustituirse por inactivacion."))

    add_section(story, "6", "Conceptos fundamentales")
    story.append(make_table([
        ["Concepto", "Definicion para la aplicacion"],
        ["Recurso", "Elemento que participa en una actividad: material, persona o cuadrilla, equipo o transporte."],
        ["Material", "Bien fisico consumible o instalado, con unidad, especificacion y precio."],
        ["Mano de obra", "Cargo, persona, cuadrilla o servicio de personal con costo y rendimiento."],
        ["Equipo", "Maquinaria, herramienta, instrumento o equipo especializado usado en la ejecucion."],
        ["Transporte", "Servicio de movilizacion de materiales, equipos, personal o residuos."],
        ["Actividad", "Trabajo presupuestable con unidad, descripcion, cantidad y precio unitario."],
        ["APU", "Descomposicion de una actividad en recursos, cantidades, rendimientos y costos."],
        ["Precio vigente", "Ultimo precio aprobado para un recurso en una region y fecha determinadas."],
        ["Presupuesto congelado", "Copia historica de cantidades y precios usados en una oferta aprobada."],
    ], [38 * mm, 133 * mm], small=True))

    add_section(story, "7", "Arquitectura funcional de la solucion")
    story.append(p("La solucion se organiza en catalogos maestros, una biblioteca de actividades/APUs y un modulo de presupuestos. Los catalogos son la fuente unica de recursos; las actividades los enlazan; los presupuestos utilizan actividades versionadas."))
    story.append(Spacer(1, 3 * mm))
    story.append(make_table([
        ["Capa", "Modulos", "Resultado"],
        ["Catalogos maestros", "Materiales, Mano de obra, Equipos, Transporte, Proveedores", "Recursos unicos y actualizables"],
        ["Biblioteca tecnica", "Actividades/APUs de subestaciones y lineas AT/MT/BT, plantillas y paquetes", "Trabajos reutilizables y calculados"],
        ["Presupuestacion", "Proyectos, capitulos, cantidades, costos indirectos y versiones", "Presupuesto preliminar o detallado"],
        ["Control", "Usuarios, permisos, aprobaciones, auditoria e historial", "Trazabilidad y seguridad"],
        ["Salida", "Informes, exportaciones y comparativos", "Documento para cliente, compras o revision"],
    ], [37 * mm, 67 * mm, 67 * mm]))
    story.append(Spacer(1, 4 * mm))
    story.append(callout(
        "Regla estructural principal",
        "Materiales, Mano de obra, Equipos y Transporte se crean una sola vez en sus catalogos. Las Actividades/APUs los seleccionan y enlazan; nunca se deben volver a escribir como texto libre dentro de cada actividad.",
        color=ORANGE, bg=HexColor("#FFF1E9")
    ))

    add_section(story, "8", "Catalogo de Materiales - CRUD y reglas")
    story.append(p("El catalogo de Materiales administra todos los bienes que se compran, consumen, instalan o dejan incorporados en la obra. Debe cubrir materiales de obra civil, electricidad, control, proteccion, comunicaciones, seguridad y consumibles."))
    story.append(h2("Campos obligatorios"))
    story.append(make_table([
        ["Campo", "Descripcion", "Regla"],
        ["Codigo unico", "Identificador interno del material", "No puede repetirse ni cambiarse sin trazabilidad"],
        ["Nombre estandarizado", "Nombre corto para busqueda", "Obligatorio; no usar solo abreviaturas"],
        ["Categoria", "Ej. cableado, herrajes, concreto, proteccion", "Debe existir en un catalogo de categorias"],
        ["Unidad", "m, kg, und, m2, m3, juego, lote, etc.", "Debe elegirse de una lista controlada"],
        ["Especificacion tecnica", "Calibre, tension, material, norma, capacidad, etc.", "Obligatoria cuando diferencia el producto"],
        ["Marca / referencia", "Fabricante y modelo, si aplica", "Permite distinguir equivalentes y no equivalentes"],
        ["Estado", "Activo, inactivo o descontinuado", "No borrar si tiene historial"],
    ], [35 * mm, 68 * mm, 68 * mm], small=True))
    story.append(h2("Regla para evitar duplicados"))
    story.append(p("Antes de guardar, el sistema debe comparar codigo, nombre, categoria, unidad, especificacion, marca y referencia. Si encuentra coincidencias o similitudes, debe advertir al usuario y permitir revisar el registro existente."))
    story.append(h2("Funciones del CRUD de Materiales"))
    add_bullets(story, [
        "Crear un material nuevo con validacion de campos obligatorios.",
        "Consultar por codigo, nombre, categoria, marca, referencia, proveedor o region.",
        "Actualizar descripcion, especificacion, proveedores y estado.",
        "Registrar precios y cotizaciones sin perder el historial.",
        "Inactivar materiales descontinuados.",
        "Ver en que APUs y presupuestos se utiliza el material.",
        "Exportar el catalogo y cargar actualizaciones masivas.",
    ])

    add_section(story, "9", "Catalogo de Mano de obra - CRUD y reglas")
    story.append(p("El catalogo de Mano de obra permite registrar cargos individuales, cuadrillas o servicios especializados que participan en la actividad. Debe separar el costo base de las cargas, prestaciones o factores que correspondan a la metodologia utilizada."))
    story.append(make_table([
        ["Campo", "Descripcion"],
        ["Codigo unico", "Identificador del cargo o cuadrilla"],
        ["Nombre", "Ej. ingeniero electricista, tecnico de pruebas, cuadrilla de montaje"],
        ["Tipo", "Persona, cargo, cuadrilla o servicio"],
        ["Unidad", "hora, jornal, dia, mes, servicio o unidad definida"],
        ["Costo base", "Valor base antes de factores adicionales"],
        ["Factores", "Prestaciones, cargas, viaticos u otros parametros aplicables"],
        ["Rendimiento", "Cantidad de trabajo ejecutable por unidad de tiempo"],
        ["Especialidad", "Civil, montaje, protecciones, pruebas, control, etc."],
        ["Estado", "Activo, inactivo o reemplazado"],
    ], [36 * mm, 135 * mm], small=True))
    story.append(p("El sistema debe impedir crear un segundo registro para la misma combinacion de cargo, unidad, region y periodo, salvo que el usuario justifique una nueva version o una especificacion diferente."))

    add_section(story, "10", "Catalogo de Equipos - CRUD y reglas")
    story.append(p("El catalogo de Equipos administra maquinaria, herramientas, instrumentos de prueba y equipos especializados. Debe diferenciar un equipo que se compra de un equipo que se alquila o se usa como recurso propio."))
    story.append(make_table([
        ["Campo", "Descripcion"],
        ["Codigo unico", "Identificador del equipo"],
        ["Nombre", "Nombre estandarizado"],
        ["Tipo", "Grúa, equipo de pruebas, herramienta, vehiculo, maquinaria, etc."],
        ["Marca / modelo", "Identificacion del fabricante cuando aplica"],
        ["Capacidad", "Ej. toneladas, kV, amperios, alcance o potencia"],
        ["Unidad de uso", "hora, dia, jornada, servicio o unidad"],
        ["Modalidad", "Propio, alquilado, subcontratado o incluido"],
        ["Costo", "Costo de uso, alquiler, operacion o servicio"],
        ["Disponibilidad", "Disponible, reservado, por cotizar o no disponible"],
        ["Estado", "Activo, inactivo o fuera de servicio"],
    ], [36 * mm, 135 * mm], small=True))
    story.append(p("Para equipos de alto valor, el sistema debe permitir adjuntar ficha tecnica, certificado, seguro, calibracion o documento de alquiler."))

    add_section(story, "11", "Catalogo de Transporte - CRUD y reglas")
    story.append(p("El transporte debe manejarse como catalogo propio porque puede afectar de forma importante el costo de una subestacion, especialmente cuando hay equipos pesados, cargas sobredimensionadas, largas distancias o ubicaciones de dificil acceso."))
    story.append(make_table([
        ["Campo", "Descripcion"],
        ["Codigo unico", "Identificador del servicio de transporte"],
        ["Tipo", "Camion, cama baja, grua movil, transporte de personal, etc."],
        ["Capacidad", "Peso, volumen o dimensiones maximas"],
        ["Unidad de cobro", "viaje, km, hora, dia, tonelada, servicio o lote"],
        ["Origen y destino", "Ubicacion o zona de referencia"],
        ["Distancia", "Kilometros o tramo estimado"],
        ["Costo base", "Tarifa inicial del servicio"],
        ["Recargos", "Peajes, espera, permisos, escolta o acceso especial"],
        ["Disponibilidad", "Disponible, por confirmar o no disponible"],
    ], [36 * mm, 135 * mm], small=True))

    add_section(story, "12", "Modulo de Actividades y APUs")
    story.append(p("El modulo de Actividades es el centro tecnico del sistema. Una actividad representa un trabajo que puede medirse y presupuestarse. Su APU descompone el trabajo en recursos seleccionados de los catalogos maestros."))
    story.append(h2("Campos de una actividad"))
    story.append(make_table([
        ["Campo", "Descripcion"],
        ["Codigo unico", "Identificador de la actividad"],
        ["Descripcion", "Trabajo que se ejecutara"],
        ["Capitulo", "Obra civil, equipos, montaje, pruebas, etc."],
        ["Unidad", "und, m, m2, m3, kg, hora, dia, juego, lote, etc."],
        ["Nivel de tension", "Alta, media, baja, control o no aplica"],
        ["Tipo de intervencion", "Nueva, ampliacion, reparacion, mantenimiento o prueba"],
        ["Especificacion", "Condiciones tecnicas, alcance y exclusiones"],
        ["Estado", "Borrador, en revision, aprobado, obsoleto o bloqueado"],
        ["Version", "Numero y fecha de la version del APU"],
    ], [42 * mm, 129 * mm], small=True))
    story.append(h2("Componentes del APU"))
    story.append(make_table([
        ["Componente", "Origen", "Datos dentro del APU"],
        ["Materiales", "Catalogo de Materiales", "Recurso, cantidad, desperdicio, precio y subtotal"],
        ["Mano de obra", "Catalogo de Mano de obra", "Cargo/cuadrilla, rendimiento, cantidad y subtotal"],
        ["Equipos", "Catalogo de Equipos", "Equipo, uso, tarifa, cantidad y subtotal"],
        ["Transporte", "Catalogo de Transporte", "Servicio, distancia, viajes, recargos y subtotal"],
    ], [36 * mm, 55 * mm, 80 * mm]))
    story.append(h2("Formula conceptual"))
    story.append(callout(
        "Costo directo de la actividad",
        "Materiales + Mano de obra + Equipos + Transporte = Costo directo unitario. Costo directo unitario x cantidad de obra = valor directo de la actividad. Sobre el total se aplican, cuando corresponda, costos indirectos, utilidad e impuestos.",
        color=TEAL, bg=TEAL_LIGHT
    ))
    story.append(h2("Reglas del CRUD de Actividades"))
    add_bullets(story, [
        "Una actividad debe seleccionar recursos existentes; no debe permitir escribir recursos sin catalogo.",
        "Un APU puede tener muchos materiales, cargos, equipos y transportes.",
        "Un mismo recurso puede utilizarse en muchas actividades.",
        "La actividad debe permitir duplicar su estructura como borrador de una nueva actividad, sin duplicar los recursos maestros.",
        "Los APUs aprobados no se editan directamente; se crea una nueva version.",
        "Los APUs obsoletos permanecen disponibles para consulta historica, pero no para nuevos presupuestos.",
    ])

    add_section(story, "13", "Pestana de Actividades de Lineas Electricas AT, MT y BT")
    story.append(p("Presupuesto Henrricson debe incluir una pestana independiente para almacenar y administrar actividades de construccion, ampliacion, mantenimiento y reparacion de lineas electricas de alta, media y baja tension. Esta pestana no debe crear catalogos separados de materiales, mano de obra, equipos o transporte: debe utilizar los mismos catalogos maestros unicos del sistema."))
    story.append(h2("Objetivo de la pestana"))
    story.append(p("Permitir que el usuario seleccione una familia de linea, encuentre actividades previamente aprobadas, ingrese cantidades de postes, estructuras, vanos, conductores, kilometros, apoyos o equipos, y genere un presupuesto preliminar o detallado sin reconstruir cada APU desde cero."))
    story.append(PageBreak())
    story.append(h2("Clasificacion de las actividades"))
    story.append(make_table([
        ["Familia", "Alcance de actividades"],
        ["Alta tension (AT)", "Estructuras, torres o postes, fundaciones, conductores, cables de guarda, herrajes, aisladores, puesta a tierra, cruces, servidumbres, pruebas y energizacion."],
        ["Media tension (MT)", "Postes, apoyos, crucetas, aisladores, conductores, retenidas, transformadores de distribucion, protecciones, puesta a tierra, acometidas y pruebas."],
        ["Baja tension (BT)", "Posteria, tendido de redes, acometidas, cajas, conductores, protecciones, tableros, alumbrado, puesta a tierra, medicion y pruebas."],
        ["Intervencion", "Construccion nueva, reposicion, ampliacion, cambio de conductor, mantenimiento preventivo, mantenimiento correctivo, emergencia o desmontaje."],
    ], [39 * mm, 132 * mm], small=True))
    story.append(h2("Categorias de actividades para lineas"))
    story.append(make_table([
        ["Categoria", "Ejemplos de actividades almacenables"],
        ["Estudios y permisos", "Levantamiento, replanteo, topografia, servidumbres, permisos y gestion de cruces."],
        ["Despeje y preparacion", "Limpieza de faja, descapote, accesos, señalizacion y manejo de residuos."],
        ["Postes y estructuras", "Excavacion, cimentacion, izaje, montaje de poste, torre, cruceta, retenida o estructura especial."],
        ["Conductores y cables", "Tendido, regulacion, tensionado, flechado, empalmes, guardas y montaje de accesorios."],
        ["Aislamiento y herrajes", "Montaje de aisladores, grapas, conectores, herrajes, cadenas y elementos de sujecion."],
        ["Puesta a tierra", "Instalacion de electrodos, conductor, bajantes, conexiones y mediciones."],
        ["Equipos de red", "Transformador, reconectador, seccionador, pararrayos, cortacircuitos, tableros y medicion."],
        ["Cruces y condiciones especiales", "Carreteras, rios, ferrocarriles, redes existentes, zonas urbanas o trabajos con acceso restringido."],
        ["Pruebas y cierre", "Pruebas de continuidad, aislamiento, puesta a tierra, protecciones, inspeccion, energizacion y planos finales."],
        ["Mantenimiento y reparacion", "Cambio de poste, cambio de conductor, reparacion de herraje, retiro de elementos, poda tecnica y correcciones."],
    ], [46 * mm, 125 * mm], small=True))
    story.append(h2("Campos propios de una actividad de linea"))
    story.append(make_table([
        ["Campo", "Descripcion"],
        ["Tipo de linea", "AT, MT o BT"],
        ["Tipo de red", "Aerea, subterranea o mixta"],
        ["Nivel de tension", "Valor y unidad definidos por el proyecto"],
        ["Circuito", "Numero de circuitos, fases o configuracion"],
        ["Tipo de apoyo", "Poste, torre, estructura, retencion, terminal u otro"],
        ["Conductor", "Material, calibre, numero de conductores y configuracion"],
        ["Unidad de medicion", "km, m, apoyo, poste, estructura, circuito, und, lote o servicio"],
        ["Condicion del terreno", "Plano, montañoso, urbano, rural, rocoso, humedo o especial"],
        ["Cruces y restricciones", "Carretera, rio, ferrocarril, otra red, servidumbre o acceso especial"],
        ["Estado", "Borrador, en revision, aprobado, obsoleto o bloqueado"],
    ], [48 * mm, 123 * mm], small=True))
    story.append(h2("Relacion con los catalogos maestros"))
    story.append(p("Cada actividad de linea debe seleccionar sus recursos desde los mismos catalogos de Materiales, Mano de obra, Equipos y Transporte. Por ejemplo, una actividad de izaje de poste puede utilizar un poste del catalogo de Materiales, una cuadrilla del catalogo de Mano de obra, una grua del catalogo de Equipos y un servicio de transporte del catalogo de Transporte."))
    story.append(callout(
        "Regla de no duplicacion para lineas",
        "La nueva pestana agrega actividades de lineas, no nuevos registros duplicados de recursos. Si un cable, poste, grua o cuadrilla ya existe en los catalogos, debe seleccionarse el registro existente. Solo se crea un nuevo recurso cuando la especificacion tecnica sea realmente diferente.",
        color=ORANGE, bg=HexColor("#FFF1E9")
    ))
    story.append(h2("Plantillas rapidas para lineas"))
    story.append(make_table([
        ["Plantilla", "Carga inicial sugerida"],
        ["Linea AT nueva", "Replanteo, faja, fundaciones, estructuras, conductores, guardas, puesta a tierra, cruces, pruebas y energizacion."],
        ["Linea MT nueva", "Posteria, crucetas, aisladores, conductor, retenidas, transformadores, protecciones, tierras y pruebas."],
        ["Red BT nueva", "Posteria, conductor, acometidas, cajas, protecciones, tableros, medicion, alumbrado y puesta a tierra."],
        ["Reposicion de linea", "Desmontaje, retiro, transporte, suministro, montaje, empalmes, pruebas y cierre."],
        ["Mantenimiento de linea", "Inspeccion, poda tecnica, cambio de componentes, correcciones, mediciones y reporte."],
    ], [46 * mm, 125 * mm], small=True))
    story.append(h2("Criterios para el presupuesto de lineas"))
    add_bullets(story, [
        "Permitir cantidades por kilometro, tramo, apoyo, poste, estructura, circuito o unidad.",
        "Permitir dividir la linea por tramos, zonas, frentes o tipos de terreno.",
        "Permitir costos especiales por acceso, transporte, izaje, cruces y permisos.",
        "Mostrar actividades de suministro, montaje, desmontaje, pruebas y puesta en servicio por separado.",
        "Registrar supuestos sobre vanos, apoyos, conductor, terreno y distancias cuando la informacion sea preliminar.",
        "Reutilizar el mismo APU en diferentes proyectos sin duplicar el recurso maestro.",
    ])

    add_section(story, "14", "Actualizacion de precios")
    story.append(p("La actualizacion de precios es una funcion critica. El sistema debe hacerla simple para el usuario, pero rigurosa para conservar la trazabilidad."))
    story.append(h2("Metodos de actualizacion"))
    story.append(make_table([
        ["Metodo", "Uso", "Control requerido"],
        ["Edicion individual", "Actualizar un recurso desde su ficha", "Fecha, fuente y usuario"],
        ["Carga masiva", "Actualizar muchos registros desde Excel o archivo estructurado", "Validacion de codigos, unidades y errores"],
        ["Cotizacion", "Registrar oferta de proveedor", "Documento, vigencia y condiciones"],
        ["Comparativo", "Elegir entre varios proveedores", "Proveedor seleccionado y motivo"],
        ["Ajuste porcentual", "Actualizar una familia de recursos", "Porcentaje, fecha y autorizacion"],
    ], [38 * mm, 64 * mm, 69 * mm], small=True))
    story.append(h2("Datos que debe conservar cada precio"))
    add_bullets(story, [
        "Recurso al que pertenece.",
        "Valor y moneda.",
        "Unidad de compra.",
        "Proveedor.",
        "Ciudad, region u origen.",
        "Fecha de cotizacion y fecha de vigencia.",
        "Costo de transporte y otros recargos.",
        "Impuestos incluidos o excluidos.",
        "Documento de respaldo.",
        "Usuario que registro o aprobo el dato.",
    ])
    story.append(h2("Regla de congelamiento"))
    story.append(p("Cuando un presupuesto se aprueba, el sistema debe guardar una copia de los precios, cantidades y versiones de APU utilizados. Una actualizacion posterior del catalogo no debe cambiar el presupuesto aprobado."))

    add_section(story, "15", "Disponibilidad y obtencion de materiales")
    story.append(p("La aplicacion no puede garantizar por si sola que un material exista en el mercado, pero si puede facilitar su obtencion mediante informacion de proveedores, disponibilidad y tiempos de entrega."))
    story.append(make_table([
        ["Dato", "Proposito"],
        ["Proveedor principal", "Fuente habitual del recurso"],
        ["Proveedores alternativos", "Opciones para comparar o sustituir"],
        ["Ciudad / region", "Identificar el costo logistico"],
        ["Disponibilidad", "Disponible, bajo pedido, por cotizar o descontinuado"],
        ["Tiempo de entrega", "Planificar compras y cronograma"],
        ["Equivalencias", "Registrar productos tecnicamente aceptables"],
        ["Documento", "Cotizacion, ficha tecnica o certificado"],
    ], [48 * mm, 123 * mm]))
    story.append(callout(
        "Criterio tecnico",
        "Las equivalencias de equipos y materiales deben ser aprobadas por el responsable tecnico. La aplicacion puede sugerir alternativas, pero no debe declararlas automaticamente equivalentes desde el punto de vista electrico.",
        color=RED, bg=HexColor("#FDECEC")
    ))

    add_section(story, "16", "Modulo de Presupuestos")
    story.append(p("El presupuesto utiliza actividades y APUs aprobados. Su objetivo es reunir cantidades, aplicar precios congelados, organizar el alcance y producir un resultado entendible para el cliente o para la revision interna."))
    story.append(h2("Datos generales"))
    add_bullets(story, [
        "Codigo y nombre del proyecto.",
        "Cliente y responsable.",
        "Ubicacion y region de precios.",
        "Tipo de proyecto: nueva, ampliacion, reparacion, mantenimiento o pruebas.",
        "Nivel o niveles de tension.",
        "Fecha de elaboracion y vigencia.",
        "Moneda y tratamiento de impuestos.",
        "Estado del presupuesto.",
        "Supuestos, exclusiones y pendientes.",
    ])
    story.append(PageBreak())
    story.append(h2("Estados del presupuesto"))
    story.append(make_table([
        ["Estado", "Significado"],
        ["Borrador", "Se esta construyendo; puede modificarse libremente."],
        ["Preliminar", "Estimacion rapida con supuestos y datos pendientes."],
        ["En revision", "Debe ser revisado por costos, tecnico o direccion."],
        ["Aprobado", "Resultado autorizado y congelado para entrega o uso."],
        ["Enviado", "Fue entregado al cliente o destinatario."],
        ["Cerrado", "Termino su ciclo; solo consulta historica."],
        ["Anulado", "No continua, pero se conserva la trazabilidad."],
    ], [38 * mm, 133 * mm]))

    add_section(story, "17", "Flujo rapido de trabajo")
    story.append(p("El modo rapido debe reducir la digitacion sin reducir la claridad. El usuario debe comenzar por el alcance de la subestacion y no por una lista vacia de materiales."))
    story.append(make_table([
        ["Paso", "Accion del usuario", "Respuesta del sistema"],
        ["1", "Crea el proyecto y selecciona ubicacion", "Carga region, moneda y parametros de precio"],
        ["2", "Selecciona tipo de intervencion", "Sugiere plantilla de capitulos y actividades"],
        ["3", "Selecciona paquetes de trabajo", "Carga APUs aprobados relacionados"],
        ["4", "Ingresa cantidades conocidas", "Calcula valores por actividad"],
        ["5", "Revisa alertas", "Muestra precios vencidos, recursos faltantes y supuestos"],
        ["6", "Confirma parametros", "Aplica AIU, impuestos y utilidad"],
        ["7", "Genera presupuesto rapido", "Muestra total, capitulos y nivel de confianza"],
        ["8", "Completa informacion", "Permite pasar a presupuesto detallado"],
        ["9", "Aprueba", "Congela precios, APUs, cantidades y version"],
    ], [13 * mm, 75 * mm, 87 * mm], small=True))

    add_section(story, "18", "Plantillas y paquetes de trabajo")
    story.append(p("Las plantillas son estructuras de inicio. Los paquetes de trabajo son conjuntos reutilizables de actividades. Ninguno debe crear duplicados en los catalogos; solamente debe referenciar los registros existentes."))
    story.append(make_table([
        ["Plantilla / paquete", "Contenido sugerido"],
        ["Subestacion nueva", "Obras civiles, equipos, montaje, control, protecciones, pruebas y puesta en servicio"],
        ["Ampliacion", "Interconexion, nuevas bahias, ampliacion de barras, control, protecciones y pruebas"],
        ["Cambio de transformador", "Desmontaje, transporte, izaje, montaje, conexiones, pruebas y energizacion"],
        ["Celda de media tension", "Suministro, transporte, montaje, cableado, pruebas y puesta en servicio"],
        ["Puesta a tierra", "Materiales, excavacion, instalacion, medicion y correcciones"],
        ["Pruebas electricas", "Pruebas por tipo de equipo, instrumentos, personal, protocolos y reporte"],
        ["Mantenimiento correctivo", "Diagnostico, repuestos, desmontaje, reparacion, montaje y pruebas"],
    ], [51 * mm, 124 * mm], small=True))

    add_section(story, "19", "Requisitos funcionales")
    fr = [
        ["ID", "Requisito", "Prioridad"],
        ["RF-01", "La aplicacion debe permitir crear, consultar, actualizar e inactivar Materiales.", "Alta"],
        ["RF-02", "La aplicacion debe impedir codigos duplicados en todos los catalogos.", "Alta"],
        ["RF-03", "La aplicacion debe advertir posibles duplicados por nombre y especificacion.", "Alta"],
        ["RF-04", "La aplicacion debe permitir administrar Mano de obra con unidades y rendimientos.", "Alta"],
        ["RF-05", "La aplicacion debe permitir administrar Equipos, tarifas y disponibilidad.", "Alta"],
        ["RF-06", "La aplicacion debe permitir administrar Transporte, distancias y recargos.", "Alta"],
        ["RF-07", "La aplicacion debe permitir crear, consultar, actualizar e inactivar Actividades.", "Alta"],
        ["RF-08", "Cada Actividad debe seleccionar recursos de los catalogos maestros.", "Alta"],
        ["RF-09", "La aplicacion debe calcular el costo directo del APU.", "Alta"],
        ["RF-10", "La aplicacion debe crear versiones de APUs aprobados.", "Alta"],
        ["RF-11", "La aplicacion debe registrar precios con fecha, fuente y proveedor.", "Alta"],
        ["RF-12", "La aplicacion debe conservar el historial de precios.", "Alta"],
        ["RF-13", "La aplicacion debe permitir carga masiva de actualizaciones.", "Alta"],
        ["RF-14", "La aplicacion debe registrar disponibilidad y tiempos de entrega.", "Media"],
        ["RF-15", "La aplicacion debe permitir crear presupuestos por capitulos.", "Alta"],
        ["RF-16", "La aplicacion debe congelar precios al aprobar un presupuesto.", "Alta"],
        ["RF-17", "La aplicacion debe permitir presupuesto preliminar y detallado.", "Alta"],
        ["RF-18", "La aplicacion debe generar informes de presupuesto y APU.", "Alta"],
        ["RF-19", "La aplicacion debe manejar usuarios, roles y permisos.", "Alta"],
        ["RF-20", "La aplicacion debe registrar auditoria de cambios.", "Alta"],
        ["RF-21", "La aplicacion debe incluir una pestana de Actividades de Lineas AT, MT y BT.", "Alta"],
        ["RF-22", "Las actividades de lineas deben usar los mismos catalogos unicos de recursos.", "Alta"],
        ["RF-23", "La pestana de lineas debe clasificar actividades por tension, intervencion y tipo de red.", "Alta"],
        ["RF-24", "La aplicacion debe permitir plantillas rapidas para lineas nuevas, reposicion y mantenimiento.", "Media"],
        ["RF-25", "Las actividades de lineas deben manejar cantidades por tramo, km, apoyo, poste, estructura, circuito o unidad.", "Alta"],
    ]
    story.append(make_table(fr, [19 * mm, 130 * mm, 22 * mm], small=True))

    add_section(story, "20", "Modelo conceptual de informacion")
    story.append(p("El modelo debe tratar los catalogos maestros como entidades independientes. Las tablas de detalle de una actividad deben guardar la referencia al recurso y los datos propios del uso en esa actividad, por ejemplo cantidad o rendimiento."))
    story.append(make_table([
        ["Entidad", "Relacion principal", "Informacion clave"],
        ["Material", "Participa en muchas actividades", "Codigo, especificacion, unidad, estado"],
        ["Mano de obra", "Participa en muchas actividades", "Cargo, unidad, costo y rendimiento"],
        ["Equipo", "Participa en muchas actividades", "Tipo, tarifa, capacidad y modalidad"],
        ["Transporte", "Participa en muchas actividades", "Servicio, distancia, tarifa y recargos"],
        ["Actividad / APU", "Usa muchos recursos", "Codigo, version, unidad, estado y componentes"],
        ["Presupuesto", "Usa muchas actividades", "Proyecto, cantidades, estados y snapshot de costos"],
        ["Precio historico", "Pertenece a un recurso", "Valor, vigencia, region, fuente y usuario"],
        ["Proveedor", "Ofrece muchos recursos", "Datos comerciales y condiciones"],
    ], [39 * mm, 67 * mm, 65 * mm], small=True))
    story.append(Spacer(1, 4 * mm))
    story.append(callout(
        "Regla de relacion",
        "Una actividad no copia ni crea un material nuevo. La actividad selecciona el Material existente y registra solo la cantidad, rendimiento o condicion de uso. Esto permite actualizar el catalogo sin perder el historial del presupuesto aprobado.",
        color=TEAL, bg=TEAL_LIGHT
    ))

    add_section(story, "21", "Reglas de negocio obligatorias")
    rules = [
        ["RB-01", "Todo recurso debe tener codigo unico dentro de su catalogo."],
        ["RB-02", "Un recurso usado en un APU o presupuesto no se elimina fisicamente; se inactiva."],
        ["RB-03", "El nombre no es suficiente para definir identidad; se consideran especificacion, unidad, marca y referencia."],
        ["RB-04", "Una actividad solo puede usar recursos activos o historicos expresamente autorizados."],
        ["RB-05", "Un APU aprobado se modifica creando una nueva version."],
        ["RB-06", "Cada precio debe tener fecha y fuente."],
        ["RB-07", "Un precio nuevo no modifica un presupuesto aprobado."],
        ["RB-08", "El presupuesto debe identificar precios vencidos o pendientes de cotizar."],
        ["RB-09", "Las unidades deben seleccionarse desde un catalogo controlado."],
        ["RB-10", "Las equivalencias de materiales o equipos requieren aprobacion tecnica."],
        ["RB-11", "Los costos directos, indirectos, impuestos y utilidad deben mostrarse por separado."],
        ["RB-12", "Cada aprobacion debe registrar usuario, fecha y version."],
    ]
    story.append(make_table([["ID", "Regla"]] + rules, [22 * mm, 149 * mm], small=True))

    add_section(story, "22", "Pantallas y experiencia de usuario")
    story.append(p("La interfaz debe ser limpia y visual. La identidad de Presupuesto Henrricson puede usar azul naval como base de confianza, verde azulado para estados correctos, naranja para acciones y dorado para advertencias."))
    story.append(make_table([
        ["Pantalla", "Elementos principales"],
        ["Inicio", "Proyectos recientes, alertas de precios, APUs pendientes y accesos rapidos"],
        ["Materiales", "Buscador, filtros, estado, precio vigente, ultima actualizacion y proveedor"],
        ["Mano de obra", "Cargos, cuadrillas, costos, factores y rendimientos"],
        ["Equipos", "Tipo, modalidad, tarifa, capacidad, disponibilidad y documentos"],
        ["Transporte", "Tipo, capacidad, origen, destino, distancia y costos"],
        ["Actividad / APU", "Datos generales, recursos por categoria, subtotales y version"],
        ["Lineas AT/MT/BT", "Pestana para actividades, plantillas, tramos, apoyos, conductores, cruces y pruebas"],
        ["Actualizar precios", "Edicion individual, carga masiva, cotizaciones y comparativos"],
        ["Presupuesto", "Capitulos, actividades, cantidades, alertas, totales y estados"],
        ["Aprobaciones", "Pendientes, comentarios, cambios y decisiones"],
        ["Reportes", "APU, presupuesto, insumos, precios, comparativos y auditoria"],
    ], [42 * mm, 129 * mm]))
    story.append(h2("Principios de usabilidad"))
    add_bullets(story, [
        "Buscar antes de crear un registro.",
        "Mostrar sugerencias de coincidencias antes de guardar.",
        "Reducir la digitacion con plantillas y paquetes.",
        "Mostrar siempre unidad, precio, fecha y fuente.",
        "Usar colores para estados, no para ocultar informacion.",
        "Permitir revisar el APU antes de incorporarlo al presupuesto.",
        "Mostrar mensajes claros cuando falten datos.",
    ])

    add_section(story, "23", "Importacion y exportacion")
    story.append(h2("Importacion"))
    add_bullets(story, [
        "Materiales desde Excel.",
        "Precios desde plantillas de proveedores.",
        "Listas de mano de obra.",
        "Tarifas de equipos y transporte.",
        "Actividades y APUs existentes, previa homologacion de codigos.",
    ])
    story.append(h2("Validaciones de importacion"))
    add_bullets(story, [
        "Codigo inexistente o repetido.",
        "Unidad no reconocida.",
        "Precio sin fecha.",
        "Fila sin nombre o especificacion.",
        "Valor negativo o formato invalido.",
        "Material que parece duplicado.",
    ])
    story.append(h2("Exportacion"))
    add_bullets(story, [
        "Presupuesto para cliente.",
        "APU detallado por actividad.",
        "Listado de materiales y cantidades.",
        "Listado de mano de obra.",
        "Listado de equipos y transporte.",
        "Comparativo de precios por proveedor.",
        "Historial de cambios y aprobaciones.",
    ])

    add_section(story, "24", "Reportes necesarios")
    story.append(make_table([
        ["Reporte", "Contenido"],
        ["Presupuesto resumido", "Capitulos, totales directos, indirectos, impuestos y valor final"],
        ["Presupuesto detallado", "Codigo, actividad, unidad, cantidad, precio unitario y valor parcial"],
        ["APU por actividad", "Materiales, mano de obra, equipos, transporte y subtotales"],
        ["Consolidado de materiales", "Material, cantidad total, unidad, precio y proveedor"],
        ["Consolidado de equipos", "Equipo, uso estimado, tarifa y modalidad"],
        ["Consolidado de mano de obra", "Cargo/cuadrilla, horas o jornadas y costos"],
        ["Consolidado de transporte", "Servicio, viajes, distancia y recargos"],
        ["Comparativo de cotizaciones", "Proveedores, precios, vigencia y seleccion"],
        ["Historial de precios", "Evolucion de precios por recurso y region"],
        ["Auditoria", "Usuario, accion, fecha, registro anterior y nuevo"],
    ], [48 * mm, 123 * mm]))

    add_section(story, "25", "Seguridad, trazabilidad y calidad")
    story.append(h2("Controles de seguridad"))
    add_bullets(story, [
        "Usuarios identificados y roles definidos.",
        "Permisos por modulo y por accion.",
        "Registro de inicio de sesion y acciones sensibles.",
        "Respaldo periodico de la informacion.",
        "Proteccion de documentos de proveedores y clientes.",
        "Revision de permisos de forma periodica.",
    ])
    story.append(h2("Auditoria minima"))
    story.append(make_table([
        ["Accion", "Debe registrar"],
        ["Crear recurso", "Usuario, fecha, datos iniciales y origen"],
        ["Cambiar precio", "Precio anterior, nuevo, fuente, fecha y usuario"],
        ["Cambiar APU", "Version anterior, version nueva, motivo y aprobador"],
        ["Aprobar presupuesto", "Usuario, fecha, estado y snapshot"],
        ["Inactivar registro", "Motivo, usuario, fecha y uso historico"],
        ["Importar archivo", "Archivo, cantidad de filas, errores y usuario"],
    ], [49 * mm, 122 * mm]))

    add_section(story, "26", "Requisitos no funcionales")
    story.append(make_table([
        ["Categoria", "Requisito"],
        ["Usabilidad", "Una persona familiarizada con presupuestos debe poder crear un presupuesto preliminar sin capacitacion extensa."],
        ["Rendimiento", "Las busquedas de catalogo y calculos comunes deben responder rapidamente incluso con miles de registros."],
        ["Trazabilidad", "Todo precio, version y aprobacion debe poder rastrearse."],
        ["Integridad", "No debe haber actividades con recursos inexistentes ni presupuestos sin unidad o cantidad valida."],
        ["Mantenibilidad", "Los catalogos, unidades, categorias y parametros deben actualizarse sin modificar el nucleo del producto."],
        ["Escalabilidad", "Debe soportar crecimiento de usuarios, proyectos, recursos y proveedores."],
        ["Exportabilidad", "Los informes deben ser legibles, imprimibles y faciles de compartir."],
        ["Disponibilidad", "La estrategia de respaldo y recuperacion debe estar definida antes de uso productivo."],
    ], [38 * mm, 133 * mm]))

    add_section(story, "27", "MVP recomendado")
    story.append(p("El MVP es la primera version util. Debe probar el proceso principal sin intentar resolver toda la gestion de una empresa constructora."))
    story.append(make_table([
        ["Fase", "Incluye", "Resultado"],
        ["MVP-1", "Materiales, Mano de obra, Equipos y Transporte con CRUD e inactivacion", "Catalogos unicos"],
        ["MVP-2", "Precios, proveedores, fuentes, fechas e historial", "Costos actualizables"],
        ["MVP-3", "Actividades/APUs relacionados con los catalogos", "Biblioteca tecnica reutilizable"],
        ["MVP-4", "Presupuesto por capitulos, cantidades y estados", "Presupuesto funcional"],
        ["MVP-5", "Versionamiento, congelamiento y aprobacion", "Trazabilidad historica"],
        ["MVP-6", "Importacion y exportacion de archivos", "Carga y entrega rapidas"],
        ["MVP-7", "Informes y auditoria basica", "Salida profesional y control"],
    ], [24 * mm, 101 * mm, 46 * mm], small=True))
    story.append(callout(
        "Criterio para no dispersarse",
        "No se debe iniciar con inteligencia artificial, inventario, facturacion, cronogramas avanzados o integraciones masivas. Primero debe comprobarse que los catalogos, APUs y presupuestos sean correctos, faciles de usar y confiables.",
        color=ORANGE, bg=HexColor("#FFF1E9")
    ))

    add_section(story, "28", "Criterios de aceptacion")
    story.append(p("La primera version se considerara correctamente definida cuando pueda demostrarse lo siguiente:"))
    add_bullets(story, [
        "No se puede guardar el mismo codigo dos veces dentro de un catalogo.",
        "El sistema advierte cuando un nuevo material parece repetido.",
        "Una actividad puede seleccionar materiales, mano de obra, equipos y transporte existentes.",
        "El APU calcula el costo directo por componente y total.",
        "Un material puede utilizarse en varias actividades sin duplicarse.",
        "Un cambio de precio conserva el historial y no altera presupuestos aprobados.",
        "Un APU aprobado puede versionarse sin borrar la version anterior.",
        "Un presupuesto preliminar puede convertirse en detallado.",
        "La aplicacion identifica precios vencidos o faltantes.",
        "El informe presenta supuestos, exclusiones y fecha de precios.",
        "Los usuarios solo pueden ejecutar acciones segun su rol.",
    ])

    add_section(story, "29", "Indicadores de exito")
    story.append(make_table([
        ["Indicador", "Como medirlo"],
        ["Tiempo de primer presupuesto", "Minutos desde la creacion del proyecto hasta una estimacion preliminar"],
        ["Porcentaje de APUs reutilizados", "APUs existentes utilizados frente a APUs creados desde cero"],
        ["Duplicados detectados", "Registros bloqueados o enviados a revision"],
        ["Precios actualizados", "Recursos con precio vigente frente al total"],
        ["Presupuestos aprobados sin correcciones", "Porcentaje que pasa revision sin errores de estructura"],
        ["Tiempo de actualizar precios", "Tiempo para actualizar una lista de recursos"],
        ["Trazabilidad", "Porcentaje de costos con fuente, fecha y usuario"],
        ["Adopcion", "Usuarios activos y presupuestos realizados por periodo"],
    ], [54 * mm, 117 * mm]))

    add_section(story, "30", "Riesgos y controles")
    story.append(make_table([
        ["Riesgo", "Control propuesto"],
        ["Precios desactualizados", "Fecha de vigencia, alertas y responsable de actualizacion"],
        ["Duplicidad de materiales", "Codigo unico, busqueda de similitud y aprobacion"],
        ["APU con rendimiento incorrecto", "Revision tecnica, versionamiento y comentarios"],
        ["Presupuesto aparentemente exacto con datos incompletos", "Supuestos, nivel de confianza y pendientes visibles"],
        ["Cambio retroactivo de un presupuesto", "Snapshot al aprobar y bloqueo historico"],
        ["Uso de material no equivalente", "Ficha tecnica, equivalencias aprobadas y control profesional"],
        ["Perdida de informacion", "Respaldos, auditoria y recuperacion probada"],
        ["Aplicacion demasiado compleja", "MVP, pruebas con usuarios y pantallas por flujo"],
    ], [55 * mm, 116 * mm]))

    add_section(story, "31", "Ruta de investigacion y validacion")
    story.append(p("Antes del desarrollo se recomienda validar el expediente con personas que elaboren presupuestos reales de subestaciones. Las entrevistas deben centrarse en el proceso actual y en los datos que ya tienen disponibles."))
    story.append(h2("Preguntas para usuarios reales"))
    add_bullets(story, [
        "Que catalogos mantienen actualmente y en que formato.",
        "Como construyen hoy un APU de montaje, reparacion o pruebas.",
        "Como registran precios de proveedores.",
        "Como actualizan los precios y con que frecuencia.",
        "Que campos consideran indispensables para un material o equipo.",
        "Que actividades se repiten en la mayoria de las subestaciones.",
        "Que reportes entrega normalmente la empresa.",
        "Que errores son mas costosos o frecuentes.",
        "Quienes revisan y aprueban los presupuestos.",
        "Que parte del proceso desearian hacer en menos tiempo.",
    ])
    story.append(h2("Resultado esperado de la validacion"))
    story.append(p("La investigacion debe producir un inventario real de materiales, equipos, mano de obra, transporte, actividades, unidades, precios y plantillas. Ese inventario sera la primera carga controlada del sistema y evitara diseñar los catalogos solo con supuestos."))

    add_section(story, "32", "Consideraciones normativas y tecnicas")
    story.append(p("Si el producto se utiliza en Colombia, debe mantenerse una revision normativa permanente. El Ministerio de Minas y Energia identifica al RETIE como el reglamento aplicable a instalaciones, productos y personas que intervienen en instalaciones electricas, y publica sus versiones y modificaciones oficiales. La aplicacion debe registrar documentos y referencias normativas, pero no debe presentarse como sustituto de la evaluacion tecnica o de conformidad."))
    story.append(p("En la definicion de APUs se debe mantener la separacion entre costos directos de mano de obra, materiales, equipos y herramientas, y los componentes indirectos que correspondan al presupuesto. La metodologia concreta, los porcentajes y los impuestos deben configurarse segun contrato, cliente, jurisdiccion y criterio profesional."))
    story.append(h2("Referencias iniciales para consulta"))
    refs = [
        ["Ministerio de Minas y Energia", "Reglamento Tecnico de Instalaciones Electricas (RETIE)", "https://www.minenergia.gov.co/es/misional/energia-electrica-2/reglamentos-tecnicos/reglamento-t%C3%A9cnico-de-instalaciones-el%C3%A9ctricas-retie/"],
        ["INVIAS", "Analisis de Precios Unitarios", "https://www.invias.gov.co/index.php/informacion-institucional/hechos-de-transparencia/analisis-de-precio-unitarios"],
        ["DANE", "Indice de Costos de la Construccion de Obras Civiles (ICOCIV)", "https://www.dane.gov.co/index.php/estadisticas-por-tema/precios-y-costos/indice-de-costos-de-la-construccion-de-obras-civiles-icociv"],
    ]
    story.append(make_table([["Entidad", "Referencia", "Enlace de consulta"]] + refs, [37 * mm, 67 * mm, 67 * mm], small=True))
    story.append(p("Las referencias anteriores son puntos de partida. Antes de convertirlas en reglas del sistema se debe verificar la version vigente, el alcance contractual y las especificaciones de cada operador de red o cliente." , "BodyMuted"))

    add_section(story, "33", "Conclusion del expediente")
    story.append(p("Presupuesto Henrricson debe construirse como una plataforma de datos tecnicos y costos, no como una hoja de calculo con pantallas. La decision mas importante es mantener catalogos unicos y relacionarlos con las actividades/APUs. Esa estructura evita repetir materiales, simplifica la actualizacion de precios, permite reutilizar experiencias y conserva la historia de cada presupuesto."))
    story.append(p("El producto tendra mayor valor si ofrece rapidez sin ocultar la razon del costo. El usuario debe poder obtener una estimacion preliminar en pocos minutos, pero tambien debe poder abrir cada actividad, revisar sus recursos, consultar el precio y comprobar la fuente."))
    story.append(Spacer(1, 7 * mm))
    story.append(callout(
        "Definicion final del producto",
        "Presupuesto Henrricson es una aplicacion para administrar catalogos unicos de Materiales, Mano de obra, Equipos y Transporte; crear y versionar Actividades/APUs relacionados con esos catalogos; actualizar precios con historial; y generar presupuestos preliminares o detallados para subestaciones y lineas electricas de alta, media y baja tension.",
        color=NAVY, bg=LIGHT_BLUE
    ))
    story.append(Spacer(1, 12 * mm))
    story.append(p("Fin del documento", "BodyMuted"))
    return story


if __name__ == "__main__":
    doc = TechnicalDocTemplate(
        str(OUT),
        leftMargin=20 * mm,
        rightMargin=20 * mm,
        topMargin=17 * mm,
        bottomMargin=17 * mm,
        title="Presupuesto Henrricson - Expediente Tecnico",
        author="Presupuesto Henrricson",
        subject="Definicion funcional y conceptual de aplicativo de presupuestos y APUs",
    )
    doc.build(build_story())
    print(OUT.resolve())
