# route/app/core/tsp_solver.py
import numpy as np
from typing import List, Dict
try:
    from ortools.constraint_solver import routing_enums_pb2
    from ortools.constraint_solver import pywrapcp
    ORTOOLS_AVAILABLE = True
except ImportError:
    ORTOOLS_AVAILABLE = False

def compute_distance_matrix(points: List[Dict[str, float]]) -> np.ndarray:
    """
    计算距离矩阵（度）
    
    使用欧氏距离：d = sqrt((lng1-lng2)² + (lat1-lat2)²)
    """
    n = len(points)
    distance_matrix = np.zeros((n, n))
    
    for i in range(n):
        for j in range(i + 1, n):
            dx = points[i]['lng'] - points[j]['lng']
            dy = points[i]['lat'] - points[j]['lat']
            dist = np.sqrt(dx**2 + dy**2)
            distance_matrix[i][j] = dist
            distance_matrix[j][i] = dist
    
    return distance_matrix

def solve_tsp_ortools(points: List[Dict[str, float]]) -> List[int]:
    """使用OR-Tools求解TSP"""
    if not ORTOOLS_AVAILABLE:
        return nearest_neighbor_tsp(points)
    
    if len(points) <= 2:
        return list(range(len(points)))
    
    # 计算距离矩阵
    distance_matrix = compute_distance_matrix(points)
    
    # 转换为整数（OR-Tools需要整数）
    distance_matrix = (distance_matrix * 1000000).astype(int)  # 放大100万倍
    
    # 创建路由模型
    manager = pywrapcp.RoutingIndexManager(len(points), 1, 0)
    routing = pywrapcp.RoutingModel(manager)
    
    def distance_callback(from_index, to_index):
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        return distance_matrix[from_node][to_node]
    
    transit_callback_index = routing.RegisterTransitCallback(distance_callback)
    routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
    
    # 设置搜索参数
    search_parameters = pywrapcp.DefaultRoutingSearchParameters()
    search_parameters.first_solution_strategy = (
        routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    )
    search_parameters.local_search_metaheuristic = (
        routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
    )
    search_parameters.time_limit.seconds = 5  # 5秒超时
    
    # 求解
    solution = routing.SolveWithParameters(search_parameters)
    
    if solution:
        index = routing.Start(0)
        route = []
        while not routing.IsEnd(index):
            route.append(manager.IndexToNode(index))
            index = solution.Value(routing.NextVar(index))
        return route
    
    # 求解失败，使用最近邻
    return nearest_neighbor_tsp(points)

def nearest_neighbor_tsp(points: List[Dict[str, float]]) -> List[int]:
    """
    最近邻TSP（简单启发式）
    
    算法：
    1. 从第一个点开始
    2. 每次选择最近的未访问点
    3. 直到所有点访问完毕
    """
    n = len(points)
    if n <= 1:
        return list(range(n))
    
    visited = [False] * n
    route = [0]
    visited[0] = True
    
    for _ in range(n - 1):
        current = route[-1]
        nearest = None
        min_dist = float('inf')
        
        for i in range(n):
            if not visited[i]:
                dx = points[i]['lng'] - points[current]['lng']
                dy = points[i]['lat'] - points[current]['lat']
                dist = np.sqrt(dx**2 + dy**2)
                
                if dist < min_dist:
                    min_dist = dist
                    nearest = i
        
        if nearest is not None:
            route.append(nearest)
            visited[nearest] = True
    
    return route

def solve_tsp(points: List[Dict[str, float]]) -> List[int]:
    """TSP求解入口"""
    if ORTOOLS_AVAILABLE:
        return solve_tsp_ortools(points)
    else:
        return nearest_neighbor_tsp(points)