"""
Player base class, the five basic strategies of Nicky Case's game, the first
version of our strategy (StatisticalPlayer) and the final one (SantaClaus).
"""

from __future__ import annotations

import random
from abc import ABC, abstractmethod

from .dilemma import C, D, Dilemma


class Player(ABC):
    # Este método ya está implementado
    @abstractmethod
    def __init__(self, dilemma: Dilemma, name: str = ""):
        """
        Abstract class that represents a generic player

        Parameters:
            - name (str): the name of the strategy
            - dilemma (Dilemma): the dilemma that this player will play
        """

        self.name = name
        self.dilemma = dilemma

        self.history = []  # This is the main variable of this class. It is
        # intended to store all the history of actions
        # performed by this player.
        # Example: [C, C, D, D, D] <- So far, the
        # interaction lasts five rounds. In the first one,
        # this player cooperated. In the second, he also
        # cooperated. In the third, he defected. Etc.

    # Este método ya está implementado
    @abstractmethod
    def strategy(self, opponent: Player) -> int:
        """
        Main call of the class. Gives the action for the following round of the
        interaction, based on the history

        Parameters:
            - opponent (Player): is another instance of Player.

        Results:
            - An integer representing Cooperation (C=0) or Defection (D=1)
        """
        pass

    def compute_scores(self, opponent: Player) -> tuple[float, float]:
        """
        Compute the scores for a given opponent

        Parameters:
            - opponent (Player): is another instance of Player.

        Results:
            - A tuple of two floats, where the first value is the current
            player's payoff, and the second value is the opponent's payoff.
        """
        assert len(self.history) == len(opponent.history), (
            f"Histories have unequal lengths: {len(self.history)} vs "
            f"{len(opponent.history)}"
        )

        score_self: float = 0.0
        score_opponent: float = 0.0

        for a_1, a_2 in zip(self.history, opponent.history):
            p1, p2 = self.dilemma.evaluate_result(a_1, a_2)
            score_self += p1
            score_opponent += p2

        return (score_self, score_opponent)

    # Este método ya está implementado
    def clean_history(self) -> None:
        """Resets the history of the current player"""
        self.history = []


# A continuación se representan las 5 estrategias básicas del juego de Nicky Case


class Cooperator(Player):
    def __init__(self, dilemma: Dilemma, name: str = "") -> None:
        """Cooperator"""
        super().__init__(dilemma, name or "cooperator")

    def strategy(self, opponent: Player) -> int:
        """Cooperates always"""
        return C


class Defector(Player):
    def __init__(self, dilemma: Dilemma, name: str = "") -> None:
        """Defector"""
        super().__init__(dilemma, name or "defector")

    def strategy(self, opponent: Player) -> int:
        """Defects always"""
        return D


class Tft(Player):
    def __init__(self, dilemma: Dilemma, name: str = "") -> None:
        """Tit-for-tat"""
        super().__init__(dilemma, name or "tft")

    def strategy(self, opponent: Player) -> int:
        """Cooperates first, then repeat last action of the opponent"""
        if not opponent.history:
            return C
        return opponent.history[-1]


class Grudger(Player):
    def __init__(self, dilemma: Dilemma, name: str = "") -> None:
        """Grudger"""
        super().__init__(dilemma, name or "grudger")

    def strategy(self, opponent: Player) -> int:
        """
        Cooperates always, but if opponent ever defects, it will defect for the
        rest of the game
        """
        if D in opponent.history:
            return D
        return C


class Detective4MovsTft(Player):
    INITIAL_MOVES: tuple[int, int, int, int] = (C, D, C, C)

    def __init__(self, dilemma: Dilemma, name: str = "") -> None:
        """Four movement - tit for tat detective"""
        super().__init__(dilemma, name or "detective")

    def strategy(self, opponent: Player) -> int:
        """
        Starts with a fixed sequence of actions: [C,D,C,C]. After that, if
        the opponent has ever defected, plays 'TFT'. If not, plays 'Defector'.
        """
        round_idx = len(self.history)
        if round_idx < 4:
            return self.INITIAL_MOVES[round_idx]
        if D in opponent.history:
            return opponent.history[-1]
        return D


