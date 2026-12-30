"""Acrescenta ao Carta_Geotecnica.qgz o layout que reproduz o PDF de 2005.

Abre o projeto existente (não o recria) e adiciona o layout "Carta original (PDF 2005)",
com um estilo próprio em cada camada, para não mudar o outro layout.

Uso: C:\\OSGeo4W\\bin\\python-qgis-ltr.bat layout_pdf.py [previa.png]

As medidas (px) foram tiradas do PDF renderizado com 7000 px de largura.
Legenda, orientação, sistema de coordenadas, equipe, GEOSUL e perfis são
imagens recortadas do próprio PDF (docs/layout_pdf/).
"""
import math
import os
import sys

from qgis.core import (
    QgsApplication, QgsFillSymbol, QgsGeometryGeneratorSymbolLayer,
    QgsLinePatternFillSymbolLayer, QgsSymbol, QgsLayoutExporter, QgsLayoutItemLabel,
    QgsLayoutItemMap, QgsLayoutItemPicture, QgsLayoutItemPolyline,
    QgsLayoutItemShape, QgsLayoutPoint, QgsLayoutSize, QgsLineSymbol,
    QgsMapThemeCollection, QgsMarkerSymbol, QgsPrintLayout, QgsProject,
    QgsRectangle, QgsRuleBasedRenderer, QgsSingleSymbolRenderer, QgsTextFormat,
    QgsUnitTypes,
)
from qgis.PyQt.QtCore import QPointF, Qt
from qgis.PyQt.QtGui import QColor, QFont, QPolygonF

RAIZ = os.path.dirname(os.path.abspath(__file__))
PROJETO = os.path.join(RAIZ, "Carta_Geotecnica.qgz")
IMAGENS = os.path.join(RAIZ, "docs", "layout_pdf")
NOME = "Carta original (PDF 2005)"
TEMA = "PDF 2005"
TEMA_PADRAO = "Visualização"
MM = 1000.0 / 4815          # mm por px: 15 km ocupam 1000 mm em 1:15.000
L = QgsUnitTypes.LayoutMillimeters

app = QgsApplication([], False)
app.initQgis()
projeto = QgsProject.instance()
if not projeto.read(PROJETO):
    raise SystemExit("Não foi possível abrir " + PROJETO)
temas = projeto.mapThemeCollection()
raiz = projeto.layerTreeRoot()


def camada(nome):
    achadas = projeto.mapLayersByName(nome)
    if not achadas:
        raise SystemExit("Camada não encontrada: " + nome)
    return achadas[0]


def registro(c, estilo):
    r = QgsMapThemeCollection.MapThemeLayerRecord(c)
    r.usingCurrentStyle = True
    r.currentStyle = estilo
    r.isVisible = True
    return r


def gravar_tema(nome, registros):
    tema = QgsMapThemeCollection.MapThemeRecord()
    tema.setLayerRecords(registros)
    if temas.hasMapTheme(nome):
        temas.update(nome, tema)
    else:
        temas.insert(nome, tema)


def estilo_pdf(c):
    """Cria o estilo próprio deste layout e o deixa ativo; devolve o anterior."""
    estilos = c.styleManager()
    anterior = estilos.currentStyle()
    if anterior == TEMA:
        anterior = [n for n in estilos.styles() if n != TEMA][0]
        estilos.setCurrentStyle(anterior)
    estilos.removeStyle(TEMA)
    estilos.addStyleFromLayer(TEMA)
    estilos.setCurrentStyle(TEMA)
    return anterior


def formato(tamanho, cor, negrito=False):
    f = QgsTextFormat()
    fonte = QFont("Arial")
    fonte.setBold(negrito)
    f.setFont(fonte)
    f.setSize(tamanho)
    f.setColor(QColor(cor))
    return f


def rotulos(c, tamanho, cor):
    if c.labeling():
        cfg = c.labeling().settings()
        cfg.setFormat(formato(tamanho, cor))
        c.labeling().setSettings(cfg)


