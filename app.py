"""
Lichess Analytics
Interactive Dash dashboard that answers six research questions about how chess players
on Lichess.org play and improve. The charts were produced by the team's analysis notebooks
and are stored as Plotly JSON in data/.

Run:  pip install -r requirements.txt  &&  python app.py   ->  http://localhost:8050
"""
from pathlib import Path

import plotly.io as pio
from dash import Dash, Input, Output, dcc, html

DATA = Path(__file__).parent / "data"

# ---------------------------------------------------------------- figure styling
WON, LOST = "#5b8a2e", "#c4553a"
PALETTE = ["#2f5d8a", "#5b8a2e", "#d39b2a", "#c4553a", "#7a5ca8", "#3a8f8a", "#8c6b4f", "#58606d"]
FONT = "Inter, -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"


def load(name: str, height: int = 460):
    """Load a stored Plotly figure and give it the dashboard's look."""
    fig = pio.from_json((DATA / name).read_text(encoding="utf-8"), skip_invalid=True)
    for i, tr in enumerate(fig.data):
        n = (getattr(tr, "name", "") or "").lower()
        colour = WON if n == "won" else LOST if n == "lost" else None
        if tr.type in ("violin", "bar") and colour:
            tr.marker.color = colour
            if tr.type == "violin":
                tr.line.color = colour
                tr.fillcolor = colour
                tr.opacity = 0.55
        if tr.type == "heatmap":
            tr.colorscale = [[0, "#f3efe2"], [0.35, "#b9cf8f"], [0.7, "#5b8a2e"], [1, "#24401a"]]
        if tr.type == "scatter" and tr.mode == "markers":
            tr.marker.size = 11
            tr.marker.line = dict(width=1, color="#fffdf8")
    fig.update_layout(
        template="plotly_white",
        font=dict(family=FONT, size=13, color="#2b2a27"),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        colorway=PALETTE,
        height=height,
        margin=dict(l=56, r=24, t=56 if fig.layout.title.text else 24, b=56),
        legend=dict(bgcolor="rgba(255,255,255,.7)", bordercolor="#e4dfd3", borderwidth=1),
        hoverlabel=dict(font_family=FONT),
    )
    fig.update_xaxes(gridcolor="#ebe6da", zerolinecolor="#d8d2c4", linecolor="#d8d2c4")
    fig.update_yaxes(gridcolor="#ebe6da", zerolinecolor="#d8d2c4", linecolor="#d8d2c4")
    return fig


CFG = {"displaylogo": False, "modeBarButtonsToRemove": ["lasso2d", "select2d", "autoScale2d"]}

# ---------------------------------------------------------------- content
TOPICS = [
    {
        "slug": "verteilung", "nav": "Distributions", "icon": "♙",
        "title": "Who plays on Lichess?",
        "lead": "Before answering strategy questions, we looked at the population: how ratings and activity are spread.",
        "charts": [
            ("How is the rating distributed on Lichess.org?", "rating_distribution.json",
             "Ratings follow a normal distribution, as the Elo system predicts."),
            ("How many games have the players played?", "games_distribution.json",
             "Free accounts are often abandoned after a few games, giving an exponential decay. "
             "Accounts with too few games were excluded from the further analysis."),
        ],
    },
    {
        "slug": "korrelation", "nav": "Rating & training", "icon": "♘",
        "title": "Does practice relate to rating?",
        "lead": "Games played, puzzles solved and puzzle rating, each compared with the rapid rating.",
        "charts": [
            ("How many games have players of different ratings played?", "number_of_games.json",
             "Activity rises up to about 1900 and falls afterwards. Strong players may struggle to find "
             "opponents, or train outside Lichess."),
            ("How many puzzles have players of different ratings solved?", "number_of_puzzles.json",
             "A similar curve: puzzle activity peaks around a rating of 2040."),
            ("How high is the puzzle rating at each playing strength?", "puzzle_rating.json",
             "Strong correlation. Players who are good at chess are almost always good at puzzles too."),
        ],
    },
    {
        "slug": "verlauf", "nav": "Rating history", "icon": "♗",
        "title": "Who keeps improving?",
        "lead": "The average rating of each rank over the lifetime of an account.",
        "charts": [
            ("How did the average rating of each rank develop over time?", "rating_history_ranks.json",
             "Only top players improve consistently. Mid-rated players plateau after about three years, "
             "lower-rated players rise for three years and then slowly decline."),
            ("How are the ranks distributed on Lichess.org?", "rank_distribution.json", None),
        ],
    },
    {
        "slug": "rochade", "nav": "Castling & rooks", "icon": "♖",
        "title": "Does early castling win games?",
        "lead": "Move number of castling and of rook activation, split by won and lost games.",
        "charts": [
            ("Does castling early help to win a match?", "1_a_castling_early_VIOLIN.json",
             "Won and lost games castle at almost the same moves. Castling early alone does not decide the game."),
            ("Do games with early rook activation end in a win?", "2_a_rook_act_early_VIOLIN.json",
             "The same picture for rooks: the move of activation hardly differs between wins and losses."),
            ("Which side of castling leads to a win?", "3_a_castle_which_side_BAR.json",
             "Most players castle short. Win rates barely differ, with slightly more losses when players never castle."),
        ],
    },
    {
        "slug": "laeufer-springer", "nav": "Bishops vs knights", "icon": "♞",
        "title": "Bishops or knights in the endgame?",
        "lead": "Which minor pieces are still on the board when the game is decided.",
        "charts": [
            ("Does having bishops or knights in the endgame lead to a win?", "4_a_bishop_vs_knight_BAR.json",
             "Having minor pieces helps in any combination. There is no evidence that one piece is clearly better."),
            ("The same comparison in more detail", "4_b_bishop_vs_knight_BAR.json", None),
        ],
    },
    {
        "slug": "eroeffnungen", "nav": "Openings", "icon": "♛",
        "title": "Which openings do different players choose?",
        "lead": "Opening families (ECO groups) by game mode and by rating class.",
        "charts": [
            ("Which openings do blitz and rapid players prefer?", "5_a_opening_game_mode_MULT_PIE.json",
             "Blitz and rapid players prefer different openings. Strong players use more Indian defences than amateurs."),
            ("Which openings are played at each rating level?", "6_a_opening_elo_HEATMAP.json", None),
            ("Opening share by rating, as a trend", "6_b_opening_elo_SCATTER_CAT.json",
             "Players above 2000 clearly favour semi-open games and Indian defences."),
        ],
    },
]
BY_SLUG = {t["slug"]: t for t in TOPICS}
KPIS = [("≈ 32,000", "high-rated rapid games"), ("≈ 122,000", "amateur rapid games"),
        ("≈ 700,000", "high-rated blitz games"), ("15", "interactive charts")]

