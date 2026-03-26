from __future__ import annotations

import random
from typing import TYPE_CHECKING
from abc import ABC, abstractmethod

import algorithms.evaluation as evaluation
from world.game import Agent, Directions

if TYPE_CHECKING:
    from world.game_state import GameState


class MultiAgentSearchAgent(Agent, ABC):
    """
    Base class for multi-agent search agents (Minimax, AlphaBeta, Expectimax).
    """

    def __init__(self, depth: str = "2", _index: int = 0, prob: str = "0.0") -> None:
        self.index = 0  # Drone is always agent 0
        self.depth = int(depth)
        self.prob = float(
            prob
        )  # Probability that each hunter acts randomly (0=greedy, 1=random)
        self.evaluation_function = evaluation.evaluation_function

    @abstractmethod
    def get_action(self, state: GameState) -> Directions | None:
        """
        Returns the best action for the drone from the current GameState.
        """
        pass


class RandomAgent(MultiAgentSearchAgent):
    """
    Agent that chooses a legal action uniformly at random.
    """

    def get_action(self, state: GameState) -> Directions | None:
        """
        Get a random legal action for the drone.
        """
        legal_actions = state.get_legal_actions(self.index)
        return random.choice(legal_actions) if legal_actions else None


class MinimaxAgent(MultiAgentSearchAgent):
    """
    Minimax agent for the drone (MAX) vs hunters (MIN) game.
    """

    def get_action(self, state: GameState) -> Directions | None:
        """
        Returns the best action for the drone using minimax.

        Tips:
        - The game tree alternates: drone (MAX) -> hunter1 (MIN) -> hunter2 (MIN) -> ... -> drone (MAX) -> ...
        - Use self.depth to control the search depth. depth=1 means the drone moves once and each hunter moves once.
        - Use state.get_legal_actions(agent_index) to get legal actions for a specific agent.
        - Use state.generate_successor(agent_index, action) to get the successor state after an action.
        - Use state.is_win() and state.is_lose() to check terminal states.
        - Use state.get_num_agents() to get the total number of agents.
        - Use self.evaluation_function(state) to evaluate leaf/terminal states.
        - The next agent is (agent_index + 1) % num_agents. Depth decreases after all agents have moved (full ply).
        - Return the ACTION (not the value) that maximizes the minimax value for the drone.
        """

        ret = self.minimax(state, self.index, self.depth)


        return ret
    
    def minimax(self, state: GameState, agent_index: int, depth: int) -> Directions | None:
        """
        funcion recursiva que implementa el algoritmo minimax, devuelve la mejor accion
        """
        if state.is_win() or state.is_lose() or depth == 0:
            return self.evaluation_function(state)
        
        #si es agente MAX (dron)
        if agent_index == 0:
            best_value = float('-inf')
            best_action = None
            for action in state.get_legal_actions(agent_index):
                successor = state.generate_successor(agent_index, action)
                value = self.minimax(successor, (agent_index + 1) % state.get_num_agents(), depth - 1)
                if value > best_value:
                    best_value = value
                    best_action = action
            return best_action
        
        #si es agente MIN (cazador)
        else:
            best_value = float('inf')
            for action in state.get_legal_actions(agent_index):
                successor = state.generate_successor(agent_index, action)
                value = self.minimax(successor, (agent_index + 1) % state.get_num_agents(), depth - 1)
                if value < best_value:
                    best_value = value
            return best_value


    
    


