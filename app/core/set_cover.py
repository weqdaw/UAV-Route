from typing import List, Dict, Set

def greedy_set_cover(
    coverage_map: Dict[int, Set[int]],
    cells: List[Dict]
) -> List[int]:
    """
    贪心集合覆盖算法
    
    算法步骤：
    1. 初始化未覆盖cells集合
    2. 迭代：每次选择覆盖最多未覆盖cells的候选点
    3. 更新未覆盖集合
    4. 直到所有cells被覆盖或无法继续
    """
    uncovered = set(cell['id'] for cell in cells)
    selected = []
    coverage_map_copy = {k: v.copy() for k, v in coverage_map.items()}
    
    iteration = 0
    max_iterations = len(cells)  # 防止无限循环
    
    while uncovered and iteration < max_iterations:
        best_candidate = None
        best_gain = 0
        
        # 找到覆盖最多未覆盖cells的候选点
        for candidate_id, covered_cells in coverage_map_copy.items():
            if candidate_id in selected:
                continue
            
            # 计算gain：覆盖的未覆盖cells数量
            gain = len(covered_cells & uncovered)
            
            if gain > best_gain:
                best_gain = gain
                best_candidate = candidate_id
        
        if best_candidate is None or best_gain == 0:
            break  # 无法继续覆盖
        
        # 选择该候选点
        selected.append(best_candidate)
        uncovered -= coverage_map_copy[best_candidate]
        iteration += 1
    
    return selected