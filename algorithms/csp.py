from __future__ import annotations
from collections import deque

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from algorithms.problems_csp import DroneAssignmentCSP


def backtracking_search(csp: DroneAssignmentCSP) -> dict[str, str] | None:
    """
    Basic backtracking search without optimizations.

    Tips:
    - An assignment is a dictionary mapping variables to values (e.g. {X1: Cell(1,2), X2: Cell(3,4)}).
    - Use csp.assign(var, value, assignment) to assign a value to a variable.
    - Use csp.unassign(var, assignment) to unassign a variable.
    - Use csp.is_consistent(var, value, assignment) to check if an assignment is consistent with the constraints.
    - Use csp.is_complete(assignment) to check if the assignment is complete (all variables assigned).
    - Use csp.get_unassigned_variables(assignment) to get a list of unassigned variables.
    - Use csp.domains[var] to get the list of possible values for a variable.
    - Use csp.get_neighbors(var) to get the list of variables that share a constraint with var.
    - Add logs to measure how good your implementation is (e.g. number of assignments, backtracks).

    You can find inspiration in the textbook's pseudocode:
    Artificial Intelligence: A Modern Approach (4th Edition) by Russell and Norvig, Chapter 5: Constraint Satisfaction Problems
    """
    # TODO: Implement your code here
   # assignment: dict[str, str] = {}

   # def backtrack() -> dict[str, str] | None:
    #    if csp.is_complete(assignment):
     #       return assignment.copy()

      #  unassigned = csp.get_unassigned_variables(assignment)
       # if not unassigned:
        #    return None

        #var = unassigned[0]

        #for value in csp.domains[var]:
         #   if csp.is_consistent(var, value, assignment):
          #      assignment[var] = value

           #     result = backtrack()
            #    if result is not None:
             #       return result

              #  del assignment[var]

       # return None

    #return backtrack()""
  
  ###############################
  #PROMPT QUE ENVIE 
  #################################
  #Oye Chat, hice esta primera versión de backtracking básico para el CSP de drones. 
  # Quería resolver primero el problema sin optimizaciones, pero no sé si me está faltando 
  # seguir mejor la estructura que propone el taller. ¿Me puedes decir qué debería corregir 
  # o mejorar para que quede más alineado con la interfaz del csp y más limpio para una versión final?
  
  
    def backtrack(assignment: dict[str, str]) -> dict[str, str] | None:
        if csp.is_complete(assignment):
            return assignment.copy()

        unassigned = csp.get_unassigned_variables(assignment)
        var = unassigned[0]

        for value in csp.domains[var]:
            if csp.is_consistent(var, value, assignment):
                csp.assign(var, value, assignment)

                result = backtrack(assignment)
                if result is not None:
                    return result

                csp.unassign(var, assignment)

        return None

    return backtrack({})



