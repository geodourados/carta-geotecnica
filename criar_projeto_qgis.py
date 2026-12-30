"""Gera Carta_Geotecnica.qgz a partir dos shapefiles de shp/.

Uso: C:\\OSGeo4W\\bin\\python-qgis-ltr.bat criar_projeto_qgis.py [previa.png]
"""
import os
import sys

from qgis.core import (
    QgsApplication, QgsCategorizedSymbolRenderer, QgsCoordinateReferenceSystem,
    QgsFillSymbol, QgsLineSymbol, QgsLayoutExporter, QgsLayoutItemLabel,
    QgsLayoutItemLegend, QgsLayoutItemMap, QgsLayoutItemMapGrid, QgsLayoutItemPicture,
    QgsLayoutItemScaleBar, QgsLayoutPoint, QgsLayoutSize, QgsPrintLayout, QgsUnitTypes, QgsMapRendererParallelJob, QgsMapSettings,
    QgsMarkerSymbol, QgsPalLayerSettings, QgsProject, QgsReferencedRectangle,
    QgsRendererCategory, QgsSingleSymbolRenderer, QgsTextBufferSettings,
    QgsTextFormat, QgsVectorLayer, QgsVectorLayerSimpleLabeling,
)
from qgis.PyQt.QtCore import QSize
from qgis.PyQt.QtGui import QColor

RAIZ = os.path.dirname(os.path.abspath(__file__))
SHP = os.path.join(RAIZ, "shp")
BACKUP = os.path.join(SHP, "backup - tipos de solo - shapes separados")

app = QgsApplication([], False)
app.initQgis()
projeto = QgsProject.instance()
projeto.setCrs(QgsCoordinateReferenceSystem("EPSG:29191"))  # SAD69 / UTM 21S
projeto.setTitle("Carta Geotécnica - Dourados/MS")


def carregar(arquivo, nome, grupo, pasta=SHP, visivel=True):
    camada = QgsVectorLayer(os.path.join(pasta, arquivo), nome, "ogr")
    if not camada.isValid():
        raise SystemExit("Camada inválida: " + arquivo)
    projeto.addMapLayer(camada, False)
    grupo.addLayer(camada).setItemVisibilityChecked(visivel)
    return camada


def simbolo(camada, s):
    camada.setRenderer(QgsSingleSymbolRenderer(s))


def linha(camada, cor, largura, estilo="solid"):
    simbolo(camada, QgsLineSymbol.createSimple(
        {"color": cor, "width": str(largura), "line_style": estilo}))


def rotulo(camada, campo, tamanho, cor="0,0,0"):
    texto = QgsTextFormat()
    texto.setSize(tamanho)
    texto.setColor(QColor(*map(int, cor.split(","))))
    halo = QgsTextBufferSettings()
    halo.setEnabled(True)
    halo.setSize(0.7)
    texto.setBuffer(halo)
    cfg = QgsPalLayerSettings()
    cfg.fieldName = campo
    cfg.setFormat(texto)
    camada.setLabeling(QgsVectorLayerSimpleLabeling(cfg))
    camada.setLabelsEnabled(True)


raiz = projeto.layerTreeRoot()
# a primeira camada adicionada fica no topo do desenho
ocorrencias = raiz.addGroup("Investigações e referências")
topografia = raiz.addGroup("Topografia")
base_carto = raiz.addGroup("Base cartográfica")
carta = raiz.addGroup("Carta geotécnica")
separados = raiz.addGroup("Solos separados (backup)")

sondagem = carregar("sondagem.shp", "Sondagens (SP)", ocorrencias)
simbolo(sondagem, QgsMarkerSymbol.createSimple(
    {"name": "circle", "color": "0,0,0", "outline_color": "255,255,255", "size": "3"}))
rotulo(sondagem, "pontos_son", 8)

ete = carregar("estacao_de_tratamento.shp", "Estação de tratamento e córregos", ocorrencias)
simbolo(ete, QgsMarkerSymbol.createSimple(
    {"name": "square", "color": "31,120,180", "size": "3"}))
