"""Unit tests for clean_street_name() and bearing_deg() in osm_loader."""

import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.simulation.osm_loader import bearing_deg, clean_street_name


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("Amir Temur shoh ko'chasi", "Amir Temur"),
        ("Farg'ona Yo'li", "Farg‘ona yo‘li"),
        ("Ma'rifat ko'chasi", "Ma’rifat"),
        ("Шастри улица", "Shastri"),
        ("", ""),
        # Other apostrophe characters (backtick, modifier letter turned comma/apostrophe)
        ("O`zbekiston ko`chasi", "O‘zbekiston"),
        ("Gʻafur Gʻulom Koʼchasi", "G‘afur G‘ulom"),
        # Cyrillic transliteration and prefix/suffix stripping
        ("проспект Навои", "Navoi"),
        ("Қоратош улица", "Qoratosh"),
        # Whitespace collapsing and Halqa/Yo'li lowercasing
        ("Kichik   Halqa Yo'li", "Kichik halqa yo‘li"),
    ],
)
def test_clean_street_name(raw: str, expected: str) -> None:
    assert clean_street_name(raw) == expected


@pytest.mark.parametrize(
    "lat1, lng1, lat2, lng2, expected_deg",
    [
        (41.3111, 69.2797, 41.3211, 69.2797, 0.0),    # north
        (41.3111, 69.2797, 41.3111, 69.2897, 90.0),   # east
        (41.3111, 69.2797, 41.3011, 69.2797, 180.0),  # south
        (41.3111, 69.2797, 41.3111, 69.2697, 270.0),  # west
    ],
)
def test_bearing_deg_cardinal_directions(
    lat1: float, lng1: float, lat2: float, lng2: float, expected_deg: float
) -> None:
    assert bearing_deg(lat1, lng1, lat2, lng2) == pytest.approx(expected_deg, abs=1e-6)
