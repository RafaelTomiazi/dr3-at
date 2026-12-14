from statsbombpy import sb
import warnings

# a statsbombpy avisa toda vez que usamos os dados abertos, então escondo o aviso
warnings.filterwarnings("ignore", message=".*credentials.*")


def carregar_partida(match_id):
    """Devolve os eventos brutos de uma partida da StatsBomb (DataFrame)."""
    eventos = sb.events(match_id=match_id)
    return eventos


def listar_competicoes():
    """Lista as competições disponíveis nos dados abertos."""
    comps = sb.competitions()
    return comps[["competition_id", "season_id", "competition_name", "season_name"]]


def listar_partidas(competition_id, season_id):
    """Lista as partidas de uma competição em uma temporada."""
    partidas = sb.matches(competition_id=competition_id, season_id=season_id)
    colunas = ["match_id", "match_date", "home_team", "away_team", "home_score", "away_score"]
    return partidas[colunas].sort_values("match_date")


if __name__ == "__main__":
    eventos = carregar_partida(3869685)
    print("Eventos na final da Copa 2022:", len(eventos))
    print(eventos["type"].value_counts().head(10))