def backtracking_fc(csp: DroneAssignmentCSP) -> dict[str, str] | None:
    """
    Backtracking search with Forward Checking.

    Tips:
    - Forward checking: After assigning a value to a variable, eliminate inconsistent values from
      the domains of unassigned neighbors. If any neighbor's domain becomes empty, backtrack immediately.
    - Save domains before forward checking so you can restore them on backtrack.
    - Use csp.get_neighbors(var) to get variables that share constraints with var.
    - Use csp.is_consistent(neighbor, val, assignment) to check if a value is still consistent.
    - Forward checking reduces the search space by detecting failures earlier than basic backtracking.
    """
    # TODO: Implement your code here
    # def forward_check(var: str, assignment: dict[str, str]) -> bool:
       # for neighbor in csp.get_neighbors(var):
           # if neighbor in assignment:
              #  continue

           # filtered_domain = []
           # for value in csp.domains[neighbor]:
               # if csp.is_consistent(neighbor, value, assignment):
                   # filtered_domain.append(value)

          #  csp.domains[neighbor] = filtered_domain

           # if len(csp.domains[neighbor]) == 0:
               # return False

       # return True

    #def backtrack(assignment: dict[str, str]) -> dict[str, str] | None:
        #if csp.is_complete(assignment):
            #return assignment.copy()

       # unassigned = csp.get_unassigned_variables(assignment)
        #var = unassigned[0]

       # for value in csp.domains[var]:
           # if csp.is_consistent(var, value, assignment):
              #  csp.assign(var, value, assignment)

                #if forward_check(var, assignment):
                 #   result = backtrack(assignment)
                  #  if result is not None:
                   #     return result

   #             csp.unassign(var, assignment)

   #     return None

    #return backtrack({})
  
  #################################
  #PROMPT QUE ENVIE
  #################################
  #oyeee, intenté hacer Forward Checking para podar valores de los vecinos después de 
  # cada asignación, pero siento que me puede estar faltando algo con los dominios o nose
  # cuando hago backtrack. ¿Me puedes revisar esta versión y decirme qué estoy manejando 
  # mal o qué debería restaurar para que el algoritmo no se dañe al retroceder?

  
    def forward_check(var: str, assignment: dict[str, str]) -> bool:
        for neighbor in csp.get_neighbors(var):
            if neighbor in assignment:
                continue

            new_domain = [
                value
                for value in csp.domains[neighbor]
                if csp.is_consistent(neighbor, value, assignment)
            ]
            csp.domains[neighbor] = new_domain

            if not csp.domains[neighbor]:
                return False

        return True

    def backtrack(assignment: dict[str, str]) -> dict[str, str] | None:
        if csp.is_complete(assignment):
            return assignment.copy()

        unassigned = csp.get_unassigned_variables(assignment)
        var = unassigned[0]

        for value in csp.domains[var][:]:
            if csp.is_consistent(var, value, assignment):
                saved_domains = {v: csp.domains[v][:] for v in csp.variables}

                csp.assign(var, value, assignment)

                if forward_check(var, assignment):
                    result = backtrack(assignment)
                    if result is not None:
                        return result

                csp.unassign(var, assignment)
                csp.domains = saved_domains

        return None

    return backtrack({})
  
  