class StatisticalPlayer(Player):
    def __init__(self, dilemma: Dilemma, name: str = "") -> None:
        """
        PRIMERA VERSIÓN de nuestra estrategia (se conserva para comparar).

        Tras una C del rival coopera con probabilidad 0.2 + 0.8 * (tasa de
        cooperación del rival); tras una D, deserta con probabilidad
        0.2 + 0.8 * (tasa de deserción del rival). Sus problemas (deserciones
        sin motivo contra rivales amables, no distinguir errores) se explican
        en el docstring de SantaClaus.
        """
        super().__init__(dilemma, name or "statistical")

    def strategy(self, opponent: Player) -> int:
        """Probabilistic reaction based on the opponent's cooperation rate"""
        LAST_PROBABILITY: float = 0.2

        if len(opponent.history) == 0:
            return C
        last_adversary_action = opponent.history[-1]
        random_value = random.random()
        cooperate_count = opponent.history.count(C)
        defect_count = opponent.history.count(D)
        if last_adversary_action == C:
            probability_cooperate = LAST_PROBABILITY + (1 - LAST_PROBABILITY) * (
                cooperate_count / (cooperate_count + defect_count)
            )
        else:
            probability_defect = LAST_PROBABILITY + (1 - LAST_PROBABILITY) * (
                defect_count / (cooperate_count + defect_count)
            )
            probability_cooperate = 1 - probability_defect

        if random_value <= probability_cooperate:
            return C
        return D


