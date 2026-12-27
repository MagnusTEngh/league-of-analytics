"""Home page: overview stats for a single player, selected by Riot ID (name#tag)."""

import pandas as pd
import plotly.express as px
import streamlit as st

from league_of_analytics.app.queries.players import player_games, selected_player

QUEUE_NAMES = {
    400: "Normal Draft",
    420: "Ranked Solo/Duo",
    430: "Normal Blind",
    440: "Ranked Flex",
    450: "ARAM",
    700: "Clash",
}
HIGHSCORES = {
    "Kills": "kills",
    "Deaths": "deaths",
    "Assists": "assists",
    "Wards placed": "wards_placed",
    "Dodged skillshots": "dodged_skillshots",
    "Missing pings": "missing_pings",
}


def sorted_patches(patches) -> list[str]:
    """Sort game version strings in ascending order."""
    return sorted(patches, key=lambda v: tuple(int(x) for x in v.split(".")))


def champion_pie(games: pd.DataFrame, share: float = 0.8):
    """Pie of the most played champions covering `share` of games, rest as Others."""
    counts = games["champion"].value_counts()  # sorted, most played first
    top = counts[counts.cumsum() <= counts.sum() * share]
    if top.empty:  # the most played champion alone covers more than `share`
        top = counts.head(1)
    others = counts.sum() - top.sum()
    if others:
        top = pd.concat([top, pd.Series({"Others": others})])
    fig = px.pie(names=top.index, values=top.values, hole=0.3)
    fig.update_traces(textposition="inside", textinfo="percent+label")
    return fig, counts.index[0]


st.title("Player overview", icon=":material/home:")

name, tag = selected_player()
games = player_games(name, tag)
if games.empty:
    st.warning(f"No games found for {name}#{tag}.")
    st.stop()

games = games.assign(
    queue=games["queue_id"].map(QUEUE_NAMES).fillna(games["queue_id"].astype(str))
)
queue = st.selectbox("Queue", ["All", *sorted(games["queue"].unique())])
if queue != "All":
    games = games[games["queue"] == queue]

left, right = st.columns(2)

with left:
    st.subheader("Games by queue", icon=":material/pie_chart:")
    per_queue = games.groupby("queue", as_index=False).agg(games=("game_id", "nunique"))
    top_queue = per_queue.sort_values("games").iloc[-1]["queue"]
    st.plotly_chart(
        px.pie(per_queue, values="games", names="queue"),
        theme=None,
        width="stretch",
        alt=f"Most games were played in {top_queue}.",
    )

with right:
    st.subheader("Highscores (best single game)", icon=":material/emoji_events:")
    best = games[list(HIGHSCORES.values())].max().fillna(0)
    items = list(HIGHSCORES.items())
    for row in (items[:3], items[3:]):
        for col, (label, key) in zip(st.columns(3), row):
            col.metric(label, int(best[key]), border=True)

left, right = st.columns(2)

with left:
    st.subheader("Winrate by queue and patch", icon=":material/trending_up:")
    per_patch = games.groupby(["queue", "patch"], as_index=False).agg(
        winrate=("win", "mean"), games=("game_id", "nunique")
    )
    fig = px.line(
        per_patch,
        x="patch",
        y="winrate",
        color="queue",
        hover_data=["games"],
        category_orders={"patch": sorted_patches(per_patch["patch"].unique())},
    )
    fig.update_yaxes(tickformat=".0%")
    st.plotly_chart(
        fig, theme=None, width="stretch", alt="Winrate per patch for each queue"
    )

with right:
    st.subheader("Champions played", icon=":material/sports_esports:")
    fig, top_champion = champion_pie(games)
    st.plotly_chart(
        fig, theme=None, width="stretch", alt=f"{top_champion} was played the most."
    )
