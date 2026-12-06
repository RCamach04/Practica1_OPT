"""All-against-all tournament."""

from __future__ import annotations

import copy
import itertools

import matplotlib.pyplot as plt
import numpy as np

from .dilemma import Dilemma
from .game import Game
from .player import Player


class Tournament:
    # Este método ya está implementado
    def __init__(self, players: tuple[Player | type[Player], ...],
                       n_rounds: int = 100,
                       error: float = 0.0,
                       repetitions: int = 2,
                       p_end: float = 0.0,
                       normalize: bool = False,
                       dilemma: Dilemma | None = None):
        """
        All-against-all tournament

        Parameters:
            - players (tuple[Player | type[Player], ...]): tuple of players
         that will play the tournament. A class is instantiated anew for
         every game
            - n_rounds (int = 100): number of rounds in the game
            - error (float = 0.0): error probability (in base 1)
            - repetitions (int = 2): number of games each player plays against
         the rest

            - p_end (float = 0.0): probability of ending each game after every
         round
            - normalize (bool = False): if True, the score of each game is
         divided by the number of rounds played in it (as required in the
         championship, where the length of each game is random)
            - dilemma (Dilemma | None = None): dilemma used to instantiate
         the players given as classes. If None, the dilemma of the first
         player given as an instance is used.
        """

        self.players = players
        self.n_rounds = n_rounds
        self.error = error
        self.repetitions = repetitions

        self.p_end = p_end
        self.normalize = normalize
        self.dilemma = dilemma

        # This is a key variable of the class. It is intended to store the
        # ongoing ranking of the tournament. It is a dictionary whose keys are
        # the players in the tournament, and its corresponding values are the
        # points obtained in their interactions with each other. In the end, to
        # see the winner, it will be enough to sort this dictionary by the
        # values.
        self.ranking = {player: 0.0 for player in self.players}  # initial vals

    def _dilemma(self) -> Dilemma:
        """Dilemma used to instantiate the players given as classes"""
        if self.dilemma is not None:
            return self.dilemma
        for player in self.players:
            if not isinstance(player, type):
                return player.dilemma
        raise ValueError(
            "All players are classes: pass 'dilemma' to instantiate them"
        )

    def _instance(self, player: Player | type[Player]) -> Player:
        """Returns the player itself, or a new instance if it is a class"""
        if isinstance(player, type):
            return player(self._dilemma())
        return player

    def sort_ranking(self) -> None:
        """Sort the ranking by the value (score)"""
        sorted_items = sorted(
            self.ranking.items(), key=lambda item: item[1], reverse=True
        )
        self.ranking = dict(sorted_items)

    # pista: utiliza 'itertools.combinations' para hacer los cruces
    def play(self) -> None:
        """
        Main call of the class. It must simulate the championship and update
        the variable 'self.ranking' with the accumulated points obtained by
        each player in their interactions.
        """
        self.ranking = {player: 0.0 for player in self.players}

        for p1, p2 in itertools.combinations(self.players, 2):
            for _ in range(self.repetitions):
                inst1, inst2 = self._instance(p1), self._instance(p2)
                if inst1 is inst2:  # same object given twice
                    inst2 = copy.deepcopy(inst1)
                game = Game(
                    inst1, inst2, n_rounds=self.n_rounds, error=self.error,
                    p_end=self.p_end
                )
                game.play()
                s1, s2 = game.score

                if self.normalize:
                    s1 /= game.rounds_played
                    s2 /= game.rounds_played

                self.ranking[p1] += s1
                self.ranking[p2] += s2

        self.sort_ranking()

    def plot_results(self) -> None:
        """
        Plots a bar chart of the final ranking. On the x-axis should appear
        the names of the sorted ranking of players participating in the
        tournament. On the y-axis the points obtained.
        """
        self.sort_ranking()

        names = [
            player.__name__ if isinstance(player, type) else player.name
            for player in self.ranking
        ]
        scores = list(self.ranking.values())
        positions = list(range(len(names)))

        colors = plt.cm.viridis(np.linspace(0, 1, max(len(names), 1)))

        plt.figure(figsize=(10, 6))
        bars = plt.bar(positions, scores, color=colors, edgecolor="black")
        plt.xticks(positions, names, rotation=45, ha="right")
        plt.xlabel("Player")
        if self.normalize:
            # Each player adds the per-round mean of every game it played
            n_games = (len(self.players) - 1) * self.repetitions
            plt.ylabel(f"Puntos (suma de las medias por ronda de {n_games} partidas)")
        else:
            plt.ylabel("Score")
        plt.title("Tournament Ranking")
        plt.bar_label(bars, fmt="%.4g", padding=3)
        plt.tight_layout()
        plt.show()
