"""Evolutionary tournaments: Evolution (Part 1) and ProportionalEvolution
(phases 2 and 3 of the championship)."""

from __future__ import annotations

import copy
import math
import random

import matplotlib.pyplot as plt
import numpy as np

from .player import Player
from .tournament import Tournament


class Evolution:
    # Este método ya está implementado
    def __init__(self, players: tuple[Player, ...],
                       n_rounds: int = 100,
                       error: float = 0.0,
                       repetitions: int = 2,
                       generations: int = 100,
                       reproductivity: float = 0.05,
                       initial_population: tuple[int, ...] | int = 100,
                       p_end: float = 0.0,
                       normalize: bool = False):
        """
        Evolutionary tournament

        Parameters:
            - players (tuple[Player, ...]): tuple of players that will play the
         tournament
            - n_rounds (int = 100): number of rounds in each game
            - error (float = 0.0): error probability (in base 1)
            - repetitions (int = 2): number of games each player plays against
         the rest
            - generations (int = 100): number of generations to simulate
            - reproductivity (float = 0.05): ratio (base 1) of worst players
         that will be removed and substituted by the top ones in the natural
         selection process carried out at the end of each generation
            - initial_population (tuple[int, ...] | int = 100): list of
         individuals representing each players (same index as 'players' tuple)
         OR total population size (int).
        """

        self.players = players
        self.n_rounds = n_rounds
        self.error = error
        self.repetitions = repetitions
        self.generations = generations
        self.reproductivity = reproductivity

        self.p_end = p_end
        self.normalize = normalize

        if isinstance(initial_population, int):
            self.initial_population = [
                math.floor(initial_population / len(self.players))
                for _ in range(len(self.players))
            ]
        else:
            self.initial_population = list(initial_population)

        self.total_population = sum(self.initial_population)
        self.repr_int = int(self.total_population * self.reproductivity)

        self.ranking = {
            copy.deepcopy(player): 0.0
            for i, player in enumerate(self.players)
            for _ in range(self.initial_population[i])
        }

    def natural_selection(
        self, result_tournament: dict[Player, float]
    ) -> dict[Player, float]:
        """
        Kill the worst guys, reproduce the top ones. Takes the ranking once a
        face-to-face tournament has been played and returns another ranking,
        with the evolutionary changes applied

        Parameters:
            - result_tournament: the 'tournament.ranking' kind of dict.

        Results:
            - Same kind of dict ranking as the input, but with the evolutionary
         dynamics applied
        """
        items = list(result_tournament.items())
        random.shuffle(items)
        items.sort(key=lambda item: item[1], reverse=True)

        survivors = [player for player, _ in items]
        if self.repr_int > 0:
            survivors = survivors[: -self.repr_int]
            survivors += [copy.deepcopy(player) for player, _ in items[: self.repr_int]]

        new_ranking: dict[Player, float] = {}
        for player in survivors:
            player.clean_history()
            new_ranking[player] = 0.0
        return new_ranking

    def count_strategies(self) -> dict[str, int]:
        """
        Counts the number of played alive of each strategy, based on the
        initial list of players. Should be computed analyzing the
        'self.ranking' variable. Useful for the results plot/print (not needed
        for the tournament itself)

        Results:
            - A dict, containing as values the name of the players and as
         values the number of individuals they have now alive in the tournament
        """
        counts = {player.name: 0 for player in self.players}
        for individual in self.ranking:
            if individual.name in counts:
                counts[individual.name] += 1
        return counts

    def play(self, do_print: bool = False) -> dict[str, list[int]]:
        """
        Main call of the class. Performs the computations to simulate the
        evolutionary tournament.

        Parameters
            - do_print (bool = False): if True, should print the ongoing
         results at the end of each generation (i.e. print generation number,
         and number of individuals playing each strategy).

        Results:
            - dict with the number of individuals of each strategy at the end
         of each generation (index 0 = initial population)
        """

        # HINT: Initialise the following variable
        #  > count_evolution = {player.name: [val] for player, val in
        #                       zip(self.players, self.initial_population)}
        # and use it to store the number of individuals each player retains at
        # the end of each generation, appending to its corresponding list value
        # the number of individuals each player has (obtained by calling
        # 'self.count_strategies()'). For example, at some point, it could have
        # the following value:
        # {'cooperator': [15, 10, 5, 0, 0, 0, 0, 0, 0, 0, 0],
        #  'defector': [5, 10, 15, 19, 14, 9, 4, 0, 0, 0, 0],
        #  'tft': [5, 5, 5, 6, 11, 16, 21, 25, 25, 25, 25]}

        count_evolution = {
            player.name: [val]
            for player, val in zip(self.players, self.initial_population)
        }

        for gen in range(1, self.generations + 1):
            tournament = Tournament(
                players=tuple(self.ranking.keys()),
                n_rounds=self.n_rounds,
                error=self.error,
                repetitions=self.repetitions,
                p_end=self.p_end,
                normalize=self.normalize,
            )
            tournament.play()

            self.ranking = self.natural_selection(tournament.ranking)

            current_counts = self.count_strategies()
            for name, count in current_counts.items():
                count_evolution[name].append(count)

            if do_print:
                print(f"Generation {gen}: {current_counts}")

        return count_evolution

    # Si quieres obtener un buen gráfico de la evolución, puedes usar este
    # método si has seguido la pista indicada en la cabecera del método
    # anterior. Ya está implementado, pero puede que necesites adaptarlo a tu
    # código.
    def stackplot(self, count_evolution: dict[str, list[int]]) -> None:
        """
        Plots a 'stackplot' of the evolution of the tournament

        Parameters:
            - count_evolution (dict[str, list[int]]): a dictionary containing
         as keys the name of the strategies of the different players of the
         tournament. Each value is a list, where the 'i'-th position of that
         list indicates the number of individuals that player has at the end of
         the 'i'-th generation
        """
        num_players = len(self.players)
        if num_players == 0 or not count_evolution:
            return

        if num_players <= 20:
            cmap = plt.get_cmap("tab20")
            colors = [cmap(i) for i in range(num_players)]
        else:
            colors = plt.cm.viridis(np.linspace(0, 1, num_players))

        n_points = len(next(iter(count_evolution.values())))
        generations_axis = list(range(n_points))
        values = np.array(list(count_evolution.values()))
        labels = list(count_evolution.keys())

        plt.figure(figsize=(10, 6))
        plt.stackplot(generations_axis, values, labels=labels, colors=colors)
        plt.xlabel("Generation")
        plt.ylabel("Population")
        plt.title("Evolutionary Tournament")
        plt.xlim(0, generations_axis[-1])
        plt.ylim(0, self.total_population)
        plt.legend(loc="upper left", bbox_to_anchor=(1.02, 1))
        plt.tight_layout()
        plt.show()


