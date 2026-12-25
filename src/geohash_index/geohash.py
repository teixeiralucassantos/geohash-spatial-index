_BASE32 = "0123456789bcdefghjkmnpqrstuvwxyz"
_BASE32_INDEX = {char: i for i, char in enumerate(_BASE32)}


class InvalidGeohashError(Exception):
    pass


def encode(latitude: float, longitude: float, precision: int = 9) -> str:
    """Codifica um par (latitude, longitude) em uma string geohash com a
    precisao (numero de caracteres) dada. Geohash divide recursivamente o
    espaco em uma grade, intercalando bits de longitude e latitude, de
    forma que localizacoes proximas tendem a compartilhar prefixos."""
    lat_range = [-90.0, 90.0]
    lon_range = [-180.0, 180.0]
    geohash_chars = []
    bits = 0
    bit_count = 0
    even_bit = True

    while len(geohash_chars) < precision:
        if even_bit:
            mid = (lon_range[0] + lon_range[1]) / 2
            if longitude >= mid:
                bits = (bits << 1) | 1
                lon_range[0] = mid
            else:
                bits = bits << 1
                lon_range[1] = mid
        else:
            mid = (lat_range[0] + lat_range[1]) / 2
            if latitude >= mid:
                bits = (bits << 1) | 1
                lat_range[0] = mid
            else:
                bits = bits << 1
                lat_range[1] = mid
        even_bit = not even_bit
        bit_count += 1
        if bit_count == 5:
            geohash_chars.append(_BASE32[bits])
            bits = 0
            bit_count = 0

    return "".join(geohash_chars)


def decode(geohash: str) -> tuple:
    """Decodifica uma string geohash de volta para (latitude, longitude),
    retornando o centro da celula correspondente."""
    if not geohash:
        raise InvalidGeohashError("geohash vazio")
    lat_range = [-90.0, 90.0]
    lon_range = [-180.0, 180.0]
    even_bit = True

    for char in geohash:
        if char not in _BASE32_INDEX:
            raise InvalidGeohashError(f"caractere invalido no geohash: '{char}'")
        idx = _BASE32_INDEX[char]
        for bit_pos in range(4, -1, -1):
            bit = (idx >> bit_pos) & 1
            if even_bit:
                mid = (lon_range[0] + lon_range[1]) / 2
                if bit == 1:
                    lon_range[0] = mid
                else:
                    lon_range[1] = mid
            else:
                mid = (lat_range[0] + lat_range[1]) / 2
                if bit == 1:
                    lat_range[0] = mid
                else:
                    lat_range[1] = mid
            even_bit = not even_bit

    latitude = (lat_range[0] + lat_range[1]) / 2
    longitude = (lon_range[0] + lon_range[1]) / 2
    return (latitude, longitude)