NOMES = [
    "Sondagens (SP)", "Estação de tratamento e córregos", "Rótulos de tipo de solo",
    "Perfil topográfico", "Área de interesse ambiental / sujeita a alagamento",
    "Cotas das curvas de nível", "Curvas de nível", "Lagoa/Alagado", "Quadras",
    "Carta por tipo de solo", "Solos (contorno)",
]
camadas = {n: camada(n) for n in NOMES}

# o outro layout continua com o que está visível e com os estilos atuais
if not temas.hasMapTheme(TEMA_PADRAO):
    visiveis = [n.layer() for n in raiz.findLayers() if n.isVisible()]
    gravar_tema(TEMA_PADRAO, [registro(c, c.styleManager().currentStyle()) for c in visiveis])
for outro in projeto.layoutManager().printLayouts():
    if outro.name() != NOME:
        for item in outro.items():
            if isinstance(item, QgsLayoutItemMap) and not item.followVisibilityPreset():
                item.setFollowVisibilityPreset(True)
                item.setFollowVisibilityPresetName(TEMA_PADRAO)

anteriores = {n: estilo_pdf(c) for n, c in camadas.items()}

# solos: cores da legenda do PDF, mantendo os textos
solo = camadas["Carta por tipo de solo"]
CORES = {
    "LVDF < 2": "223,255,119", "2 < LVDF < 4": "192,254,0", "LVDF > 4": "165,219,0",
    "GM < 2": "251,222,122", "2 < GM < 4": "214,163,0", "GM > 4": "249,189,0",
}
renderizador = solo.renderer().clone()
for i, categoria in enumerate(renderizador.categories()):
    renderizador.updateCategorySymbol(i, QgsFillSymbol.createSimple(
        {"color": CORES[categoria.value()], "outline_style": "no"}))
solo.setRenderer(renderizador)


def unico(nome, simbolo):
    camadas[nome].setRenderer(QgsSingleSymbolRenderer(simbolo))


unico("Solos (contorno)", QgsFillSymbol.createSimple(
    {"style": "no", "outline_color": "140,120,20", "outline_width": "0.25"}))
unico("Quadras", QgsFillSymbol.createSimple(
    {"style": "no", "outline_color": "40,40,200", "outline_width": "0.18", "outline_style": "dot"}))
unico("Curvas de nível", QgsLineSymbol.createSimple(
    {"color": "0,0,0", "width": "0.22", "line_style": "dash dot"}))
# área de alagamento: contorno pontilhado e hachura horizontal dentro dos anéis fechados
area = QgsLineSymbol.createSimple({"color": "70,40,220", "width": "0.7", "line_style": "dot"})
hachura = QgsFillSymbol.createSimple({"style": "no", "outline_style": "no"})
traco = QgsLinePatternFillSymbolLayer()
traco.setLineAngle(0)
traco.setDistance(1.3)
traco.setSubSymbol(QgsLineSymbol.createSimple(
    {"color": "70,40,220", "width": "0.18", "use_custom_dash": "1", "customdash": "3;1"}))
hachura.changeSymbolLayer(0, traco)
gerador = QgsGeometryGeneratorSymbolLayer.create({})
gerador.setSymbolType(QgsSymbol.Fill)
gerador.setGeometryExpression(
    "collect_geometries(array_foreach(generate_series(1, num_geometries($geometry)), "
    "if(is_closed(geometry_n($geometry, @element)), "
    "make_polygon(geometry_n($geometry, @element)), NULL)))")
gerador.setSubSymbol(hachura)
area.insertSymbolLayer(0, gerador)
unico("Área de interesse ambiental / sujeita a alagamento", area)
unico("Perfil topográfico", QgsLineSymbol.createSimple(
    {"color": "0,0,0", "width": "0.9", "use_custom_dash": "1", "customdash": "10;5"}))
unico("Sondagens (SP)", QgsMarkerSymbol.createSimple(
    {"name": "triangle", "color": "30,30,220", "outline_style": "no", "size": "3.4"}))