def backtracking_ac3(csp: DroneAssignmentCSP) -> dict[str, str] | None:
    """
    Backtracking search with AC-3 arc consistency.

    Tips:
    - AC-3 enforces arc consistency: for every pair of constrained variables (Xi, Xj), every value
      in Xi's domain must have at least one supporting value in Xj's domain.
    - Run AC-3 before starting backtracking to reduce domains globally.
    - After each assignment, run AC-3 on arcs involving the assigned variable's neighbors.
    - If AC-3 empties any domain, the current assignment is inconsistent - backtrack.
    - You can create helper functions such as:
      - a values_compatible function to check if two variable-value pairs are consistent with the constraints.
      - a revise function that removes unsupported values from one variable's domain.
      - an ac3 function that manages the queue of arcs to check and calls revise.
      - a backtrack function that integrates AC-3 into the search process.
    """
    # TODO: Implement your code here
     #def revise(xi: str, xj: str) -> bool:
      #  revised = False
       # new_domain = []

        #for vi in csp.domains[xi]:
         #   valid = False
          #  for vj in csp.domains[xj]:
           #     temp_assignment = {xi: vi}
            #    if csp.is_consistent(xj, vj, temp_assignment):
             #       valid = True
              #      break

          #  if valid:
           #     new_domain.append(vi)
           # else:
             #   revised = True

      #  csp.domains[xi] = new_domain
       # return revised

    #def ac3() -> bool:
     #   queue = []
      #  for xi in csp.variables:
       #     for xj in csp.get_neighbors(xi):
        #        queue.append((xi, xj))

      #  while queue:
       #     xi, xj = queue.pop(0)

            #if revise(xi, xj):
             #   if len(csp.domains[xi]) == 0:
              #      return False

               # for xk in csp.get_neighbors(xi):
                #    if xk != xj:
                 #       queue.append((xk, xi))

     #   return True

   # def backtrack(assignment: dict[str, str]) -> dict[str, str] | None:
    #    if csp.is_complete(assignment):
     #       return assignment.copy()

     #   unassigned = csp.get_unassigned_variables(assignment)
      #  var = unassigned[0]

       # for value in csp.domains[var]:
        #    if csp.is_consistent(var, value, assignment):
         #       csp.assign(var, value, assignment)

               # result = backtrack(assignment)
                #if result is not None:
                  #  return result

               # csp.unassign(var, assignment)

       # return None

   # if not ac3():
    #    return None

    #return backtrack({})
    ##############################
    # Promt que envio
    ##############################
    #ChaAAat, quise hacer una primera versión de AC-3 para reducir dominios antes de empezar 
    # el backtracking, pero no estoy seguro de si la integración con la búsqueda recursiva
    # está bien hecha. nosee me puedes decir qué le falta para que realmente use consistencia 
    # de arcos durante la búsqueda y no solo al inicio?
    
    def values_compatible(
        xi: str,
        vi: str,
        xj: str,
        vj: str,
        assignment: dict[str, str],
    ) -> bool:
        temp_assignment = assignment.copy()
        temp_assignment[xi] = vi
        return csp.is_consistent(xj, vj, temp_assignment)

    def revise(xi: str, xj: str, assignment: dict[str, str]) -> bool:
        revised = False
        new_domain: list[str] = []

        for vi in csp.domains[xi]:
            supported = any(
                values_compatible(xi, vi, xj, vj, assignment)
                for vj in csp.domains[xj]
            )
            if supported:
                new_domain.append(vi)
            else:
                revised = True

        if revised:
            csp.domains[xi] = new_domain

        return revised

    def ac3(queue: deque[tuple[str, str]], assignment: dict[str, str]) -> bool:
        while queue:
            xi, xj = queue.popleft()

            if revise(xi, xj, assignment):
                if not csp.domains[xi]:
                    return False

                for xk in csp.get_neighbors(xi):
                    if xk != xj:
                        queue.append((xk, xi))

        return True

    def backtrack(assignment: dict[str, str]) -> dict[str, str] | None:
        if csp.is_complete(assignment):
            return assignment.copy()

        unassigned = csp.get_unassigned_variables(assignment)
        var = unassigned[0]

        for value in csp.domains[var][:]:
            if csp.is_consistent(var, value, assignment):
                saved_domains = {v: csp.domains[v][:] for v in csp.variables}

                csp.assign(var, value, assignment)
                csp.domains[var] = [value]

                queue = deque((neighbor, var) for neighbor in csp.get_neighbors(var))

                if ac3(queue, assignment):
                    result = backtrack(assignment)
                    if result is not None:
                        return result

                csp.unassign(var, assignment)
                csp.domains = saved_domains

        return None

    initial_domains = {v: csp.domains[v][:] for v in csp.variables}
    initial_queue = deque(
        (xi, xj)
        for xi in csp.variables
        for xj in csp.get_neighbors(xi)
    )

    if not ac3(initial_queue, {}):
        csp.domains = initial_domains
        return None

    result = backtrack({})
    if result is None:
        csp.domains = initial_domains

    return result


