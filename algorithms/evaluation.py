from __future__ import annotations

from typing import TYPE_CHECKING


if TYPE_CHECKING:
    from world.game_state import GameState
from algorithms.utils import bfs_distance, dijkstra


def evaluation_function(state: GameState) -> float:
    """
    Evaluation function for non-terminal states of the drone vs. hunters game.

    A good evaluation function can consider multiple factors, such as:
      (a) BFS distance from drone to nearest delivery point (closer is better).
          Uses actual path distance so walls and terrain are respected.
      (b) BFS distance from each hunter to the drone, traversing only normal
          terrain ('.' / ' ').  Hunters blocked by mountains, fog, or storms
          are treated as unreachable (distance = inf) and pose no threat.
      (c) BFS distance to a "safe" position (i.e., a position that is not in the path of any hunter).
      (d) Number of pending deliveries (fewer is better).
      (e) Current score (higher is better).
      (f) Delivery urgency: reward the drone for being close to a delivery it can
          reach strictly before any hunter, so it commits to nearby pickups
          rather than oscillating in place out of excessive hunter fear.
      (g) Adding a revisit penalty can help prevent the drone from getting stuck in cycles.

    Returns a value in [-1000, +1000].

    Tips:
    - Use state.get_drone_position() to get the drone's current (x, y) position.
    - Use state.get_hunter_positions() to get the list of hunter (x, y) positions.
    - Use state.get_pending_deliveries() to get the set of pending delivery (x, y) positions.
    - Use state.get_score() to get the current game score.
    - Use state.get_layout() to get the current layout.
    - Use state.is_win() and state.is_lose() to check terminal states.
    - Use bfs_distance(layout, start, goal, hunter_restricted) from algorithms.utils
      for cached BFS distances. hunter_restricted=True for hunter-only terrain.
    - Use dijkstra(layout, start, goal) from algorithms.utils for cached
      terrain-weighted shortest paths, returning (cost, path).
    - Consider edge cases: no pending deliveries, no hunters nearby.
    - A good evaluation function balances delivery progress with hunter avoidance.
    """
    # params
    layout = state.get_layout()
    drone_pos = state.get_drone_position()
    hunter_positions = state.get_hunter_positions()
    pending_deliveries = state.get_pending_deliveries()
    score = state.get_score()
    
    # componente base
    score_base = score / 100.0
    
    # (d) penalziacion por entregas pendientes
    delivery_penalty = len(pending_deliveries) * 10
    
    # si no hay entregas pendientes se retorna el mejor puntage
    if not pending_deliveries:
      return min(1000.0, score_base)
    
    # (a) distancia a la entrega mas cercana
    
    min_delivery_distance = float('inf')
    for delivery in pending_deliveries:
      dist = bfs_distance(layout, drone_pos, delivery, hunter_restricted=False)
      if dist < min_delivery_distance:
        min_delivery_distance = dist
    
    delivery_component = -min_delivery_distance * 5 if min_delivery_distance != float('inf') else -50
    
    # (b) distancia de cazadores a dron
    hunter_threat = 0.0
    if hunter_positions:
      min_hunter_distance = float('inf')
      for hunter_pos in hunter_positions:
        dist = bfs_distance(layout, hunter_pos, drone_pos, hunter_restricted=True)
        if dist < min_hunter_distance:
          min_hunter_distance = dist
      
      # mas cerca mas peligro
      if min_hunter_distance != float('inf'):
        hunter_threat = -100.0 / (min_hunter_distance + 1)
      else:
        hunter_threat = 0.0
    
    # (f) urgencia a las entregas
    urgency_bonus = 0.0
    if pending_deliveries and min_delivery_distance != float('inf'):
      for delivery in pending_deliveries:
        drone_delivery_dist = bfs_distance(layout, drone_pos, delivery, hunter_restricted=False)
        can_reach_first = True
        for hunter_pos in hunter_positions:
          hunter_delivery_dist = bfs_distance(layout, hunter_pos, delivery, hunter_restricted=True)
          if hunter_delivery_dist <= drone_delivery_dist:
            can_reach_first = False
            break
        if can_reach_first and drone_delivery_dist != float('inf'):
          urgency_bonus += 20.0
    
    evaluation = score_base + delivery_component + hunter_threat + urgency_bonus - delivery_penalty
    return max(-1000.0, min(1000.0, evaluation))
    return 0.0

    dx, dy = pos_dron
    cazadores = state.get_hunter_positions()
    entregas = state.get_pending_deliveries()

    # entre más cerca a una entrega mejor
    if entregas:
        dist_min = min(abs(dx - ex) + abs(dy - ey) for (ex, ey) in entregas)
        factor_entrega = -2.0 * dist_min
    else:
        factor_entrega = 500.0

    # penalizar según qué tan cerca están los cazadores
    factor_cazadores = 0.0
    for (cx, cy) in cazadores:
        dist = abs(dx - cx) + abs(dy - cy)
        if dist == 0:
            factor_cazadores -= 900.0
        elif dist <= 2:
            factor_cazadores -= 200.0 / dist
        elif dist <= 5:
            factor_cazadores -= 50.0 / dist

    # menos entregas pendientes = mejor estado
    factor_pendientes = -50.0 * len(entregas)

    factor_score = state.get_score() * 0.1

    total = factor_entrega + factor_cazadores + factor_pendientes + factor_score
    return max(-999.0, min(999.0, total))