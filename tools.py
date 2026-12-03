"""ხელსაწყოები (tools) ბასკეტბოლის აგენტისთვის."""
import csv
from pathlib import Path

from smolagents import tool

DATA_FILE = Path(__file__).parent / "data" / "games.csv"

# სვეტები, რომელზეც საშუალოს დათვლა აზრიანია
STATS = [
    "minutes", "points", "rebounds", "assists", "steals", "blocks",
    "turnovers", "fouls", "fgm", "fga", "tpm", "tpa", "ftm", "fta",
]


def _load_games() -> list[dict]:
    """კითხულობს games.csv-ს და აბრუნებს თამაშების სიას თარიღის მიხედვით დალაგებულს."""
    with open(DATA_FILE, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    rows.sort(key=lambda r: r["date"])
    return rows


@tool
def get_stat_average(stat: str, last_n_games: int) -> str:
    """Returns the average, total and number of games for one stat from the player's game log (box scores).

    Args:
        stat: The stat to compute. One of: minutes, points, rebounds, assists, steals, blocks, turnovers, fouls, fgm, fga, tpm, tpa, ftm, fta.
        last_n_games: How many of the most recent games to include. Use 0 to include all games.
    """
    stat = stat.strip().lower()
    if stat not in STATS:
        return f"ERROR: unknown stat '{stat}'. Valid stats: {', '.join(STATS)}."
    try:
        n = int(last_n_games)
    except (TypeError, ValueError):
        return "ERROR: last_n_games must be an integer (0 = all games)."
    if n < 0:
        return "ERROR: last_n_games cannot be negative."

    try:
        games = _load_games()
    except FileNotFoundError:
        return f"ERROR: game log file not found at {DATA_FILE}."
    if not games:
        return "ERROR: the game log is empty."

    if n > 0:
        games = games[-n:]

    values = [float(g[stat]) for g in games]
    total = sum(values)
    avg = total / len(values)
    return (
        f"stat={stat}; games={len(values)} "
        f"(from {games[0]['date']} to {games[-1]['date']}); "
        f"total={total:g}; average={avg:.2f}"
    )


# დამატებითი მაჩვენებლები (ეტაპი 2)
METRICS = [
    "ts_pct", "efg_pct", "fg_pct", "three_pct", "ft_pct",
    "points_per36", "rebounds_per36", "assists_per36", "steals_per36", "blocks_per36",
]


@tool
def get_advanced_stat(metric: str, last_n_games: int) -> str:
    """Calculates an advanced basketball metric (shooting percentage or per-36-minute rate) from the player's game log.

    Args:
        metric: The metric to calculate. One of: ts_pct (true shooting %), efg_pct (effective field goal %), fg_pct (field goal %), three_pct (3-point %), ft_pct (free throw %), points_per36, rebounds_per36, assists_per36, steals_per36, blocks_per36.
        last_n_games: How many of the most recent games to include. Use 0 to include all games.

    Returns:
        A text line with the metric name, number of games and the calculated value (percent or per-36 rate), or an ERROR message if the metric is unknown or cannot be calculated.
    """
    metric = metric.strip().lower()
    if metric not in METRICS:
        return f"ERROR: unknown metric '{metric}'. Valid metrics: {', '.join(METRICS)}."
    try:
        n = int(last_n_games)
    except (TypeError, ValueError):
        return "ERROR: last_n_games must be an integer (0 = all games)."
    if n < 0:
        return "ERROR: last_n_games cannot be negative."

    try:
        games = _load_games()
    except FileNotFoundError:
        return f"ERROR: game log file not found at {DATA_FILE}."
    if not games:
        return "ERROR: the game log is empty."
    if n > 0:
        games = games[-n:]

    # ჯამებით ვითვლით (არა თამაშების პროცენტების საშუალოთი) — ასე ზუსტია
    def total(col: str) -> float:
        return sum(float(g[col]) for g in games)

    pts, mins = total("points"), total("minutes")
    fgm, fga = total("fgm"), total("fga")
    tpm, tpa = total("tpm"), total("tpa")
    ftm, fta = total("ftm"), total("fta")

    if metric.endswith("_per36"):
        if mins == 0:
            return "ERROR: no minutes played in the selected games."
        column = metric.replace("_per36", "")
        value = total(column) / mins * 36
        unit = "per 36 minutes"
    else:
        if metric == "ts_pct":
            denom, value_raw = 2 * (fga + 0.44 * fta), pts
        elif metric == "efg_pct":
            denom, value_raw = fga, fgm + 0.5 * tpm
        elif metric == "fg_pct":
            denom, value_raw = fga, fgm
        elif metric == "three_pct":
            denom, value_raw = tpa, tpm
        else:  # ft_pct
            denom, value_raw = fta, ftm
        if denom == 0:
            return f"ERROR: no attempts in the selected games, cannot calculate {metric}."
        value = value_raw / denom * 100
        unit = "%"

    return (
        f"metric={metric}; games={len(games)} "
        f"(from {games[0]['date']} to {games[-1]['date']}); "
        f"value={value:.1f} {unit}"
    )
