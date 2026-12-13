from pathlib import Path

from mcp.server import MCPServer
from player_reader import PlayerReader
from query_builder import QueryBuilder
from statistics import Statistics

URL = "https://studies.cs.helsinki.fi/nhlstats/2024-25/players.txt"
LOG_FILE = Path(__file__).parent.parent / "mcp.log"

stats = Statistics(PlayerReader(URL))

mcp = MCPServer("NHL-tilastot")


def log(message: str):
    # stdout on varattu MCP-viestittelyyn, joten loki kirjoitetaan tiedostoon
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        print(message, file=f)


@mcp.tool()
def top_scorers(how_many: int) -> list[str]:
    """Return the players with the most points in the NHL 2024-25 season."""
    log(f"top_scorers(how_many={how_many!r})")
    return [str(player) for player in stats.top_scorers(how_many)]


@mcp.tool()
def team_players(team: str) -> list[str]:
    """Return all players of one NHL team in the 2024-25 season.

    team is the three-letter team abbreviation in capital letters,
    e.g. "NYR", "EDM", "PHI" or "TOR". Each result line has the form
    "name team goals + assists = points".
    """
    log(f"team_players(team={team!r})")
    return [str(player) for player in stats.team(team)]


@mcp.tool()
def query_players(
    team: str | None = None,
    min_goals: int | None = None,
    max_goals: int | None = None,
    min_assists: int | None = None,
    min_points: int | None = None,
) -> list[str]:
    """Return the NHL 2024-25 players that match ALL the given conditions.

    Every parameter is optional; leave out the ones you do not need.
    - team: three-letter team abbreviation in capital letters, e.g. "NYR"
    - min_goals: player has at least this many goals (>=)
    - max_goals: player has fewer goals than this (<), so max_goals=20
      means 0-19 goals
    - min_assists: player has at least this many assists (>=)
    - min_points: player has at least this many points (goals + assists, >=)

    Example: team="NYR", min_goals=10, max_goals=20 returns NYR players
    with 10-19 goals. With no parameters all players are returned.
    """
    log(
        f"query_players(team={team!r}, min_goals={min_goals!r}, "
        f"max_goals={max_goals!r}, min_assists={min_assists!r}, "
        f"min_points={min_points!r})"
    )

    query = QueryBuilder()

    if team is not None:
        query = query.plays_in(team)
    if min_goals is not None:
        query = query.has_at_least(min_goals, "goals")
    if max_goals is not None:
        query = query.has_fewer_than(max_goals, "goals")
    if min_assists is not None:
        query = query.has_at_least(min_assists, "assists")
    if min_points is not None:
        query = query.has_at_least(min_points, "points")

    return [str(player) for player in stats.matches(query.build())]


if __name__ == "__main__":
    mcp.run()
