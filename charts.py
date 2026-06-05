"""
charts.py — All 10 required charts + bonus
Lahman Baseball Database | Matplotlib + Seaborn
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import pandas as pd
import numpy as np

# ── Theme ──────────────────────────────────────────────────────────────────────
BG      = "#0A1628"
PANEL   = "#112240"
BORDER  = "#1E3A5F"
TEXT    = "#CDD6F4"
GOLD    = "#F5A623"
BLUE    = "#4FC3F7"
GREEN   = "#43E97B"
RED     = "#FF6B6B"
PURPLE  = "#BB86FC"
TEAL    = "#26C6DA"
PAL     = [GOLD, BLUE, GREEN, RED, PURPLE, TEAL, "#FFD166", "#06D6A0", "#EF476F", "#8ECAE6"]

def _fig(w=10, h=4.5):
    fig, ax = plt.subplots(figsize=(w, h))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(PANEL)
    ax.tick_params(colors=TEXT, labelsize=8)
    ax.xaxis.label.set_color(TEXT); ax.yaxis.label.set_color(TEXT)
    for sp in ax.spines.values(): sp.set_edgecolor(BORDER)
    return fig, ax

def _title(ax, t):
    ax.set_title(t, color=TEXT, fontsize=11, pad=10, fontweight="bold")

def _style(ax):
    ax.set_facecolor(PANEL)
    ax.tick_params(colors=TEXT, labelsize=8)
    ax.xaxis.label.set_color(TEXT); ax.yaxis.label.set_color(TEXT)
    ax.title.set_color(TEXT)
    for sp in ax.spines.values(): sp.set_edgecolor(BORDER)


# 1. LINE CHART — avg HR per year across MLB
def line_chart(dfs):
    bat = dfs["batting"].dropna(subset=["year","hr"])
    yr  = bat.groupby("year")[["hr","rbi","sb"]].mean().reset_index()
    fig, ax = _fig(11, 4)
    ax.plot(yr["year"], yr["hr"],  color=GOLD,  lw=1.8, label="Avg HR/player")
    ax.plot(yr["year"], yr["rbi"], color=BLUE,  lw=1.5, linestyle="--", label="Avg RBI/player")
    ax.plot(yr["year"], yr["sb"],  color=GREEN, lw=1.2, linestyle=":",  label="Avg SB/player")
    ax.fill_between(yr["year"], yr["hr"], alpha=0.1, color=GOLD)
    _title(ax, "MLB Batting Averages Over Time: HR, RBI, SB per Player per Year")
    ax.set_xlabel("Year"); ax.set_ylabel("Average per Player")
    ax.legend(facecolor=PANEL, labelcolor=TEXT, fontsize=8)
    fig.tight_layout(); return fig


# 2. BAR CHART — top 10 teams by total wins
def bar_chart(dfs):
    team = dfs["team"].dropna(subset=["w","name"])
    top  = team.groupby("name")["w"].sum().nlargest(10).reset_index()
    fig, ax = _fig(10, 5)
    bars = ax.barh(top["name"][::-1], top["w"][::-1],
                   color=PAL[:10], edgecolor=BG, linewidth=0.4)
    ax.bar_label(bars, fmt="%,.0f", color=TEXT, fontsize=7, padding=3)
    _title(ax, "Top 10 MLB Teams by Total Wins (All-Time)")
    ax.set_xlabel("Total Wins"); ax.set_ylabel("Team")
    fig.tight_layout(); return fig


# 3. AREA CHART — total HR per year (league-wide)
def area_chart(dfs):
    bat = dfs["batting"].dropna(subset=["year"])
    yr  = bat.groupby("year")["hr"].sum().reset_index()
    fig, ax = _fig(11, 4)
    ax.fill_between(yr["year"], yr["hr"], alpha=0.45, color=RED, label="Total HRs")
    ax.plot(yr["year"], yr["hr"], color=RED, lw=1.5)
    _title(ax, "Area Chart: Total MLB Home Runs per Year (League-Wide)")
    ax.set_xlabel("Year"); ax.set_ylabel("Total Home Runs")
    ax.legend(facecolor=PANEL, labelcolor=TEXT, fontsize=8)
    fig.tight_layout(); return fig


# 4. HISTOGRAM — batting average distribution
def histogram(dfs):
    bat = dfs["batting"].copy()
    bat = bat[bat["ab"] >= 50]  # min at-bats for meaningful avg
    avgs = bat["avg"].dropna()
    fig, ax = _fig(9, 4)
    ax.hist(avgs, bins=40, color=TEAL, edgecolor=BG, alpha=0.85)
    ax.axvline(avgs.mean(), color=GOLD, lw=1.8, linestyle="--",
               label=f"Mean: {avgs.mean():.3f}")
    ax.axvline(avgs.median(), color=GREEN, lw=1.2, linestyle=":",
               label=f"Median: {avgs.median():.3f}")
    _title(ax, "Histogram: Batting Average Distribution (min 50 AB)")
    ax.set_xlabel("Batting Average"); ax.set_ylabel("Frequency")
    ax.legend(facecolor=PANEL, labelcolor=TEXT, fontsize=8)
    fig.tight_layout(); return fig


# 5. SCATTER PLOT — team wins vs attendance
def scatter_plot(dfs):
    team = dfs["team"].dropna(subset=["w","attendance"])
    team = team[team["attendance"] > 0]
    fig, ax = _fig(9, 5)
    sc = ax.scatter(team["w"], team["attendance"]/1e6,
                    c=team["year"], cmap="plasma", alpha=0.5, s=15, edgecolors="none")
    cb = fig.colorbar(sc, ax=ax)
    cb.ax.tick_params(colors=TEXT, labelsize=7)
    cb.set_label("Year", color=TEXT, fontsize=8)
    _title(ax, "Scatter: Team Wins vs Attendance (colored by Year)")
    ax.set_xlabel("Wins"); ax.set_ylabel("Attendance (Millions)")
    fig.tight_layout(); return fig


# 6. BOX PLOT — salary distribution by decade
def box_plot(dfs):
    sal = dfs["salary"].dropna(subset=["salary","year"])
    sal["decade"] = (sal["year"] // 10 * 10).astype(str) + "s"
    fig, ax = _fig(10, 5)
    order = sorted(sal["decade"].unique())
    sns.boxplot(data=sal, x="decade", y="salary", order=order,
                hue="decade", palette=PAL[:len(order)], legend=False,
                ax=ax, linewidth=0.8, fliersize=2)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f"${x/1e6:.0f}M"))
    _title(ax, "Box Plot: Player Salary Distribution by Decade")
    ax.set_xlabel("Decade"); ax.set_ylabel("Salary")
    _style(ax); fig.tight_layout(); return fig


# 7. HEATMAP — correlation matrix of batting stats
def heatmap(dfs):
    bat = dfs["batting"][["ab","r","h","double","triple","hr","rbi","sb","bb","so","avg"]].copy()
    bat = bat[bat["ab"] >= 30].dropna()
    corr = bat.corr().round(2)
    fig, ax = plt.subplots(figsize=(10, 7))
    fig.patch.set_facecolor(BG)
    sns.heatmap(corr, ax=ax, annot=True, fmt=".2f", cmap="coolwarm",
                linewidths=0.4, linecolor=BG,
                annot_kws={"size":7}, cbar_kws={"shrink":0.8})
    _title(ax, "Heatmap: Correlation Matrix of Batting Statistics")
    ax.tick_params(colors=TEXT, labelsize=8)
    ax.collections[0].colorbar.ax.tick_params(colors=TEXT, labelsize=7)
    fig.tight_layout(); return fig


# 8. PIE CHART — Hall of Fame inductees by category/position
def pie_chart(dfs):
    hof = dfs["hof"].copy()
    counts = hof["category"].value_counts()
    fig, ax = plt.subplots(figsize=(8, 4.5))
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    wedges, texts, autos = ax.pie(counts, labels=counts.index, autopct="%1.1f%%",
                                   colors=PAL[:len(counts)], startangle=140,
                                   wedgeprops=dict(edgecolor=BG, linewidth=1.2))
    for t in texts + autos: t.set_color(TEXT); t.set_fontsize(8)
    _title(ax, "Pie Chart: Hall of Fame Inductees by Category")
    fig.tight_layout(); return fig


# 9. COUNT PLOT — player awards frequency (top award types)
def count_plot(dfs):
    aw = dfs["awards"].copy()
    top_awards = aw["award_id"].value_counts().head(10).index
    aw = aw[aw["award_id"].isin(top_awards)]
    fig, ax = _fig(11, 5)
    order = aw["award_id"].value_counts().index.tolist()
    pal = sns.color_palette("cool", n_colors=len(order))
    sns.countplot(data=aw, x="award_id", order=order,
                  hue="award_id", palette=pal, legend=False,
                  ax=ax, edgecolor=BG, linewidth=0.4)
    for p in ax.patches:
        ax.annotate(f"{int(p.get_height()):,}",
                    (p.get_x()+p.get_width()/2, p.get_height()),
                    ha="center", va="bottom", color=TEXT, fontsize=7)
    _title(ax, "Count Plot: Top 10 MLB Player Awards (Total Times Given)")
    ax.set_xlabel("Award"); ax.set_ylabel("Count")
    ax.tick_params(axis="x", labelsize=7, rotation=25)
    _style(ax); fig.tight_layout(); return fig


# 10. VIOLIN PLOT — ERA distribution by league
def violin_plot(dfs):
    pit = dfs["pitching"].copy()
    pit = pit[(pit["era"] > 0) & (pit["era"] < 10) & (pit["ip"] >= 20)]
    pit = pit[pit["league_id"].isin(["AL","NL"])]
    fig, ax = _fig(9, 5)
    sns.violinplot(data=pit, x="league_id", y="era",
                   hue="league_id", palette={"AL": BLUE, "NL": GOLD},
                   legend=False, ax=ax, linewidth=0.8, inner="quartile")
    _title(ax, "Violin Plot: ERA Distribution — AL vs NL (min 20 IP)")
    ax.set_xlabel("League"); ax.set_ylabel("ERA")
    _style(ax); fig.tight_layout(); return fig


# BONUS — Salary growth over years with trend line
def bonus_salary_trend(dfs):
    sal = dfs["salary"].dropna(subset=["year","salary"])
    yr  = sal.groupby("year")["salary"].agg(["mean","median"]).reset_index()
    fig, ax = _fig(10, 4)
    ax.plot(yr["year"], yr["mean"]/1e6,   color=GOLD,  lw=2, label="Mean Salary")
    ax.plot(yr["year"], yr["median"]/1e6, color=GREEN, lw=1.5, linestyle="--", label="Median Salary")
    ax.fill_between(yr["year"], yr["mean"]/1e6, yr["median"]/1e6, alpha=0.15, color=GOLD)
    _title(ax, "Bonus: MLB Player Salary Growth — Mean vs Median (1985–2015)")
    ax.set_xlabel("Year"); ax.set_ylabel("Salary (Millions $)")
    ax.legend(facecolor=PANEL, labelcolor=TEXT, fontsize=8)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f"${x:.1f}M"))
    fig.tight_layout(); return fig
