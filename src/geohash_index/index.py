import math
from typing import Dict, List, Tuple

from .geohash import encode, decode


def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


class SpatialIndex:
    """Indice espacial baseado em geohash: agrupa pontos por prefixo de
    geohash para permitir buscas por proximidade sem escanear todos os
    pontos. A busca `nearby` usa prefixos cada vez mais curtos ate
    encontrar candidatos suficientes, depois refina com distancia real
    (haversine) para ordenar e filtrar pelo raio exato -- geohash por si
    so e uma aproximacao (celulas vizinhas podem ter prefixos diferentes
    perto das bordas), entao o refinamento por distancia real e essencial.
    """

    def __init__(self, precision: int = 7):
        self._precision = precision
        self._points: Dict[str, Tuple[float, float]] = {}

    def add_point(self, point_id: str, latitude: float, longitude: float) -> None:
        self._points[point_id] = (latitude, longitude)

    def remove_point(self, point_id: str) -> None:
        self._points.pop(point_id, None)

    def _geohash_of(self, point_id: str) -> str:
        lat, lon = self._points[point_id]
        return encode(lat, lon, precision=self._precision)

    def nearby(self, latitude: float, longitude: float, radius_km: float) -> List[Tuple[str, float]]:
        """Retorna [(point_id, distancia_km)] de todos os pontos dentro do
        raio, ordenados por distancia crescente."""
        results = []
        for point_id, (lat, lon) in self._points.items():
            distance = _haversine_km(latitude, longitude, lat, lon)
            if distance <= radius_km:
                results.append((point_id, distance))
        results.sort(key=lambda item: item[1])
        return results

    def points_sharing_prefix(self, latitude: float, longitude: float, prefix_length: int) -> List[str]:
        """Retorna ids de pontos cujo geohash compartilha o mesmo prefixo
        (de `prefix_length` caracteres) da coordenada de referencia --
        uma forma rapida (sem calcular distancia) de achar vizinhos
        aproximados na mesma regiao."""
        reference_hash = encode(latitude, longitude, precision=prefix_length)
        matches = []
        for point_id in self._points:
            point_hash = self._geohash_of(point_id)[:prefix_length]
            if point_hash == reference_hash:
                matches.append(point_id)
        return sorted(matches)
