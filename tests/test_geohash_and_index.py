import pytest

from geohash_index.geohash import encode, decode, InvalidGeohashError
from geohash_index.index import SpatialIndex


def test_encode_produces_string_of_requested_length():
    gh = encode(latitude=-23.5505, longitude=-46.6333, precision=8)
    assert len(gh) == 8


def test_encode_decode_round_trip_is_approximately_accurate():
    lat, lon = -23.5505, -46.6333
    gh = encode(lat, lon, precision=9)
    decoded_lat, decoded_lon = decode(gh)
    assert decoded_lat == pytest.approx(lat, abs=0.001)
    assert decoded_lon == pytest.approx(lon, abs=0.001)


def test_nearby_points_share_longer_common_prefix_than_distant_points():
    sao_paulo = encode(-23.5505, -46.6333, precision=8)
    nearby_in_sao_paulo = encode(-23.5510, -46.6340, precision=8)
    tokyo = encode(35.6895, 139.6917, precision=8)

    def common_prefix_len(a, b):
        length = 0
        for ca, cb in zip(a, b):
            if ca != cb:
                break
            length += 1
        return length

    assert common_prefix_len(sao_paulo, nearby_in_sao_paulo) > common_prefix_len(sao_paulo, tokyo)


def test_decode_raises_on_invalid_character():
    with pytest.raises(InvalidGeohashError):
        decode("abc!@#")


def test_decode_raises_on_empty_string():
    with pytest.raises(InvalidGeohashError):
        decode("")


def test_spatial_index_nearby_returns_points_within_radius():
    index = SpatialIndex(precision=7)
    index.add_point("loja-centro", -23.5505, -46.6333)
    index.add_point("loja-proxima", -23.5520, -46.6350)
    index.add_point("loja-tokyo", 35.6895, 139.6917)

    results = index.nearby(-23.5505, -46.6333, radius_km=5)
    ids = [r[0] for r in results]
    assert "loja-centro" in ids
    assert "loja-proxima" in ids
    assert "loja-tokyo" not in ids


def test_spatial_index_nearby_results_sorted_by_distance():
    index = SpatialIndex()
    index.add_point("a", -23.5505, -46.6333)
    index.add_point("b", -23.6000, -46.7000)  # mais longe
    index.add_point("c", -23.5510, -46.6340)  # mais perto

    results = index.nearby(-23.5505, -46.6333, radius_km=50)
    ids_in_order = [r[0] for r in results]
    assert ids_in_order.index("c") < ids_in_order.index("b")


def test_remove_point_excludes_it_from_future_queries():
    index = SpatialIndex()
    index.add_point("a", -23.5505, -46.6333)
    index.remove_point("a")

    results = index.nearby(-23.5505, -46.6333, radius_km=10)
    assert results == []


def test_points_sharing_prefix_groups_colocated_points():
    index = SpatialIndex(precision=8)
    index.add_point("a", -23.5505, -46.6333)
    index.add_point("b", -23.5510, -46.6340)
    index.add_point("c", 35.6895, 139.6917)

    matches = index.points_sharing_prefix(-23.5505, -46.6333, prefix_length=4)
    assert "a" in matches
    assert "c" not in matches


def test_nearby_with_zero_points_returns_empty_list():
    index = SpatialIndex()
    assert index.nearby(0, 0, radius_km=100) == []