# GRUPO 3: Jorge Camacho Mejias, Rubén Camacho Rodríguez
class SantaClaus(Player):
    """
    Santa Claus: estrategia generosa que intenta maximizar la cooperación.

    IDEA GENERAL
    ------------
    Partimos de las conclusiones clásicas de Axelrod y las adaptamos a las dos
    particularidades de este campeonato:

     1. Hay ruido: en una partida cada jugador puede cometer errores. Contra TFT,
        un solo error provoca una cadena de venganzas (C/D alternadas o D/D) que
        destruye la cooperación. Por eso hay que tratar de distinguir errores de
        traiciones.

     2. La cooperación mutua es lo mejor a largo plazo, pero un rival que no castiga
        es muy rentable de explotar. Como en la fase evolutiva la población crece en
        proporción a los puntos (no a ganar al rival), explotar a quien se deja
        es útil.

    Funcionamiento -- Tres pilares
    ---------------------------------
     A) Base: variación del TFT. Empezamos cooperando; si el rival cooperó en la
        ronda anterior cooperamos. Si desertó, desertamos salvo con
        probabilidad GENEROSITY=0.3, en que le perdonamos. La generosidad
        máxima de un TFT generoso es min(1 - (T-R)/(R-S), (R-P)/(T-P)): por
        encima de ella, al rival le compensa desertar aprovechando nuestro
        perdón. Con el dilema del campeonato (R=6, S=-2, T=10, P=1) ese límite
        teórico vale min(0.5, 0.56) = 0.5, y usamos 0.3 para tener margen
        respecto a él. En el experimento 4 probamos 0, 0.2, 0.3, 0.45 y 0.6:
        sin perdón (0) se pierden puntos, porque no se sale de las cadenas de
        venganza provocadas por el ruido, y con 0.6 (por encima del límite)
        también; entre 0.2 y 0.45 las diferencias están dentro del ruido.

     B) Reacción ante errores propios: en 'self.intended' guardamos la acción
        que quisimos jugar; si no coincide con 'self.history', fue un error. Si por error desertamos, el rival
        posiblemente nos castigará en la ronda siguiente: aceptamos el
        castigo sin vengarlo, y se intenta recuperar la cooperación en la ronda
        siguiente en lugar de entrar en un bucle de venganzas.

     C) CLASIFICACIÓN DEL RIVAL (desde la ronda WARMUP=10). Medimos cómo
        responde el rival a nuestras acciones: P(C | nosotros C) y
        P(C | nosotros D), en las últimas WINDOW=30 rondas (para adaptarnos
        si el rival cambia) y en toda la partida (para eventos raros).
          - HOSTIL: si casi nunca coopera aunque cooperemos (P(C|C) < 0.35:
            Defector, Grudger ya enfadado...) o si su respuesta no depende de
            lo que hacemos (|P(C|C) - P(C|D)| < 0.2 con P(C|C) < 0.65).
            Contra quien no reacciona a nuestras acciones, desertar es la
            mejor respuesta. Cooperamos sólo con probabilidad 0.05 para
            detectar si cambia de actitud.
          - EXPLOTABLE: si tras nuestras D (que contra un rival amable sólo
            aparecen por ruido) sigue cooperando en al menos el 80% de los
            casos, con al menos 3 observaciones, y además coopera en al menos
            el 80% de los casos tras nuestras C (ambas tasas medidas en toda
            la partida), como Cooperator. Desertamos mientras no empiece a
            castigarnos; si en la ventana reciente responde con D a más de la
            mitad de nuestras D, volvemos al modo cooperativo.
          - COOPERATIVO: en el resto de casos (por ejemplo TFT).

    Proceso de diseño y problemas encontrados
    -----------------------------------------
     - Primera versión (StatisticalPlayer, conservada más abajo): cooperaba
       con una probabilidad que dependía de la tasa de cooperación del rival
       (tras una C suya, 0.2 + 0.8 * tasa). Problema: contra un rival que
       siempre coopera, el ruido baja la tasa observada a ~97%, así que
       desertaba ~2-3% de las veces SIN motivo, lo que sumado al ruido hundía
       la relación con Grudger (se enfadan para siempre) y provocaba venganzas
       con TFT. Por eso ahora, tras una C del rival, cooperamos siempre (de
       forma determinista).
     - No distinguía errores propios de ajenos: lo resolvimos con la
       contrición (componente B).
     - Dejaba puntos sobre la mesa contra Cooperator: lo resolvimos con el
       modo explotable (componente C), que deserta mientras el rival no
       castigue nuestras D.
     - Coste computacional: al principio recorríamos todo el historial en
       cada ronda (coste cuadrático) y la fase evolutiva era muy lenta.
       Ahora las estadísticas de toda la partida se actualizan de forma
       incremental y sólo se recorre la ventana de 30 rondas.
     - Grudger es un mal rival para todos con ruido: tarde o temprano
       un error nuestro lo enfada para siempre, y entonces lo tratamos como
       hostil.
    """

    # --- Parámetros ---------------
    GENEROSITY: float = 0.3  # prob. de perdonar una D no provocada
    WARMUP: int = 10  # rondas antes de empezar a clasificar
    WINDOW: int = 30  # ventana para medir la reacción reciente
    MIN_SAMPLES: int = 5  # muestras mínimas para fiarse de una tasa
    HOSTILE_THRESHOLD: float = 0.35  # P(C | yo C) por debajo -> hostil
    UNRESPONSIVE_GAP: float = 0.2  # |P(C|yo C) - P(C|yo D)| -> no reacciona
    EXPLOIT_MIN_SAMPLES: int = 3  # D mías observadas antes de explotar
    EXPLOIT_THRESHOLD: float = 0.8  # P(C | yo D) por encima -> explotable
    EXPLOIT_MIN_COOP: float = 0.8  # y además P(C | yo C) por encima
    EXPLOIT_EXIT: float = 0.5  # P(C | yo D) reciente por debajo -> dejar de explotar
    COOPERATIVE_THRESHOLD: float = 0.65  # P(C | yo C) por encima -> cooperativo
    PROBE_PROBABILITY: float = 0.05  # sondeo en modo hostil
    CONTRITE: bool = True  # aceptar el castigo por nuestros errores

    def __init__(self, dilemma: Dilemma, name: str = "") -> None:
        super().__init__(dilemma, name or "santaclaus")
        self._reset_memory()

    def _reset_memory(self) -> None:
        """
        Reinicia la memoria propia. Se llama al comienzo de cada partida
        (cuando self.history está vacío)
        """
        self.intended: list[int] = []  # acciones que quisimos jugar
        self.forgive_next: bool = False  # ignorar la próxima D del rival
        self.mode: str = "cooperative"  # cooperative | hostile | exploit
        # Contadores acumulados de toda la partida (se actualizan de forma
        # incremental para no recorrer el historial completo en cada ronda):
        # [respuestas del rival tras nuestra C/D, de ellas cuántas fueron C]
        self.total_after = {C: 0, D: 0}
        self.coop_after = {C: 0, D: 0}

    # ------------------------------------------------------------------------
    def strategy(self, opponent: Player) -> int:
        """
        Devuelve C o D. Envuelve a '_decide' para registrar la acción que
        queremos jugar: comparándola después con self.history sabemos con
        certeza qué jugadas nuestras fueron alteradas por el ruido.
        """
        if not self.history:
            self._reset_memory()
        elif len(self.history) >= 2:
            # Nueva pareja (nuestra jugada t-2, respuesta del rival en t-1)
            mine, reply = self.history[-2], opponent.history[-1]
            self.total_after[mine] += 1
            self.coop_after[mine] += reply == C
        action = self._decide(opponent)
        self.intended.append(action)
        return action

    def _decide(self, opponent: Player) -> int:
        n_played = len(self.history)
        if n_played == 0:
            return C

        # 1. ¿Nuestra última jugada fue una D causada por ruido?
        #    El rival responderá a ella en la ronda actual, y esa respuesta la
        #    veremos en la siguiente decisión: la marcamos para no vengarla.
        ignore_defection = self.forgive_next
        self.forgive_next = (
            self.CONTRITE and self.history[-1] == D and self.intended[-1] == C
        )

        # 2. Clasificación del rival (a partir de WARMUP rondas)
        if n_played >= self.WARMUP:
            self._update_mode(opponent)

        if self.mode == "hostile":
            # El rival no premia la cooperación: desertar. Con una pequeña
            # probabilidad cooperamos para detectar si ha cambiado.
            return C if random.random() < self.PROBE_PROBABILITY else D
        if self.mode == "exploit":
            return D

        # 3. Modo cooperativo: TFT generoso y contrito
        if opponent.history[-1] == C or ignore_defection:
            return C
        return C if random.random() < self.GENEROSITY else D

    # ------------------------------------------------------------------------
    @staticmethod
    def _rate(replies: list[int]) -> float | None:
        """Proporción de C en 'replies' (None si está vacía)"""
        return replies.count(C) / len(replies) if replies else None

    def _reactions(self, opponent: Player, start: int) -> tuple[list[int], list[int]]:
        """
        Respuesta del rival a cada una de nuestras jugadas desde 'start':
        devuelve (respuestas tras nuestra C, respuestas tras nuestra D).
        Se usan las jugadas reales (tras el ruido), que son las que el rival
        ha visto.
        """
        after_c: list[int] = []
        after_d: list[int] = []
        for i in range(start, len(self.history) - 1):
            reply = opponent.history[i + 1]
            (after_c if self.history[i] == C else after_d).append(reply)
        return after_c, after_d

    def _update_mode(self, opponent: Player) -> None:
        """
        Clasifica al rival según cómo reacciona a nuestras acciones:
          - hostil: casi nunca coopera aunque cooperemos (Defector, Grudger
            ya enfadado...). Contra quien no reacciona, D es la mejor respuesta.
          - explotable: sigue cooperando después de nuestras D (Cooperator...).
          - cooperativo: en cualquier otro caso (TFT por ejemplo).
        """
        n_played = len(self.history)
        recent_c, recent_d = self._reactions(
            opponent, max(0, n_played - 1 - self.WINDOW)
        )
        rate_c, rate_d = self._rate(recent_c), self._rate(recent_d)
        enough_c = len(recent_c) >= self.MIN_SAMPLES
        enough_d = len(recent_d) >= self.MIN_SAMPLES

        # Para detectar si es explotable usamos toda la partida: contra un
        # rival amable nuestras D sólo aparecen por ruido (~3%) y son escasas
        n_all_c, n_all_d = self.total_after[C], self.total_after[D]
        all_rate_c = self.coop_after[C] / n_all_c if n_all_c else None
        all_rate_d = self.coop_after[D] / n_all_d if n_all_d else None

        if enough_c and rate_c < self.HOSTILE_THRESHOLD:
            self.mode = "hostile"
        elif (
            enough_c
            and enough_d
            and rate_c < self.COOPERATIVE_THRESHOLD
            and abs(rate_c - rate_d) < self.UNRESPONSIVE_GAP
        ):
            self.mode = "hostile"
        elif self.mode == "exploit":
            # Seguimos explotando mientras no empiece a castigarnos
            if enough_d and rate_d < self.EXPLOIT_EXIT:
                self.mode = "cooperative"
        elif (
            n_all_d >= self.EXPLOIT_MIN_SAMPLES
            and all_rate_d >= self.EXPLOIT_THRESHOLD
            and all_rate_c is not None
            and all_rate_c >= self.EXPLOIT_MIN_COOP
        ):
            self.mode = "exploit"
        elif enough_c and rate_c >= self.COOPERATIVE_THRESHOLD:
            self.mode = "cooperative"
        # si no hay datos suficientes, se mantiene el modo actual
