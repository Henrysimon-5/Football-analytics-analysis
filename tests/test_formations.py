"""
tests/test_formations.py – Unit tests for the formations module.
"""

from __future__ import annotations

import pytest

from src.formations import (
    ALL_FORMATIONS,
    DEFENSIVE_FORMATIONS,
    OFFENSIVE_FORMATIONS,
    FormationSpec,
    PlayType,
    PLAY_TYPES,
    get_formation,
    get_play_type,
    list_formations,
    list_play_types,
)


class TestFormationCatalogue:
    def test_offensive_formations_exist(self):
        assert len(OFFENSIVE_FORMATIONS) >= 4

    def test_defensive_formations_exist(self):
        assert len(DEFENSIVE_FORMATIONS) >= 4

    def test_all_formations_includes_both_sides(self):
        for name in OFFENSIVE_FORMATIONS:
            assert name in ALL_FORMATIONS
        for name in DEFENSIVE_FORMATIONS:
            assert name in ALL_FORMATIONS

    def test_formation_has_required_fields(self):
        for name, spec in ALL_FORMATIONS.items():
            assert isinstance(spec, FormationSpec)
            assert spec.name == name
            assert spec.side in ("offense", "defense", "special_teams")
            assert isinstance(spec.personnel, dict)

    def test_play_types_have_required_fields(self):
        for name, pt in PLAY_TYPES.items():
            assert isinstance(pt, PlayType)
            assert pt.category in ("run", "pass", "special")
            assert isinstance(pt.typical_down, list)


class TestGetFormation:
    def test_returns_spec_for_known_name(self):
        spec = get_formation("Shotgun")
        assert spec is not None
        assert spec.name == "Shotgun"

    def test_case_insensitive(self):
        spec = get_formation("shotgun")
        assert spec is not None

    def test_returns_none_for_unknown(self):
        assert get_formation("XYZ-Unknown") is None


class TestGetPlayType:
    def test_returns_play_type_for_known_name(self):
        pt = get_play_type("Inside Zone")
        assert pt is not None
        assert pt.name == "Inside Zone"

    def test_case_insensitive(self):
        pt = get_play_type("inside zone")
        assert pt is not None

    def test_returns_none_for_unknown(self):
        assert get_play_type("Banana Route") is None


class TestListFormations:
    def test_list_all(self):
        formations = list_formations()
        assert len(formations) == len(ALL_FORMATIONS)

    def test_filter_offense(self):
        formations = list_formations("offense")
        assert all(ALL_FORMATIONS[f].side == "offense" for f in formations)

    def test_filter_defense(self):
        formations = list_formations("defense")
        assert all(ALL_FORMATIONS[f].side == "defense" for f in formations)


class TestListPlayTypes:
    def test_list_all(self):
        plays = list_play_types()
        assert len(plays) == len(PLAY_TYPES)

    def test_filter_run(self):
        plays = list_play_types("run")
        assert all(PLAY_TYPES[p].category == "run" for p in plays)

    def test_filter_pass(self):
        plays = list_play_types("pass")
        assert all(PLAY_TYPES[p].category == "pass" for p in plays)