rotulo(ete, "nome", 9, "20,70,130")

legenda = carregar("Legenda.shp", "Rótulos de tipo de solo", ocorrencias)
simbolo(legenda, QgsMarkerSymbol.createSimple(
    {"name": "circle", "color": "0,0,0,0", "outline_style": "no", "size": "0"}))
rotulo(legenda, "TEXTSTRING", 9)

perfil = carregar("perfil_topografico.shp", "Perfil topográfico", ocorrencias)
linha(perfil, "0,0,0", 0.6, "dash")
protecao = carregar("proteção ambiental.shp", "Área de interesse ambiental / sujeita a alagamento", ocorrencias)
linha(protecao, "20,40,190", 0.9)

cotas = carregar("curvas_de_nivel_txt.shp", "Cotas das curvas de nível", topografia)
simbolo(cotas, QgsMarkerSymbol.createSimple(
    {"name": "circle", "color": "0,0,0,0", "outline_style": "no", "size": "0"}))
rotulo(cotas, "altitude", 7, "120,80,40")
curvas = carregar("curacas de nivel.shp", "Curvas de nível", topografia)
linha(curvas, "150,100,50", 0.2)
utm = carregar("UTM.shp", "Grade UTM", topografia, visivel=False)
linha(utm, "120,120,120", 0.2)

BASE = os.path.join(SHP, "base")
lagoas = carregar("Lagoas.shp", "Lagoa/Alagado", base_carto, pasta=BASE)
if lagoas.geometryType() == 2:
    simbolo(lagoas, QgsFillSymbol.createSimple(
        {"color": "90,210,240", "outline_color": "0,90,200"}))
else:
    linha(lagoas, "0,140,210", 0.4)
rios = carregar("Hidrografia.shp", "Hidrografia", base_carto, pasta=BASE)
linha(rios, "0,110,220", 0.4)
quadras = carregar("quadra.shp", "Quadras", base_carto, pasta=BASE)
if quadras.geometryType() == 2:
    simbolo(quadras, QgsFillSymbol.createSimple(
        {"style": "no", "outline_color": "70,70,70", "outline_width": "0.12"}))
else:
    linha(quadras, "70,70,70", 0.12)

solo = carregar("carta_por_solo.shp", "Carta por tipo de solo", carta)
LV = "LATOSSOLO VERMELHO distroférrico típico, textura muito argilosa\ncom declividade "
GM = ("GLEISSOLO MELÂNICO eutrófico ou distrófico, associado a GLEISSOLO\n"
      "HÁPLICO (GH) e PLINTOSSOLO HÁPLICO distrófico (FXd), declividade ")
CLASSES = [
    ("LVDF < 2", "158,204,90", LV + "de 0-2%"),
    ("2 < LVDF < 4", "112,173,62", LV + "de 2-4%"),
    ("LVDF > 4", "82,120,50", LV + "> 4%"),
    ("GM < 2", "255,167,82", GM + "de 0-2%"),
    ("2 < GM < 4", "225,122,55", GM + "de 2-4%"),
    ("GM > 4", "142,84,42", GM + "> 4%"),
]
solo.setRenderer(QgsCategorizedSymbolRenderer("TIPO", [
    QgsRendererCategory(
        valor, QgsFillSymbol.createSimple({"color": cor, "outline_style": "no"}), texto)
    for valor, cor, texto in CLASSES
]))
base = carregar("solos.shp", "Solos (contorno)", carta)
simbolo(base, QgsFillSymbol.createSimple(
    {"style": "no", "outline_color": "60,60,60", "outline_width": "0.2"}))

for arquivo in sorted(os.listdir(BACKUP)):
    if arquivo.lower().endswith(".shp"):
        carregar(arquivo, arquivo[:-4], separados, pasta=BACKUP, visivel=False)
