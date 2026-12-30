"""Gera Carta_Geotecnica.qgz a partir dos shapefiles de shp/.

Uso: C:\\OSGeo4W\\bin\\python-qgis-ltr.bat criar_projeto_qgis.py [previa.png]
"""
import os
import sys

from qgis.core import (
    QgsApplication, QgsCategorizedSymbolRenderer, QgsCoordinateReferenceSystem,
    QgsFillSymbol, QgsLineSymbol, QgsMapRendererParallelJob, QgsMapSettings,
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
protecao = carregar("proteção ambiental.shp", "Proteção ambiental", ocorrencias)
linha(protecao, "20,120,40", 0.8)

cotas = carregar("curvas_de_nivel_txt.shp", "Cotas das curvas de nível", topografia)
simbolo(cotas, QgsMarkerSymbol.createSimple(
    {"name": "circle", "color": "0,0,0,0", "outline_style": "no", "size": "0"}))
rotulo(cotas, "altitude", 7, "120,80,40")
curvas = carregar("curacas de nivel.shp", "Curvas de nível", topografia)
linha(curvas, "150,100,50", 0.2)
utm = carregar("UTM.shp", "Grade UTM", topografia, visivel=False)
linha(utm, "120,120,120", 0.2)

solo = carregar("carta_por_solo.shp", "Carta por tipo de solo", carta)
CLASSES = [
    ("GM < 2", "199,233,180"), ("2 < GM < 4", "120,198,121"), ("GM > 4", "35,132,67"),
    ("LVDF < 2", "252,187,161"), ("2 < LVDF < 4", "239,101,72"), ("LVDF > 4", "165,15,21"),
]
solo.setRenderer(QgsCategorizedSymbolRenderer("TIPO", [
    QgsRendererCategory(
        valor, QgsFillSymbol.createSimple({"color": cor, "outline_style": "no"}), valor)
    for valor, cor in CLASSES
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
destino = os.path.join(RAIZ, "Carta_Geotecnica.qgz")
if not projeto.write(destino):
    raise SystemExit("Falha ao gravar " + destino)
print("Projeto gravado:", destino)

if len(sys.argv) > 1:
    mapa = QgsMapSettings()
    mapa.setLayers([n.layer() for n in raiz.findLayers() if n.isVisible()])
    mapa.setDestinationCrs(projeto.crs())
    mapa.setExtent(extensao)
    mapa.setOutputSize(QSize(1400, 1100))
    mapa.setBackgroundColor(QColor("white"))
    trabalho = QgsMapRendererParallelJob(mapa)
    trabalho.start()
    trabalho.waitForFinished()
    trabalho.renderedImage().save(sys.argv[1])

sys.stdout.flush()
os._exit(0)  # evita falha do PyQGIS ao encerrar