unico("Estação de tratamento e córregos", QgsMarkerSymbol.createSimple(
    {"name": "triangle", "color": "220,30,30", "outline_style": "no", "size": "3.4"}))
rotulos(camadas["Sondagens (SP)"], 9, "#1e1edc")
rotulos(camadas["Estação de tratamento e córregos"], 9, "#c81e1e")
rotulos(camadas["Rótulos de tipo de solo"], 12, "#000000")
rotulos(camadas["Cotas das curvas de nível"], 8, "#000000")

# só as lagoas maiores aparecem na carta original
lagoas = camadas["Lagoa/Alagado"]
grandes = QgsRuleBasedRenderer.Rule(None)
grandes.appendChild(QgsRuleBasedRenderer.Rule(
    QgsFillSymbol.createSimple({"color": "150,255,255", "outline_color": "0,90,200"}),
    0, 0, "$area > 8000", "Lagoa"))
lagoas.setRenderer(QgsRuleBasedRenderer(grandes))

ordem = [n.layer() for n in raiz.findLayers()]
gravar_tema(TEMA, [registro(c, TEMA) for c in ordem if c in camadas.values()])
for n, c in camadas.items():
    c.styleManager().setCurrentStyle(anteriores[n])

gerente = projeto.layoutManager()
if gerente.layoutByName(NOME):
    gerente.removeLayout(gerente.layoutByName(NOME))
layout = QgsPrintLayout(projeto)
layout.initializeDefaults()
layout.setName(NOME)
layout.pageCollection().page(0).setPageSize(QgsLayoutSize(7000 * MM, 3999 * MM, L))


def colocar(item, x0, y0, x1, y1):
    """Posiciona o item pelos cantos, em px do PDF."""
    layout.addLayoutItem(item)
    item.attemptMove(QgsLayoutPoint(x0 * MM, y0 * MM, L))
    item.attemptResize(QgsLayoutSize((x1 - x0) * MM, (y1 - y0) * MM, L))
    return item


def linha(x0, y0, x1, y1, cor="160,160,160", largura=0.25):
    pontos = QPolygonF([QPointF(x0 * MM, y0 * MM), QPointF(x1 * MM, y1 * MM)])
    item = QgsLayoutItemPolyline(pontos, layout)
    item.setSymbol(QgsLineSymbol.createSimple({"color": cor, "width": str(largura)}))
    layout.addLayoutItem(item)


def retangulo(x0, y0, x1, y1, largura):
    item = QgsLayoutItemShape(layout)
    item.setShapeType(QgsLayoutItemShape.Rectangle)
    item.setSymbol(QgsFillSymbol.createSimple(
        {"style": "no", "outline_color": "0,0,0", "outline_width": str(largura)}))
    colocar(item, x0, y0, x1, y1)


def texto(conteudo, xc, yc, tamanho, cor="#000000", largura=900, rotacao=0):
    item = QgsLayoutItemLabel(layout)
    item.setText(conteudo)
    item.setTextFormat(formato(tamanho, cor))
    item.setHAlign(Qt.AlignHCenter)
    item.setVAlign(Qt.AlignVCenter)
    altura = tamanho * 2.4
    colocar(item, xc - largura / 2, yc - altura / 2, xc + largura / 2, yc + altura / 2)
    if rotacao:
        item.setReferencePoint(item.Middle)
        item.setItemRotation(rotacao, True)


# malha de coordenadas: px = 697 + (E - 720000) * 0,321 ; 294 + (7545000 - N) * 0,321
def px_e(e):
    return 697 + (e - 720000) * 0.321


def px_n(n):
    return 294 + (7545000 - n) * 0.321


for e in [720000] + list(range(721000, 735001, 2000)):
    linha(px_e(e), px_n(7545000), px_e(e), px_n(7536000))
    texto("E=%d" % e, px_e(e) - 17, px_n(7545000) + 60, 9, "#808080", 140, -90)
