"""Game between two players of an iterated dilemma."""

from __future__ import annotations

import random

from .dilemma import C, D
from .player import Player


class Game:
    # Este método ya está implementado
    def __init__(self, player_1: Player,
                       player_2: Player,
                       n_rounds: int = 100,
                       error: float = 0.0,
                       p_end: float = 0.0):
        """
        Game class to represent an iterative dilema

        Parameters:
            - player_1 (Player): first player of the game
            - player_2 (Player): second player of the game
            - n_rounds (int = 100): number of rounds in the game. If 'p_end'
         is greater than 0, it acts as the maximum number of rounds.
            - error (float = 0.0): error probability (in base 1)
            - p_end (float = 0.0): probability (in base 1) of ending the game
         after each round (non-deterministic ending). With p_end=0 the game
         always lasts exactly 'n_rounds' rounds.
        """

        assert n_rounds > 0, "'n_rounds' should be greater than 0"

        assert 0.0 <= error <= 1.0, "'error' should be in [0, 1]"
        assert 0.0 <= p_end <= 1.0, "'p_end' should be in [0, 1]"

        self.player_1 = player_1
        self.player_2 = player_2
        self.n_rounds = n_rounds
        self.error = error
        self.p_end = p_end

        self.score = (0.0, 0.0) # this variable will store the final result of
                                # the game, once the 'play()' function has
                                # been called. The two values of the tuple
                                # correspond to the points scored by the first
                                # and second player, respectively.

    @property
    def rounds_played(self) -> int:
        """Number of rounds actually played in the last call to 'play()'"""
        return len(self.player_1.history)

    @staticmethod
    def _apply_error(action: int, error: float) -> int:
        """Flips the action (C <-> D) with probability 'error'"""
        if error > 0.0 and random.random() < error:
            return D if action == C else C
        return action

    def play(self, do_print: bool = False) -> None:
        """
        Main call of the class. Play the game.
        Stores the final result in 'self.score'

        Parameters
            - do_print (bool = False): if True, should print the ongoing
            results at the end of each round (i.e. print round number, last
            actions of both players and ongoing score).
        """
        self.player_1.clean_history()
        self.player_2.clean_history()

        for r in range(self.n_rounds):
            a_1 = self.player_1.strategy(self.player_2)
            a_2 = self.player_2.strategy(self.player_1)

            a_1 = self._apply_error(a_1, self.error)
            a_2 = self._apply_error(a_2, self.error)

            self.player_1.history.append(a_1)
            self.player_2.history.append(a_2)

            if do_print:
                ongoing_score = self.player_1.compute_scores(self.player_2)
                act_1 = "C" if a_1 == C else "D"
                act_2 = "C" if a_2 == C else "D"
                print(
                    f"Round {r + 1} --> {self.player_1.name} = {act_1} | "
                    f"{self.player_2.name} = {act_2} ... "
                    f"Score: {ongoing_score}"
                )

            if self.p_end > 0.0 and random.random() < self.p_end:
                break

        if do_print:
            print("--------------------------------")

        self.score = self.player_1.compute_scores(self.player_2)
