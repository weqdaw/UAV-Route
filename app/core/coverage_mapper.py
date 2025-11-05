import numpy as np
from shapely.geometry import Polygon, Point
from typing import List, Dict, Set
from .camera_model import CameraModel
from ..utils.coordinates import meters_to_degrees
from ..utils.geometry import point_in_polygon

def create_cells(
    polygon_coords: List[Dict[str, float]],
    cell_size_m: float  # cell尺寸（米）
) -> List[Dict]:
    """
    将多边形离散化为cells
    
    算法：
    1. 计算参考纬度（用于坐标转换）
    2. 将cell_size_m转换为度
    3. 在包围盒内生成网格
    4. 过滤多边形内的cells
    """
    poly = Polygon([(p['lng'], p['lat']) for p in polygon_coords])
    bounds = poly.bounds
    
    # 计算参考纬度
    ref_lat = (bounds[1] + bounds[3]) / 2
    cell_size_deg = meters_to_degrees(cell_size_m, ref_lat)
    
    cells = []
    cell_id = 0
    
    min_x, min_y, max_x, max_y = bounds
    
    x = min_x
    while x <= max_x:
        y = min_y
        while y <= max_y:
            if point_in_polygon(x, y, poly):
                cells.append({
                    'id': cell_id,
                    'center_lng': x,
                    'center_lat': y,
                    'area': cell_size_m ** 2  # 平方米
                })
                cell_id += 1
            y += cell_size_deg
        x += cell_size_deg
    
    return cells

def compute_coverage_matrix(
    candidates: List[Dict],
    cells: List[Dict],
    camera_model: CameraModel,
    height_m: float
) -> Dict[int, Set[int]]:
    """
    计算覆盖矩阵：每个候选点覆盖哪些cells
    
    算法：
    1. 计算覆盖半径（footprint的对角线一半）
    2. 对每个候选点，计算与所有cells的距离
    3. 如果距离 <= 覆盖半径，则标记为覆盖
    """
    footprint = camera_model.footprint_at_height(height_m)
    footprint_radius = np.sqrt(
        (footprint['width']/2)**2 + (footprint['height']/2)**2
    )  # 覆盖半径（米）
    
    coverage_map = {}
    
    for candidate in candidates:
        candidate_id = candidate['id']
        candidate_point = Point(candidate['lng'], candidate['lat'])
        covered_cells = set()
        
        for cell in cells:
            cell_point = Point(cell['center_lng'], cell['center_lat'])
            
            # 计算距离（度）
            distance_deg = candidate_point.distance(cell_point)
            
            # 转换为米
            lat = cell['center_lat']
            distance_m = distance_deg * 111000 * np.cos(np.radians(lat))
            
            if distance_m <= footprint_radius:
                covered_cells.add(cell['id'])
        
        coverage_map[candidate_id] = covered_cells
    
    return coverage_map