for n in list(range(7545000, 7536999, -2000)) + [7536000]:
    linha(px_e(720000), px_n(n), px_e(735000), px_n(n))
    texto("N=%d" % n, px_e(720000) + 56, px_n(n) - 17, 9, "#808080", 140)

mapa = QgsLayoutItemMap(layout)
colocar(mapa, px_e(720000), px_n(7545000), px_e(735000), px_n(7536000))
mapa.setCrs(projeto.crs())
mapa.setExtent(QgsRectangle(720000, 7536000, 735000, 7545000))
mapa.attemptResize(QgsLayoutSize(1000, 600, L))
mapa.setScale(15000)
mapa.setBackgroundEnabled(False)
mapa.setFollowVisibilityPreset(True)
mapa.setFollowVisibilityPresetName(TEMA)

# marcas de dobra na margem
for x in (1870, 3584, 4799):
    linha(x, 27, x, 93, "0,0,0", 0.3)
    linha(x, 3905, x, 3970, "0,0,0", 0.3)
linha(495, 1978, 660, 1978, "0,0,0", 0.3)
linha(6440, 1978, 6506, 1978, "0,0,0", 0.3)

retangulo(495, 27, 6506, 3970, 0.4)
retangulo(660, 93, 6440, 3905, 1.6)


def imagem(arquivo, x0, y0, x1, y1):
    item = QgsLayoutItemPicture(layout)
    item.setPicturePath(os.path.join(IMAGENS, arquivo), QgsLayoutItemPicture.FormatRaster)
    colocar(item, x0, y0, x1, y1)


imagem("orientacao.png", 5630, 150, 6260, 725)
imagem("sistema.png", 5560, 750, 6400, 1132)
imagem("legenda.png", 5540, 1140, 6432, 2000)
texto("CARTA GEOTÉCNICA", 5992, 2833, 42, "#1e28b4")
texto("Dourados / MS", 5958, 2893, 29, "#1e28b4")
texto("Outubro 2004        Escala: 1/15.000", 5968, 2929, 18, "#1e28b4")
imagem("equipe.png", 5560, 2955, 6400, 3855)
imagem("geosul.png", 4830, 3440, 5550, 3860)
imagem("perfis.png", 730, 3205, 4460, 3903)

# por último, para não ficarem atrás das imagens
# nomes dos perfis nas pontas das linhas
pontas = []
for feicao in camadas["Perfil topográfico"].getFeatures():
    vertices = [(v.x(), v.y()) for v in feicao.geometry().vertices()]
    pontas.append(sorted([vertices[0], vertices[-1]]))
pontas.sort(key=lambda p: p[1][1] - p[0][1])  # A desce para leste; B sobe
for letra, (oeste, leste) in zip("AB", pontas):
    # texto inclinado como a linha
    angulo = math.degrees(math.atan2(oeste[1] - leste[1], leste[0] - oeste[0]))
    for ponto, sinal, marca in ((oeste, -1, ""), (leste, 1, "'")):
        dx = sinal * 55 * math.cos(math.radians(angulo))
        dy = sinal * 55 * math.sin(math.radians(angulo))
        texto("Perfil %s%s" % (letra, marca), px_e(ponto[0]) + dx, px_n(ponto[1]) + dy,
              12, largura=420, rotacao=angulo)

gerente.addLayout(layout)
if not projeto.write(PROJETO):
    raise SystemExit("Falha ao gravar " + PROJETO)
print("Layouts:", [x.name() for x in gerente.printLayouts()])

if len(sys.argv) > 1:
    opcoes = QgsLayoutExporter.ImageExportSettings()
    opcoes.dpi = float(sys.argv[2]) if len(sys.argv) > 2 else 45
    ok = QgsLayoutExporter(layout).exportToImage(sys.argv[1], opcoes)
    print("Prévia:", ok == QgsLayoutExporter.Success)

sys.stdout.flush()
os._exit(0)
