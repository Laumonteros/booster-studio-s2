"""Genera en Markdown los resultados de una tanda contra el sparring yyc."""

import argparse
from collections import Counter
import json
from pathlib import Path


SIDES = {"home": "Local", "away": "Visitante"}
OUTCOMES = {"win": "Victoria", "draw": "Empate", "loss": "Derrota"}


def render(matches):
    if not isinstance(matches, list) or not matches:
        raise ValueError("el resumen debe contener al menos un partido")

    lines = [
        "| Partido | Lado | Marcador (local–visitante) | GF/GC | Resultado | Candidato: faltas / caídas | Sparring: faltas / caídas |",
        "|---|---|---:|---:|---|---:|---:|",
    ]
    outcomes = Counter()
    gf = ga = 0
    for row in matches:
        match = row["match"]
        if row["status"] != "finished":
            raise ValueError(f"{match}: el partido no está completo")
        side = SIDES[row["side"]]
        outcome = row["outcome"]
        result = OUTCOMES[outcome]
        outcomes[outcome] += 1
        gf += row["goals_for"]
        ga += row["goals_against"]
        score = row["score_home_away"].replace("-", "–")
        lines.append(
            f"| {match} | {side} | {score} | {row['goals_for']}/{row['goals_against']} | {result} | "
            f"{row['our_fouls']} / {row['our_fallen_penalties']} | "
            f"{row['opponent_fouls']} / {row['opponent_fallen_penalties']} |"
        )

    wins, draws, losses = (outcomes[key] for key in OUTCOMES)
    points = 3 * wins + draws
    per_match = f"{points / len(matches):.3f}".replace(".", ",")
    lines.extend([
        "",
        f"**Totales ({len(matches)} partidos):** {wins} V / {draws} E / {losses} D; "
        f"{gf} GF / {ga} GC ({gf - ga:+d}); {points} puntos, **{per_match} por partido**.",
    ])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("summary", type=Path, help="ruta a consolidated-summary.json")
    args = parser.parse_args()
    try:
        print(render(json.loads(args.summary.read_text())))
    except (OSError, TypeError, ValueError, KeyError, AttributeError) as exc:
        parser.error(f"{args.summary}: {exc}")


if __name__ == "__main__":
    main()
