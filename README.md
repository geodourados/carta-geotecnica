# Carta Geotécnica - Dourados/MS

Shapefiles da Carta Geotécnica de Dourados (Prefeitura Municipal / IPLAN, execução GEOSUL, outubro de 2004) e projeto QGIS que reproduz o mapa, com layout de impressão em 1:15.000.

## Documentos originais

- [Carta em PDF](docs/Carta_Geot%C3%A9cnica.pdf)
- [Carta escaneada com o relatório técnico](docs/Carta%20geotecnica%20Dourados%20-%20MS%20-%20Escaneada.pdf)

![Prévia](previa.png)

## Como abrir

Abra `Carta_Geotecnica.qgz` no QGIS. Os caminhos são relativos.

## Camadas (pasta `shp/`)

| Arquivo | Conteúdo |
|---|---|
| `carta_por_solo` | Latossolo Vermelho (LVdf) e Gleissolo Melânico (GM), por faixa de declividade: 0-2%, 2-4% e > 4% |
| `solos` | Contorno das unidades de solo |
| `Legenda` | Pontos de rótulo do tipo de solo |
| `sondagem` | Sondagens SP-01 a SP-15 |
| `estacao_de_tratamento` | ETEs e identificação dos córregos |
| `perfil_topografico` | Linhas de perfil |
| `proteção ambiental` | Limites de proteção ambiental |
| `curacas de nivel` | Curvas de nível (nome do arquivo mantido como no original) |
| `curvas_de_nivel_txt` | Cotas das curvas de nível |
| `UTM` | Grade UTM |
| `base/quadra` | Quadras (arquivo atual, de 2015; difere da base de 2004) |
| `base/Hidrografia`, `base/Lagoas` | Hidrografia e lagoas (2008) |
| `backup - tipos de solo - shapes separados/` | Classes de solo em arquivos separados |

## Sistema de referência

SAD69 / UTM zona 21S (EPSG:29191).

## Origem

Cópia dos arquivos da carta, da hidrografia e das quadras mantidos pela Prefeitura, feita em 30/12/2026.

## Regerar o projeto QGIS

```powershell
C:\OSGeo4W\bin\python-qgis-ltr.bat criar_projeto_qgis.py previa.png
```

O script sobrescreve o `.qgz`; ajustes feitos à mão no QGIS são perdidos.

## Layouts de impressão

- `Carta Geotécnica 1:15.000`: layout com a base cartográfica atual e cores da versão escaneada.
- `Carta original (PDF 2005)`: reproduz o arranjo de `docs/Carta_Geotécnica.pdf`. Legenda, orientação, sistema de coordenadas, equipe, GEOSUL e perfis são imagens recortadas do PDF (`docs/layout_pdf/`); mapa, malha e título são do QGIS.

![Layout do PDF](previa_layout_pdf.png)

Para recriar o segundo layout sem refazer o projeto (depois de `criar_projeto_qgis.py`, rode também):

```powershell
C:\OSGeo4W\bin\python-qgis-ltr.bat layout_pdf.py previa_layout_pdf.png
```