separados.setItemVisibilityChecked(False)
separados.setExpanded(False)

extensao = solo.extent()
extensao.scale(1.1)
projeto.viewSettings().setDefaultViewExtent(
    QgsReferencedRectangle(extensao, projeto.crs()))
L = QgsUnitTypes.LayoutMillimeters
layout = QgsPrintLayout(projeto)
layout.initializeDefaults()
layout.setName("Carta Geotécnica 1:15.000")
layout.pageCollection().page(0).setPageSize(QgsLayoutSize(1189, 841, L))


def colocar(item, x, y, w, h):
    layout.addLayoutItem(item)
    item.attemptMove(QgsLayoutPoint(x, y, L))
    item.attemptResize(QgsLayoutSize(w, h, L))
    return item


quadro = colocar(QgsLayoutItemMap(layout), 20, 20, 950, 801)
quadro.setCrs(projeto.crs())
quadro.setExtent(extensao)
quadro.attemptResize(QgsLayoutSize(950, 801, L))  # setExtent altera o tamanho
quadro.setScale(15000)
quadro.setFrameEnabled(True)
grade = quadro.grid()
grade.setEnabled(True)
grade.setIntervalX(2000)
grade.setIntervalY(2000)
grade.setStyle(QgsLayoutItemMapGrid.Cross)
grade.setAnnotationEnabled(True)
grade.setAnnotationPrecision(0)


def texto(conteudo, x, y, w, h, tamanho, negrito=False):
    item = QgsLayoutItemLabel(layout)
    item.setText(conteudo)
    fmt = QgsTextFormat()
    fmt.setSize(tamanho)
    fonte = fmt.font()
    fonte.setBold(negrito)
    fmt.setFont(fonte)
    item.setTextFormat(fmt)
    return colocar(item, x, y, w, h)


norte = QgsLayoutItemPicture(layout)
norte.setPicturePath(os.path.join(QgsApplication.pkgDataPath(), "svg", "arrows", "NorthArrow_02.svg"))
colocar(norte, 1055, 25, 45, 55)
legenda_layout = QgsLayoutItemLegend(layout)
legenda_layout.setTitle("LEGENDA")
legenda_layout.setAutoUpdateModel(False)
arvore = legenda_layout.model().rootGroup()
arvore.removeAllChildren()
for camada in (solo, lagoas, rios, protecao, sondagem, ete, perfil, curvas, quadras):
    arvore.addLayer(camada)
colocar(legenda_layout, 980, 95, 200, 380)
texto("CARTA GEOTÉCNICA\nDourados / MS\nOutubro 2004    Escala 1:15.000", 985, 500, 195, 55, 26, True)
texto("Prefeitura Municipal de Dourados - IPLAN\nExecução: GEOSUL Geoprocessamento e Meio Ambiente\n"
      "Sistema de coordenadas: UTM 21S, SAD69", 985, 570, 195, 40, 14)
barra = QgsLayoutItemScaleBar(layout)
barra.setStyle("Single Box")
barra.setLinkedMap(quadro)
barra.setUnits(QgsUnitTypes.DistanceMeters)
barra.setNumberOfSegmentsLeft(0)
barra.setNumberOfSegments(4)
barra.setUnitsPerSegment(500)
barra.setUnitLabel("m")
colocar(barra, 985, 630, 180, 20)
projeto.layoutManager().addLayout(layout)

destino = os.path.join(RAIZ, "Carta_Geotecnica.qgz")
if not projeto.write(destino):
    raise SystemExit("Falha ao gravar " + destino)
print("Projeto gravado:", destino)

if len(sys.argv) > 1:
    opcoes = QgsLayoutExporter.ImageExportSettings()
    opcoes.dpi = 50
    resultado = QgsLayoutExporter(layout).exportToImage(sys.argv[1], opcoes)
    print("Prévia:", resultado == QgsLayoutExporter.Success)

sys.stdout.flush()
os._exit(0)  # evita falha do PyQGIS ao encerrar
