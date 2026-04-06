"""
formations.py – Pre-snap formation and play-type definitions.

Defines the standard offensive and defensive formations that the film analyzer
recognizes, along with the expected alignment metrics for each position group.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Tuple


# ---------------------------------------------------------------------------
# Position groups
# ---------------------------------------------------------------------------

OFFENSE_POSITIONS = {
    "QB",   # Quarterback
    "RB",   # Running back
    "FB",   # Fullback
    "WR",   # Wide receiver
    "TE",   # Tight end
    "LT",   # Left tackle
    "LG",   # Left guard
    "C",    # Center
    "RG",   # Right guard
    "RT",   # Right tackle
}

DEFENSE_POSITIONS = {
    "DT",   # Defensive tackle
    "DE",   # Defensive end
    "NT",   # Nose tackle
    "MLB",  # Middle linebacker
    "OLB",  # Outside linebacker
    "CB",   # Cornerback
    "SS",   # Strong safety
    "FS",   # Free safety
    "NB",   # Nickel back
    "DB",   # Dime back
}

SPECIAL_TEAMS_POSITIONS = {"K", "P", "LS", "PR", "KR"}

ALL_POSITIONS = OFFENSE_POSITIONS | DEFENSE_POSITIONS | SPECIAL_TEAMS_POSITIONS


# ---------------------------------------------------------------------------
# Formation dataclasses
# ---------------------------------------------------------------------------

@dataclass
class FormationSpec:
    """Describes a named football formation and its typical personnel grouping."""

    name: str
    side: str                          # "offense" | "defense" | "special_teams"
    personnel: Dict[str, int]          # position -> expected count on field
    key_alignments: List[str] = field(default_factory=list)
    strengths: List[str] = field(default_factory=list)
    weaknesses: List[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Known offensive formations
# ---------------------------------------------------------------------------

OFFENSIVE_FORMATIONS: Dict[str, FormationSpec] = {
    "I-Formation": FormationSpec(
        name="I-Formation",
        side="offense",
        personnel={"QB": 1, "RB": 1, "FB": 1, "WR": 2, "TE": 1, "OL": 5},
        key_alignments=["FB directly behind QB", "RB directly behind FB"],
        strengths=["power run game", "play-action passing"],
        weaknesses=["predictable run direction", "limited spread of defenders"],
    ),
    "Shotgun": FormationSpec(
        name="Shotgun",
        side="offense",
        personnel={"QB": 1, "RB": 1, "WR": 3, "TE": 1, "OL": 5},
        key_alignments=["QB 5-7 yards behind center"],
        strengths=["quick passing game", "QB reads defense pre-snap", "RPO opportunities"],
        weaknesses=["limited play-action threat", "QB exposed to blitz"],
    ),
    "Pistol": FormationSpec(
        name="Pistol",
        side="offense",
        personnel={"QB": 1, "RB": 1, "WR": 3, "TE": 1, "OL": 5},
        key_alignments=["QB 3-4 yards behind center", "RB directly behind QB"],
        strengths=["combines shotgun reads with I-formation run game"],
        weaknesses=["less common; defenders may key on RB"],
    ),
    "Spread": FormationSpec(
        name="Spread",
        side="offense",
        personnel={"QB": 1, "RB": 1, "WR": 4, "TE": 0, "OL": 5},
        key_alignments=["4 wide receivers split wide"],
        strengths=["forces defense to cover entire field", "creates favorable matchups"],
        weaknesses=["vulnerable to blitz", "limited run-blocking personnel"],
    ),
    "Single-Back": FormationSpec(
        name="Single-Back",
        side="offense",
        personnel={"QB": 1, "RB": 1, "WR": 3, "TE": 1, "OL": 5},
        key_alignments=["one RB aligned directly behind QB"],
        strengths=["versatile run and pass options", "good motion/shift flexibility"],
        weaknesses=["less power run game than I-formation"],
    ),
    "Wildcat": FormationSpec(
        name="Wildcat",
        side="offense",
        personnel={"RB": 1, "WR": 4, "TE": 1, "OL": 5},
        key_alignments=["direct snap to running back or non-QB skill player"],
        strengths=["element of surprise", "strong run-based misdirection"],
        weaknesses=["removes QB; limited passing threat"],
    ),
}

# ---------------------------------------------------------------------------
# Known defensive formations
# ---------------------------------------------------------------------------

DEFENSIVE_FORMATIONS: Dict[str, FormationSpec] = {
    "4-3": FormationSpec(
        name="4-3",
        side="defense",
        personnel={"DL": 4, "LB": 3, "CB": 2, "S": 2},
        key_alignments=["4 down linemen", "3 linebackers"],
        strengths=["solid against the run", "versatile linebacker coverage"],
        weaknesses=["can be exploited by 5-receiver sets"],
    ),
    "3-4": FormationSpec(
        name="3-4",
        side="defense",
        personnel={"DL": 3, "LB": 4, "CB": 2, "S": 2},
        key_alignments=["3 down linemen", "4 linebackers"],
        strengths=["disguises pass rush", "flexible blitz packages"],
        weaknesses=["requires versatile OLBs", "can be gapped by inside runs"],
    ),
    "Nickel": FormationSpec(
        name="Nickel",
        side="defense",
        personnel={"DL": 4, "LB": 2, "CB": 3, "S": 2},
        key_alignments=["5 defensive backs"],
        strengths=["strong pass coverage", "extra DB in slot"],
        weaknesses=["reduced run-stopping personnel"],
    ),
    "Dime": FormationSpec(
        name="Dime",
        side="defense",
        personnel={"DL": 4, "LB": 1, "CB": 4, "S": 2},
        key_alignments=["6 defensive backs"],
        strengths=["maximum pass coverage", "prevents big plays in air"],
        weaknesses=["very weak against the run", "vulnerable to RPOs"],
    ),
    "Cover-2": FormationSpec(
        name="Cover-2",
        side="defense",
        personnel={"DL": 4, "LB": 2, "CB": 2, "S": 2, "NB": 1},
        key_alignments=["two safeties split deep halves"],
        strengths=["eliminates big plays over top", "good against base runs"],
        weaknesses=["soft on intermediate routes", "seam routes attack middle"],
    ),
    "Cover-3": FormationSpec(
        name="Cover-3",
        side="defense",
        personnel={"DL": 4, "LB": 3, "CB": 2, "S": 2},
        key_alignments=["three deep zones covered by FS and both CBs"],
        strengths=["balanced run/pass support", "good zone discipline"],
        weaknesses=["four underneath zones can be flooded"],
    ),
}

ALL_FORMATIONS: Dict[str, FormationSpec] = {
    **OFFENSIVE_FORMATIONS,
    **DEFENSIVE_FORMATIONS,
}


# ---------------------------------------------------------------------------
# Play type catalogue
# ---------------------------------------------------------------------------

@dataclass
class PlayType:
    """Metadata for a football play type."""

    name: str
    category: str          # "run" | "pass" | "special"
    typical_down: List[int]
    description: str
    key_execution_points: List[str]


PLAY_TYPES: Dict[str, PlayType] = {
    # --- Run plays ---
    "Inside Zone": PlayType(
        name="Inside Zone",
        category="run",
        typical_down=[1, 2],
        description="RB reads blocking to attack gaps A or B behind zone-blocking OL.",
        key_execution_points=[
            "OL must reach-block playside defenders",
            "RB reads first down lineman movement",
            "Backside cut-off by OL is crucial",
        ],
    ),
    "Outside Zone": PlayType(
        name="Outside Zone",
        category="run",
        typical_down=[1, 2],
        description="RB attacks outside edge with OL zone-blocking to the play side.",
        key_execution_points=[
            "OL must seal edge defenders",
            "RB must press hole before bouncing outside",
            "WR crack blocks on safeties",
        ],
    ),
    "Power": PlayType(
        name="Power",
        category="run",
        typical_down=[1, 2],
        description="Gap scheme where a pulling guard leads through the hole.",
        key_execution_points=[
            "Backside guard pulls to kick out edge defender",
            "Fullback or TE seals playside linebacker",
            "RB follows the puller and hits the hole decisively",
        ],
    ),
    "Counter": PlayType(
        name="Counter",
        category="run",
        typical_down=[1, 2],
        description="Misdirection run with backside pull to counter overrun defenders.",
        key_execution_points=[
            "RB must sell the fake in the opposite direction first",
            "Two pullers create lane",
            "Timing is critical",
        ],
    ),
    # --- Pass plays ---
    "Curl-Flat": PlayType(
        name="Curl-Flat",
        category="pass",
        typical_down=[2, 3],
        description="Outside receiver runs curl while RB/TE runs flat route, stressing LB.",
        key_execution_points=[
            "QB reads flat defender – if he drops, throw curl; if he widens, throw flat",
            "Receiver must get depth (12-15 yds) on curl",
            "RB releases quickly to flat",
        ],
    ),
    "Four Verticals": PlayType(
        name="Four Verticals",
        category="pass",
        typical_down=[3],
        description="All four eligible receivers run vertical routes to stress coverage.",
        key_execution_points=[
            "Inside receivers must beat zone coverage at 10-12 yards",
            "QB reads safety to determine which seam is open",
            "Outside receivers must win vs press man",
        ],
    ),
    "Screen Pass": PlayType(
        name="Screen Pass",
        category="pass",
        typical_down=[2, 3],
        description="Short pass behind the line of scrimmage with OL lead blockers.",
        key_execution_points=[
            "OL must sell pass rush before releasing",
            "QB must sell downfield look before dumping off",
            "RB/WR must wait for blockers to set up",
        ],
    ),
    "Play Action": PlayType(
        name="Play Action",
        category="pass",
        typical_down=[1, 2],
        description="QB fakes handoff before throwing to exploit linebackers crashing run.",
        key_execution_points=[
            "Fake must be convincing – RB sells the handoff",
            "OL must sell run-blocking stance",
            "QB must hold fake long enough to freeze safeties",
        ],
    ),
}


# ---------------------------------------------------------------------------
# Helper utilities
# ---------------------------------------------------------------------------

def get_formation(name: str) -> FormationSpec | None:
    """Return a FormationSpec by name (case-insensitive)."""
    for key, spec in ALL_FORMATIONS.items():
        if key.lower() == name.lower():
            return spec
    return None


def get_play_type(name: str) -> PlayType | None:
    """Return a PlayType by name (case-insensitive)."""
    for key, pt in PLAY_TYPES.items():
        if key.lower() == name.lower():
            return pt
    return None


def list_formations(side: str | None = None) -> List[str]:
    """Return formation names, optionally filtered by side (offense/defense)."""
    if side is None:
        return list(ALL_FORMATIONS.keys())
    return [name for name, spec in ALL_FORMATIONS.items() if spec.side == side]


def list_play_types(category: str | None = None) -> List[str]:
    """Return play type names, optionally filtered by category (run/pass/special)."""
    if category is None:
        return list(PLAY_TYPES.keys())
    return [name for name, pt in PLAY_TYPES.items() if pt.category == category]
