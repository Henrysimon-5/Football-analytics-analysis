# Football Analytics – Huddle Film Analyzer

A Python tool that analyzes football huddle film data and delivers **position-specific, actionable coaching feedback** to help players improve their game.

---

## Features

| Feature | Description |
|---|---|
| **Film analysis** | Loads structured film-session data (JSON) and computes per-player performance scores |
| **Position-aware feedback** | Generates strengths, improvement areas, and coaching cues tailored to each position (QB, WR, OL, DB, …) |
| **Drill recommendations** | Suggests specific practice drills to address every identified weakness |
| **Team summary** | Reports team-level statistics (yards per play, completion %, explosive plays, …) |
| **Formation catalogue** | Documents all major offensive and defensive formations with strengths/weaknesses |
| **Play-type catalogue** | Covers common run and pass concepts with key execution points |

---

## Project Layout

```
Football-analytics-analysis/
├── main.py                        # CLI entry point
├── requirements.txt
├── src/
│   ├── film_analyzer.py           # Core analysis engine
│   ├── player_feedback.py         # Feedback & drill generator
│   └── formations.py              # Formation & play-type catalogue
├── tests/
│   ├── test_film_analyzer.py
│   ├── test_player_feedback.py
│   └── test_formations.py
└── data/
    └── sample_films/
        └── sample_session.json    # Ready-to-use example film session
```

---

## Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Analyze a film session

```bash
python main.py analyze data/sample_films/sample_session.json
```

Get feedback for a single player:

```bash
python main.py analyze data/sample_films/sample_session.json --player WR1
```

Example output:
```
============================================================
PLAYER FEEDBACK REPORT
Player: WR1  |  Position: WR
Overall Grade: D  (51.9/100)
============================================================

SUMMARY
-------
WR1 (WR) earned a D (51.9/100) with 67% assignment completion across 3 snaps.

AREAS FOR IMPROVEMENT
---------------------
  1. Work on route precision – defenders are reacting to early breaks and body lean.
  2. Improve off-the-line release against press coverage – getting rerouted too easily.

RECOMMENDED DRILLS
------------------
  • Cone Route Drill (Route precision)
    Place cones at route break points (5, 10, 15 yards). Run each route 10x...
    Frequency: Daily | Duration: 20 minutes
```

### 3. View team statistics

```bash
python main.py summary data/sample_films/sample_session.json
```

### 4. Browse supported formations and plays

```bash
python main.py formations offense
python main.py formations defense
python main.py plays run
python main.py plays pass
```

---

## Film Session JSON Format

Provide a JSON file describing one film session.  Each play lists the
`player_snaps` captured from the footage.  All metric fields default to `null`
when not applicable for a position.

```json
{
  "session_id": "SESS-2024-WEEK7",
  "team": "Riverside Rams",
  "opponent": "Lakeside Lions",
  "date": "2024-10-12",
  "plays": [
    {
      "play_id": "P001",
      "down": 1,
      "distance": 10,
      "field_position": 25,
      "formation": "Shotgun",
      "play_type": "Inside Zone",
      "gain": 6,
      "result": "run",
      "player_snaps": [
        {
          "player_id": "WR1",
          "play_id": "P001",
          "position": "WR",
          "alignment_error_yards": 0.5,
          "route_precision": 5.5,
          "release_vs_press": 5.0,
          "assignment_completed": true,
          "penalty_committed": false,
          "turnover_caused": false,
          "explosive_play": false,
          "observations": ["late off ball"]
        }
      ]
    }
  ]
}
```

### Snap metrics reference

| Metric | Positions | Scale | Notes |
|---|---|---|---|
| `alignment_error_yards` | All | yards (0+) | Pre-snap misalignment |
| `route_precision` | WR, TE, RB | 0–10 | Sharpness of route breaks |
| `release_vs_press` | WR, TE | 0–10 | Off-the-line release vs press |
| `block_engagement` | OL, TE, FB, RB | 0–10 | Initial contact quality |
| `block_duration_sec` | OL, TE, FB | seconds | Seconds block was sustained |
| `pass_rush_effort` | DL, LB | 0–10 | Effort & technique on pass rush |
| `coverage_leverage` | CB, S, LB | 0–10 | Proper coverage position |
| `tackling_technique` | Defense | 0–10 | Form tackling quality |
| `throw_accuracy` | QB | 0–10 | Ball placement accuracy |
| `footwork_score` | QB | 0–10 | Drop & platform consistency |
| `decision_speed_sec` | QB | seconds | Time from snap to throw decision |

### Observation tags

Free-form strings added to a snap that the analyzer maps to coaching cues:

`"late off ball"`, `"false step"`, `"high pad level"`, `"overrunning routes"`,
`"eyes in backfield"`, `"grabbing"`, `"losing gap integrity"`,
`"telegraphing routes"`, `"short setting"`, `"slow to react"`

---

## Running Tests

```bash
pytest tests/ -v
```

75 unit tests cover the analyzer, feedback generator, and formation catalogue.

---

## Using the Library Directly

```python
from src.film_analyzer import load_film_session, analyze_session
from src.player_feedback import generate_team_feedback, format_feedback_report

session = load_film_session("data/sample_films/sample_session.json")
analyses = analyze_session(session)
reports  = generate_team_feedback(analyses)

for player_id, report in reports.items():
    print(format_feedback_report(report))
```

---

## Grading Scale

| Score | Grade |
|---|---|
| 90–100 | A+ |
| 85–89 | A |
| 80–84 | A- |
| 77–79 | B+ |
| 73–76 | B |
| 70–72 | B- |
| 67–69 | C+ |
| 63–66 | C |
| 60–62 | C- |
| 50–59 | D |
| 0–49 | F |