def backtracking_mrv_lcv(csp: DroneAssignmentCSP) -> dict[str, str] | None:
    """
    Backtracking with Forward Checking + MRV + LCV.

    Tips:
    - Combine the techniques from backtracking_fc, mrv_heuristic, and lcv_heuristic.
    - MRV (Minimum Remaining Values): Select the unassigned variable with the fewest legal values.
      Tie-break by degree: prefer the variable with the most unassigned neighbors.
    - LCV (Least Constraining Value): When ordering values for a variable, prefer
      values that rule out the fewest choices for neighboring variables.
    - Use csp.get_num_conflicts(var, value, assignment) to count how many values would be ruled out for neighbors if var=value is assigned.
    """
    # TODO: Implement your code here (BONUS)
    
    #def select_unassigned_variable(assignment: dict[str, str]) -> str:
      #  unassigned = csp.get_unassigned_variables(assignment)
     #   return min(unassigned, key=lambda var: len(csp.domains[var]))

    #def order_domain_values(var: str, assignment: dict[str, str]) -> list[str]:
    #    return sorted(
    #        csp.domains[var],
    #        key=lambda value: csp.get_num_conflicts(var, value, assignment)
    #    )

    #def forward_check(var: str, assignment: dict[str, str]) -> bool:
    #    for neighbor in csp.get_neighbors(var):
    #        if neighbor in assignment:
     #           continue

     #       valid_values = []
     #       for value in csp.domains[neighbor]:
     #           if csp.is_consistent(neighbor, value, assignment):
     #               valid_values.append(value)

    #        csp.domains[neighbor] = valid_values

    #        if len(csp.domains[neighbor]) == 0:
    #            return False

     #   return True

    #def backtrack(assignment: dict[str, str]) -> dict[str, str] | None:
    #    if csp.is_complete(assignment):
    #        return assignment.copy()

    #    var = select_unassigned_variable(assignment)

    #    for value in order_domain_values(var, assignment):
     #       if csp.is_consistent(var, value, assignment):
    #            csp.assign(var, value, assignment)

    #            if forward_check(var, assignment):
    #                result = backtrack(assignment)
    #                if result is not None:
    #                    return result

    #            csp.unassign(var, assignment)

   #     return None

    #return backtrack({})
    
    
    ########################
    #PROMPT QUE ENVIE
    ########################
    #Chattt, esta fue mi primera versión para combinar Forward Checking con MRV y LCV,
    # pero creo que las heurísticas todavía están muy básicas y puede que esté dañando 
    # los dominios al retroceder. ¿Me ayudas a revisar qué debería ajustar para que MRV y 
    # LCV estén mejor implementadas y la búsqueda sea más correcta y eficiente?
  
    def select_unassigned_variable(assignment: dict[str, str]) -> str:
        unassigned = csp.get_unassigned_variables(assignment)

        def sort_key(var: str) -> tuple[int, int]:
            legal_values = sum(
                1
                for value in csp.domains[var]
                if csp.is_consistent(var, value, assignment)
            )
            unassigned_neighbors = sum(
                1
                for neighbor in csp.get_neighbors(var)
                if neighbor not in assignment
            )
            return (legal_values, -unassigned_neighbors)

        return min(unassigned, key=sort_key)

    def order_domain_values(var: str, assignment: dict[str, str]) -> list[str]:
        legal_values = [
            value
            for value in csp.domains[var]
            if csp.is_consistent(var, value, assignment)
        ]
        return sorted(
            legal_values,
            key=lambda value: csp.get_num_conflicts(var, value, assignment),
        )

    def forward_check(var: str, assignment: dict[str, str]) -> bool:
        for neighbor in csp.get_neighbors(var):
            if neighbor in assignment:
                continue

            new_domain = [
                value
                for value in csp.domains[neighbor]
                if csp.is_consistent(neighbor, value, assignment)
            ]
            csp.domains[neighbor] = new_domain

            if not csp.domains[neighbor]:
                return False

        return True

    def backtrack(assignment: dict[str, str]) -> dict[str, str] | None:
        if csp.is_complete(assignment):
            return assignment.copy()

        var = select_unassigned_variable(assignment)

        for value in order_domain_values(var, assignment):
            if csp.is_consistent(var, value, assignment):
                saved_domains = {v: csp.domains[v][:] for v in csp.variables}

                csp.assign(var, value, assignment)

                if forward_check(var, assignment):
                    result = backtrack(assignment)
                    if result is not None:
                        return result

                csp.unassign(var, assignment)
                csp.domains = saved_domains

        return None

    return backtrack({})