class AlphaBetaAgent(MultiAgentSearchAgent):
    """
    Alpha-Beta pruning agent. Same as Minimax but with alpha-beta pruning.
    MAX node: prune when value > beta (strict).
    MIN node: prune when value < alpha (strict).
    """

    def get_action(self, state: GameState) -> Directions | None:
        """
        Returns the best action for the drone using alpha-beta pruning.

        Tips:
        - Same structure as MinimaxAgent, but with alpha-beta pruning.
        - Alpha: best value MAX can guarantee (initially -inf).
        - Beta: best value MIN can guarantee (initially +inf).
        - MAX node: prune when value > beta (strict inequality, do NOT prune on equality).
        - MIN node: prune when value < alpha (strict inequality, do NOT prune on equality).
        - Update alpha at MAX nodes: alpha = max(alpha, value).
        - Update beta at MIN nodes: beta = min(beta, value).
        - Pass alpha and beta through the recursive calls.
        """
        ret = self.alfabeta(state, self.index, self.depth, float('-inf'), float('inf'))
        return ret
    
    def alfabeta(self, state: GameState, agent_index: int, depth: int, alpha: float, beta: float) -> Directions | None:
        """
        funcion recursiva que implementa el algoritmo alpha-beta, devuelve la mejor accion
        """
        if state.is_win() or state.is_lose() or depth == 0:
            return self.evaluation_function(state)
        
        # si es agente MAX (dron)
        if agent_index == 0:
            best_value = float('-inf')
            best_action = None
            for action in state.get_legal_actions(agent_index):
            successor = state.generate_successor(agent_index, action)
            value = self.alfabeta(successor, (agent_index + 1) % state.get_num_agents(), depth - 1, alpha, beta)
            if value > best_value:
                best_value = value
                best_action = action
            alpha = max(alpha, best_value)
            if best_value > beta:  # prune
                break
            return best_action
        
        # si es agente MIN (cazador)
        else:
            best_value = float('inf')
            for action in state.get_legal_actions(agent_index):
            successor = state.generate_successor(agent_index, action)
            value = self.alfabeta(successor, (agent_index + 1) % state.get_num_agents(), depth - 1, alpha, beta)
            if value < best_value:
                best_value = value
            beta = min(beta, best_value)
            if best_value < alpha:  # prune
                break
            return best_value


class ExpectimaxAgent(MultiAgentSearchAgent):
    """
    Expectimax agent with a mixed hunter model.

    Each hunter acts randomly with probability self.prob and greedily
    (worst-case / MIN) with probability 1 - self.prob.
    """

    def get_action(self, state: GameState) -> Directions | None:
        """
        Returns the best action for the drone using expectimax with mixed hunter model.

        Tips:
        - Drone nodes are MAX (same as Minimax).
        - Hunter nodes are CHANCE with mixed model: the hunter acts greedily with
          probability (1 - self.prob) and uniformly at random with probability self.prob.
        - Mixed expected value = (1-p) * min(child_values) + p * mean(child_values).
        - When p=0 this reduces to Minimax; when p=1 it is pure uniform expectimax.
        - Do NOT prune in expectimax (unlike alpha-beta).
        - self.prob is set via the constructor argument prob.
        """
        
        def expectimax(estado, profundidad, agente_idx):
            # Si se acaba el juego o llegamos al límite de profundidad, evaluamos el estado
            if estado.is_win() or estado.is_lose() or profundidad == 0:
                return self.evaluation_function(estado)

            acciones = estado.get_legal_actions(agente_idx)
            # Si el agente está acorralado y no tiene movimientos, devolvemos el puntaje actual
            if not acciones:
                return self.evaluation_function(estado)

            # Si el siguiente turno vuelve a ser del dron (agente 0), se completa un ciclo y bajamos la profundidad
            num_agentes = estado.get_num_agents()
            siguiente_agente = (agente_idx + 1) % num_agentes
            siguiente_prof = profundidad - 1 if siguiente_agente == 0 else profundidad

            # Simulamos todos los movimientos posibles y calculamos sus valores recursivamente
            valores = [
                expectimax(estado.generate_successor(agente_idx, a), siguiente_prof, siguiente_agente)
                for a in acciones
            ]

            # Turno del dron (nodo MAX): buscamos maximizar la utilidad
            if agente_idx == 0:
                return max(valores)

            # Turno del cazador (nodo CHANCE): aplicamos la fórmula de probabilidad mixta
            valor_greedy    = min(valores)
            valor_aleatorio = sum(valores) / len(valores)
            return (1 - self.prob) * valor_greedy + self.prob * valor_aleatorio


        # Arranque del algoritmo desde la raíz
        acciones_legales = state.get_legal_actions(0)
        
        # Seguro anticaídas: si el dron no tiene salida, se queda quieto para no crashear
        if not acciones_legales:
            return Directions.STOP

        mejor_accion = acciones_legales[0]
        mejor_valor  = float('-inf')

        # Probamos cada acción inicial del dron y nos quedamos con la que proyecte el mejor futuro
        for accion in acciones_legales:
            sucesor = state.generate_successor(0, accion)
            valor = expectimax(sucesor, self.depth, 1)
            
            if valor > mejor_valor:
                mejor_valor  = valor
                mejor_accion = accion

        return mejor_accion