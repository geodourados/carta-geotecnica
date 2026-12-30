# Carta Geotécnica - Dourados/MS

Shapefiles da carta geotécnica e projeto QGIS para visualização.

![Prévia](previa.png)

## Como abrir

Abra `Carta_Geotecnica.qgz` no QGIS. Os caminhos são relativos.

## Camadas (pasta `shp/`)

| Arquivo | Conteúdo |
|---|---|
| `carta_por_solo` | Classes por tipo de solo (GM e LVdf; faixas < 2, 2 a 4, > 4) |
| `solos` | Contorno das unidades de solo |
| `Legenda` | Pontos de rótulo do tipo de solo |
| `sondagem` | Sondagens SP-01 a SP-15 |
| `estacao_de_tratamento` | ETEs e identificação dos córregos |
| `perfil_topografico` | Linhas de perfil |
| `proteção ambiental` | Limites de proteção ambiental |
| `curacas de nivel` | Curvas de nível (nome do arquivo mantido como no original) |
| `curvas_de_nivel_txt` | Cotas das curvas de nível |
| `UTM` | Grade UTM |
| `backup - tipos de solo - shapes separados/` | Classes de solo em arquivos separados |

## Sistema de referência

SAD69 / UTM zona 21S (EPSG:29191).

## Origem

Cópia de `H:\MapaDourados\Carta geotécnica`, feita em 30/12/2026. Os arquivos `.rar` não foram incluídos.

## Regerar o projeto QGIS

```powershell
C:\OSGeo4W\bin\python-qgis-ltr.bat criar_projeto_qgis.py previa.png
```

O script sobrescreve o `.qgz`; ajustes feitos à mão no QGIS são perdidos.

## Pendências

- Confirmar o significado e a unidade das faixas (< 2, 2 a 4, > 4).
