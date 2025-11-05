from typing import List, Dict, Optional
from .camera_model import CameraModel, CAMERA_PROFILES
from .candidate_generator import generate_grid_candidates
from .coverage_mapper import create_cells, compute_coverage_matrix
from .set_cover import greedy_set_cover
from .tsp_solver import solve_tsp

def optimize_waypoints(
    polygon_coords: List[Dict[str, float]],
    flight_height_m: float,
    gsd_cm: Optional[float] = None,
    overlap_front: float = 0.6,
    overlap_side: float = 0.4,
    gimbal_pitch: float = -90,
    main_angle: float = 0,
    camera_mode: str = 'wide',
    use_set_cover: bool = True,
    use_tsp: bool = True,
    cell_size_factor: float = 0.5
) -> Dict:
    """
    主优化函数
    
    算法流程：
    1. 初始化相机模型
    2. 生成候选点网格
    3. （可选）集合覆盖优化
    4. （可选）TSP路径优化
    5. 返回最终航点
    """
    # 1. 初始化相机模型
    camera = CameraModel(CAMERA_PROFILES[camera_mode])
    
    # 2. 验证GSD（如果提供）
    if gsd_cm:
        computed_height = camera.gsd_to_height(gsd_cm)
        if abs(flight_height_m - computed_height) > 10:  # 允许10米误差
            print(f"警告：飞行高度 {flight_height_m}m 与GSD {gsd_cm}cm对应高度 {computed_height:.1f}m 不一致")
    
    # 3. 生成候选点
    candidates = generate_grid_candidates(
        polygon_coords,
        camera,
        flight_height_m,
        overlap_front,
        overlap_side,
        gimbal_pitch,
        main_angle
    )
    
    if not candidates:
        return {
            'waypoints': [],
            'stats': {
                'error': '无法生成候选点',
                'total_candidates': 0,
                'selected_waypoints': 0
            }
        }
    
    # 4. 集合覆盖优化（可选）
    if use_set_cover and len(candidates) > 10:
        try:
            # 创建cells
            footprint = camera.footprint_at_height(flight_height_m, gimbal_pitch)
            cell_size_m = max(footprint['width'], footprint['height']) * cell_size_factor
            cells = create_cells(polygon_coords, cell_size_m)
            
            if cells:
                # 计算覆盖矩阵
                coverage_map = compute_coverage_matrix(
                    candidates, cells, camera, flight_height_m
                )
                
                # 集合覆盖求解
                selected_ids = greedy_set_cover(coverage_map, cells)
                selected_candidates = [c for c in candidates if c['id'] in selected_ids]
            else:
                selected_candidates = candidates
        except Exception as e:
            print(f"集合覆盖优化失败，使用全部候选点: {e}")
            selected_candidates = candidates
    else:
        selected_candidates = candidates
    
    # 5. TSP路径优化（可选）
    if use_tsp and len(selected_candidates) > 2:
        try:
            ordered_indices = solve_tsp(selected_candidates)
            ordered_candidates = [selected_candidates[i] for i in ordered_indices]
        except Exception as e:
            print(f"TSP优化失败，保持原始顺序: {e}")
            ordered_candidates = selected_candidates
    else:
        ordered_candidates = selected_candidates
    
    # 6. 转换为最终航点格式
    waypoints = [{
        'lng': c['lng'],
        'lat': c['lat'],
        'height': flight_height_m,
        'pitch': c['pitch']
    } for c in ordered_candidates]
    
    # 7. 计算统计信息
    reduction_rate = 0
    if len(candidates) > 0:
        reduction_rate = 1 - len(waypoints) / len(candidates)
    
    return {
        'waypoints': waypoints,
        'stats': {
            'total_candidates': len(candidates),
            'selected_waypoints': len(waypoints),
            'reduction_rate': reduction_rate,
            'coverage_rate': 1.0  # 假设100%覆盖（可以后续添加验证）
        }
    }