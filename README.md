# Geohash Spatial Index

Implementacao do algoritmo de geohash (codificacao de coordenadas
geograficas em strings curtas) e um indice espacial que o usa para buscas
de proximidade, no estilo do que sistemas como Redis (GEOADD/GEORADIUS) ou
Elasticsearch implementam para consultas geoespaciais.

## Funcionalidades

- `encode(lat, lon, precision)`: codifica uma coordenada em uma string
  geohash (base32), intercalando bits de longitude e latitude.
- `decode(geohash)`: decodifica de volta para o centro aproximado da
  celula representada pela string.
- `SpatialIndex.add_point` / `remove_point`: gerencia pontos de interesse
  no indice (ex: lojas, usuarios, veiculos).
- `SpatialIndex.nearby(lat, lon, radius_km)`: retorna todos os pontos
  dentro de um raio, ordenados por distancia real (formula de haversine).
- `SpatialIndex.points_sharing_prefix`: agrupa rapidamente pontos que
  caem na mesma regiao aproximada (mesmo prefixo de geohash).

## Problema resolvido / Arquitetura

Encontrar "todos os pontos proximos de uma coordenada" em um banco
tradicional exigiria calcular a distancia de cada ponto a referencia —
caro em grandes volumes. Geohash resolve isso convertendo coordenadas 2D
em uma string 1D onde localizacoes proximas tendem a compartilhar
prefixos, permitindo indexar por prefixo (como um indice de texto comum)
para reduzir drasticamente os candidatos antes de calcular distancia
real. A limitacao classica do geohash — duas celulas vizinhas podem ter
prefixos completamente diferentes perto das bordas da grade — e por isso
o `SpatialIndex.nearby` sempre refina o resultado com a formula de
haversine (distancia real sobre a superficie da Terra) em vez de confiar
cegamente no prefixo.

- `src/geohash_index/geohash.py` — `encode`/`decode`: implementacao
  classica de geohash, intercalando bits de longitude/latitude e
  codificando grupos de 5 bits em caracteres base32.
- `src/geohash_index/index.py` — `SpatialIndex`: combina geohash com
  calculo de distancia haversine para buscas por raio.

## Instalacao

```powershell
pip install -r requirements.txt
```

## Uso

```python
from geohash_index.index import SpatialIndex

index = SpatialIndex()
index.add_point("loja-1", latitude=-23.5505, longitude=-46.6333)
index.add_point("loja-2", latitude=-23.5520, longitude=-46.6350)

proximas = index.nearby(-23.5505, -46.6333, radius_km=5)
```

## Testes

```powershell
pytest -v
```

10 testes cobrindo codificacao/decodificacao com precisao aproximada,
prefixos compartilhados entre pontos proximos, busca por raio com
ordenacao por distancia real, remocao de pontos e tratamento de geohash
invalido.

## Limitacoes conhecidas

- `nearby` faz uma varredura linear sobre todos os pontos para calcular
  distancia exata (o indice por geohash e usado apenas em
  `points_sharing_prefix`); uma implementacao de producao indexaria os
  pontos por prefixo de geohash em uma arvore/trie para reduzir
  candidatos antes do calculo de distancia, especialmente com milhoes de
  pontos.
- Nao trata o antimeridiano (longitude +-180) nem os polos como casos
  especiais na busca por vizinhanca.

## Licenca

MIT
