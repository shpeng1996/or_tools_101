"""第 05 課 練習題參考解答：AOI 巡檢 TSP，含「P5 必須第一個檢」變化。

執行： .venv/bin/python solutions/05_solution.py
"""

import math
from ortools.constraint_solver import pywrapcp, routing_enums_pb2

coords = [(0, 0), (1, 4), (4, 5), (7, 4), (8, 1), (5, 0), (3, 2), (6, 6), (2, 6)]
labels = ["home", "A", "B", "C", "D", "E", "F", "G", "H"]
n = len(coords)


def dist(a, b):
    return int(round(math.hypot(coords[a][0] - coords[b][0],
                                coords[a][1] - coords[b][1]) * 10))


def solve(first_node=None):
    manager = pywrapcp.RoutingIndexManager(n, 1, 0)
    routing = pywrapcp.RoutingModel(manager)

    def transit(i, j):
        return dist(manager.IndexToNode(i), manager.IndexToNode(j))

    t = routing.RegisterTransitCallback(transit)
    routing.SetArcCostEvaluatorOfAllVehicles(t)

    if first_node is not None:
        # 讓 depot 的下一站固定是指定節點
        routing.solver().Add(
            routing.NextVar(routing.Start(0)) == manager.NodeToIndex(first_node))

    params = pywrapcp.DefaultRoutingSearchParameters()
    params.first_solution_strategy = routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    params.local_search_metaheuristic = routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
    params.time_limit.FromSeconds(2)
    sol = routing.SolveWithParameters(params)

    index = routing.Start(0)
    route = []
    while not routing.IsEnd(index):
        route.append(manager.IndexToNode(index))
        index = sol.Value(routing.NextVar(index))
    route.append(manager.IndexToNode(index))
    return route, sol.ObjectiveValue() / 10


if __name__ == "__main__":
    r1, d1 = solve()
    print("最短巡檢：", " → ".join(labels[i] for i in r1), " 距離", d1)
    # P5 = index 5 = 節點 "E"，要求第一個檢
    r2, d2 = solve(first_node=5)
    print("E 先檢  ：", " → ".join(labels[i] for i in r2), " 距離", d2)
