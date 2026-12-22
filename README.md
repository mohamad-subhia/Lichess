# Lichess Analytics

**What separates chess players who improve from those who don't?**
An interactive data science dashboard built on games from [Lichess.org](https://lichess.org) · Team project, 2023

![Overview](screenshots/home.webp)

## The data

| Set | Games |
|---|---|
| High-rated rapid games (10 minutes per player) | ≈ 32,000 |
| Amateur rapid games | ≈ 122,000 |
| High-rated blitz games | ≈ 700,000 |

## Six research questions, 15 interactive charts

| Topic | Question | Finding |
|---|---|---|
| Distributions | Who plays on Lichess? | Ratings follow a normal distribution, activity decays exponentially |
| Rating & training | Does practice relate to rating? | Activity peaks around 1900–2040, puzzle and game rating correlate strongly |
| Rating history | Who keeps improving? | Only top players improve consistently, most plateau after about three years |
| Castling & rooks | Does early castling win games? | Timing of castling or rook activation hardly differs between wins and losses |
| Bishops vs knights | Which minor pieces win endgames? | Both help, neither is clearly better |
| Openings | Which openings do players choose? | Players above 2000 favour semi-open games and Indian defences |

| | |
|---|---|
| ![Rating history](screenshots/history.webp) | ![Games per rating](screenshots/practice.webp) |
| ![Castling](screenshots/castling.webp) | ![Openings by mode](screenshots/openings.webp) |
| ![Openings by rating](screenshots/heatmap.webp) | ![Six questions](screenshots/topics.webp) |

<p align="center"><img alt="Mobile view" src="screenshots/mobile.webp" width="320"></p>

## Team and roles

Team of three: Michel, Mohamad, Viktoria. The research questions and the analysis were done together.
**Mohamad Subhia** built the web app (Dash and Plotly), its structure and deployment guide, and later redesigned it.

## Run it

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py                   # http://localhost:8050
```

Deploy on Render or any WSGI host with `gunicorn app:server`.

## Structure

```
app.py            Dash app: layout, routing, chart styling
data/             Charts from the analysis, stored as Plotly JSON
assets/           Stylesheet and images
screenshots/      Images for this README
```

---

More projects: **[mohamad-subhia.github.io](https://mohamad-subhia.github.io)**
