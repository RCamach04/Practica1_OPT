"""Torneo de enfrentamiento directo con las condiciones del campeonato."""

import random

from src.dilemma import Dilemma
from src.player import (
    Cooperator,
    Defector,
    Detective4MovsTft,
    Grudger,
    SantaClaus,
    StatisticalPlayer,
    Tft,
)
from src.tournament import Tournament

random.seed(42)
dilemma = Dilemma(6, -2, 10, 1)
strategies = (Cooperator, Defector, Tft, Grudger, Detective4MovsTft,
              StatisticalPlayer, SantaClaus)
all_players = tuple(cls(dilemma) for cls in strategies)

tournament = Tournament(all_players, n_rounds=500, error=0.03, repetitions=2,
                        p_end=0.008, normalize=True)
tournament.play()
for player, score in tournament.ranking.items():
    print(f"{player.name:12s} {score:6.2f}")
tournament.plot_results()
