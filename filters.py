"""
filters.py — Data loading, cleaning, and filtering
Lahman Baseball Database Dashboard
EDA Project | Instructor: Ali Hassan Sherazi
"""
import pandas as pd
import numpy as np

DATA_DIR = "data/"


def load_data() -> dict:
    """Load and merge key tables, return cleaned dataframes."""

    # --- Core tables ---
    batting  = pd.read_csv(DATA_DIR + "batting.csv")
    pitching = pd.read_csv(DATA_DIR + "pitching.csv")
    player   = pd.read_csv(DATA_DIR + "player.csv")
    team     = pd.read_csv(DATA_DIR + "team.csv")
    salary   = pd.read_csv(DATA_DIR + "salary.csv")
    hof      = pd.read_csv(DATA_DIR + "hall_of_fame.csv")
    awards   = pd.read_csv(DATA_DIR + "player_award.csv")

    # --- Player full name ---
    player["full_name"] = player["name_first"].fillna("") + " " + player["name_last"].fillna("")
    player["full_name"] = player["full_name"].str.strip()
    player["debut_year"] = pd.to_datetime(player["debut"], errors="coerce").dt.year
    player["career_span"] = player["debut_year"].fillna(0).astype(int)

    # --- Batting: group by player+year, take primary stint ---
    bat = batting.copy()
    for col in ["ab","r","h","double","triple","hr","rbi","sb","bb","so"]:
        bat[col] = pd.to_numeric(bat[col], errors="coerce").fillna(0)
    bat["avg"] = (bat["h"] / bat["ab"].replace(0, np.nan)).round(3)
    bat = bat.merge(player[["player_id","full_name","bats","throws","weight","height",
                             "birth_country","debut_year"]], on="player_id", how="left")

    # --- Pitching ---
    pit = pitching.copy()
    for col in ["w","l","g","era","so","bb","h","er","ipouts"]:
        pit[col] = pd.to_numeric(pit[col], errors="coerce").fillna(0)
    pit["ip"] = (pit["ipouts"] / 3).round(1)
    pit = pit.merge(player[["player_id","full_name"]], on="player_id", how="left")

    # --- Team ---
    team["win_pct"] = (team["w"] / team["g"].replace(0, np.nan)).round(3)
    team["attendance"] = pd.to_numeric(team["attendance"], errors="coerce")
    for col in ["r","hr","era","so","w","l"]:
        team[col] = pd.to_numeric(team[col], errors="coerce")

    # --- Salary ---
    salary["salary"] = pd.to_numeric(salary["salary"], errors="coerce")
    sal_player = salary.merge(player[["player_id","full_name"]], on="player_id", how="left")

    # --- Hall of Fame (inducted only) ---
    hof_in = hof[hof["inducted"] == "Y"].copy()

    # --- Awards ---
    aw = awards.merge(player[["player_id","full_name"]], on="player_id", how="left")

    return {
        "batting": bat,
        "pitching": pit,
        "team": team,
        "salary": sal_player,
        "hof": hof_in,
        "awards": aw,
        "player": player
    }


def apply_filters(dfs: dict, year_range: tuple, leagues: list,
                  positions_filter: list, salary_range: tuple,
                  search_text: str) -> dict:
    """Apply sidebar filters to all dataframes simultaneously."""
    out = {}

    def yr(df, col="year"):
        if col in df.columns:
            df = df[(df[col] >= year_range[0]) & (df[col] <= year_range[1])]
        return df

    def lg(df):
        if leagues and "league_id" in df.columns:
            df = df[df["league_id"].isin(leagues)]
        return df

    def search(df, cols):
        if search_text.strip():
            kw = search_text.strip().lower()
            mask = pd.Series(False, index=df.index)
            for c in cols:
                if c in df.columns:
                    mask |= df[c].astype(str).str.lower().str.contains(kw, na=False)
            df = df[mask]
        return df

    # batting
    b = yr(lg(dfs["batting"]))
    b = search(b, ["full_name","team_id"])
    out["batting"] = b

    # pitching
    p = yr(lg(dfs["pitching"]))
    p = search(p, ["full_name","team_id"])
    out["pitching"] = p

    # team
    t = yr(lg(dfs["team"]))
    t = search(t, ["name","team_id"])
    out["team"] = t

    # salary
    s = yr(dfs["salary"])
    s = s[(s["salary"] >= salary_range[0]) & (s["salary"] <= salary_range[1])]
    s = search(s, ["full_name","team_id"])
    out["salary"] = s

    # hof & awards pass-through (less year-sensitive)
    out["hof"]    = dfs["hof"]
    out["awards"] = yr(dfs["awards"])
    out["player"] = dfs["player"]

    return out


def get_kpis(dfs: dict) -> dict:
    bat   = dfs["batting"]
    team  = dfs["team"]
    sal   = dfs["salary"]
    hof   = dfs["hof"]
    if bat.empty:
        return dict(players="—", avg_hr="—", top_team="—", avg_sal="—", hof_count="—", seasons="—")
    top_team = team.groupby("name")["w"].sum().idxmax() if not team.empty else "—"
    return {
        "players":  f"{bat['player_id'].nunique():,}",
        "avg_hr":   f"{bat['hr'].mean():.1f}",
        "top_team": top_team,
        "avg_sal":  f"${sal['salary'].mean()/1e6:.2f}M" if not sal.empty else "—",
        "hof_count": f"{len(hof):,}",
        "seasons":  f"{int(bat['year'].min())}–{int(bat['year'].max())}" if "year" in bat.columns else "—"
    }