class ProportionalEvolution(Evolution):
    """
    Evolutionary tournament of the championship (phases 2 and 3).

    Differences with the 'Evolution' of Part 1:
     - The score of every game is normalised by the number of rounds played.
     - Each payoff is shifted so that no payoff is negative (+2 with the
       championship dilemma). As scores are normalised per round, adding 2 to
       every payoff is equivalent to adding 2 to every game.
     - In the next generation, the share of individuals of each strategy is
       the share of points obtained by all its individuals. Rounding is solved
       with the largest remainder method, so the population size is constant.
    """

    def __init__(
        self,
        players: tuple[Player, ...],
        n_rounds: int = 500,
        error: float = 0.03,
        repetitions: int = 2,
        generations: int = 50,
        initial_population: tuple[int, ...] | int = 100,
        p_end: float = 0.008,
    ) -> None:
        """
        Parameters: same as 'Evolution' ('reproductivity' is not used and
        'normalize' is always True). Default values are the championship ones.
        """
        super().__init__(
            players,
            n_rounds=n_rounds,
            error=error,
            repetitions=repetitions,
            generations=generations,
            reproductivity=0.0,
            initial_population=initial_population,
            p_end=p_end,
            normalize=True,
        )

        # Offset added to every payoff so that all of them are >= 0
        min_payoff = float(players[0].dilemma.payoff_matrix.min())
        self.payoff_offset = max(0.0, -min_payoff)

    def natural_selection(
        self, result_tournament: dict[Player, float]
    ) -> dict[Player, float]:
        """
        Reproduce strategies proportionally to their total (shifted) points.

        Parameters:
            - result_tournament: the 'tournament.ranking' kind of dict
         (normalised scores).

        Results:
            - New ranking dict with fresh individuals for the next generation.
        """
        # 1. Shift the scores: each individual played (N - 1) * repetitions
        #    games and, being normalised, each game receives + payoff_offset
        n_individuals = len(result_tournament)
        games_per_individual = (n_individuals - 1) * self.repetitions
        offset = self.payoff_offset * games_per_individual

        # 2. Total points of each strategy (grouped by name)
        strategy_scores = {player.name: 0.0 for player in self.players}
        for player, score in result_tournament.items():
            strategy_scores[player.name] += score + offset
        total_points = sum(strategy_scores.values())

        # 3. Proportional shares (largest remainder method)
        if total_points <= 0.0:
            target_counts = self.count_strategies()  # nothing changes
        else:
            exact = {
                name: self.total_population * pts / total_points
                for name, pts in strategy_scores.items()
            }
            target_counts = {name: math.floor(v) for name, v in exact.items()}
            missing = self.total_population - sum(target_counts.values())
            by_remainder = sorted(
                exact, key=lambda n: exact[n] - target_counts[n], reverse=True
            )
            for name in by_remainder[:missing]:
                target_counts[name] += 1

        # 4. Build the new population from the original templates
        template_by_name = {player.name: player for player in self.players}
        new_ranking: dict[Player, float] = {}
        for name, count in target_counts.items():
            for _ in range(count):
                individual = copy.deepcopy(template_by_name[name])
                individual.clean_history()
                new_ranking[individual] = 0.0
        return new_ranking