# ---------------------------------------------------------------- layout
app = Dash(__name__, title="Lichess Analytics", suppress_callback_exceptions=True)
server = app.server


def nav(active):
    items = [dcc.Link("Overview", href="/", className="pill" + (" on" if active == "" else ""))]
    for t in TOPICS:
        items.append(dcc.Link([html.Span(t["icon"], className="pi"), t["nav"]], href="/" + t["slug"],
                              className="pill" + (" on" if active == t["slug"] else "")))
    return html.Nav(items, className="pills")


def home():
    cards = [
        dcc.Link([
            html.Div(t["icon"], className="tc-icon"),
            html.Div(f"{i + 1:02d} · {t['nav']}", className="tc-k"),
            html.H3(t["title"]),
            html.P(next(c[2] for c in t["charts"] if c[2])),
            html.Span(f"{len(t['charts'])} charts →", className="tc-more"),
        ], href="/" + t["slug"], className="tcard")
        for i, t in enumerate(TOPICS)
    ]
    return html.Div([
        html.Section([
            html.Div([
                html.Div("Data science · Team project · 2023", className="eyebrow"),
                html.H1(["What separates players who ", html.Em("improve"), " from those who don’t?"]),
                html.P("We analysed games from Lichess.org, the free online chess platform, focusing on rapid chess "
                       "(10 minutes per player). Six questions about rating, training and strategy, answered with data."),
            ], className="hero-text"),
            html.Img(src="/assets/schachbrett.png", alt="", className="hero-img"),
        ], className="hero"),
        html.Div([html.Div([html.B(v), html.Span(l)], className="kpi") for v, l in KPIS], className="kpis"),
        html.H2("Six questions", className="sec"),
        html.Div(cards, className="tgrid"),
    ])


def topic(t):
    idx = TOPICS.index(t)
    blocks = []
    for n, (q, f, finding) in enumerate(t["charts"], 1):
        blocks.append(html.Article([
            html.Div(f"Chart {n} of {len(t['charts'])}", className="ck"),
            html.H3(q),
            dcc.Graph(figure=load(f, 520 if "PIE" in f else 460), config=CFG, className="graph"),
            html.Div([html.B("Finding"), html.P(finding)], className="finding") if finding else None,
        ], className="card"))
    prev_t = TOPICS[idx - 1] if idx > 0 else None
    next_t = TOPICS[idx + 1] if idx < len(TOPICS) - 1 else None
    return html.Div([
        html.Header([
            html.Div(f"{idx + 1:02d} / {len(TOPICS):02d} · {t['nav']}", className="eyebrow"),
            html.H1(t["title"]),
            html.P(t["lead"]),
        ], className="thead"),
        *blocks,
        html.Div([
            dcc.Link("← " + prev_t["nav"], href="/" + prev_t["slug"], className="step") if prev_t
            else dcc.Link("← Overview", href="/", className="step"),
            dcc.Link(next_t["nav"] + " →", href="/" + next_t["slug"], className="step") if next_t
            else dcc.Link("Overview →", href="/", className="step"),
        ], className="steps"),
    ])


app.layout = html.Div([
    dcc.Location(id="url"),
    html.Header(html.Div([
        dcc.Link([html.Img(src="/assets/lichesslogo.png", alt=""), html.Span("Lichess Analytics")],
                 href="/", className="brand"),
        html.Span("Rapid · Blitz · 850k+ games", className="tag"),
    ], className="wrap topbar"), className="top"),
    html.Div(id="nav", className="wrap"),
    html.Main(id="page", className="wrap"),
    html.Footer(html.Div([
        html.Span("Team: Michel, Mohamad, Viktoria"),
        html.Span(["Data: Lichess.org · Opening groups: ",
                   html.A("ECO classification", href="https://www.chessprogramming.org/ECO", target="_blank")]),
    ], className="wrap foot")),
])


@app.callback(Output("page", "children"), Output("nav", "children"), Input("url", "pathname"))
def route(path):
    slug = (path or "/").strip("/")
    if slug in BY_SLUG:
        return topic(BY_SLUG[slug]), nav(slug)
    return home(), nav("")


if __name__ == "__main__":
    app.run(debug=False, host="127.0.0.1", port=8050)
