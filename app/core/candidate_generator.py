import numpy as np
from shapely.geometry import Polygon, Point
from typing import List, Dict
from .camera_model import CameraModel
from ..utils.coordinates import meters_to_degrees, degrees_to_meters
from ..utils.geometry import point_in_polygon


def generate_grid_candidates(
    polygon_coords: List[Dict[str, float]],  # [{lng, lat}]
    camera_model: CameraModel,
    height_m: float,
    overlap_front: float = 0.6,  # 前向重叠率
    overlap_side: float = 0.4,    # 侧向重叠率
    gimbal_pitch: float = -90,
    main_angle: float = 0         # 主航线角度（度）
) -> List[Dict]:
    """
    生成候选航点网格
    
    算法步骤：
    1. 计算覆盖范围（Wg, Hg）
    2. 计算步长：S_forward = Hg × (1 - overlap_front), S_side = Wg × (1 - overlap_side)
    3. 构建多边形并计算包围盒
    4. 确定扫描方向（沿X或Y轴）
    5. 栅格扫描，过滤多边形内的点
    """
    # 1. 计算覆盖范围
    footprint = camera_model.footprint_at_height(height_m, gimbal_pitch)
    Wg = footprint['width']   # 侧向覆盖宽度（米）
    Hg = footprint['height']  # 前向覆盖高度（米）
    
    # 2. 计算步长（米）
    step_forward = Hg * (1 - overlap_front)
    step_side = Wg * (1 - overlap_side)
    
    # 3. 构建多边形
    poly = Polygon([(p['lng'], p['lat']) for p in polygon_coords])
    bounds = poly.bounds  # (minx, miny, maxx, maxy)
    
    # 4. 计算参考点（用于坐标转换）
    ref_lng = (bounds[0] + bounds[2]) / 2
    ref_lat = (bounds[1] + bounds[3]) / 2
    
    # 5. 将步长转换为度
    step_forward_deg = meters_to_degrees(step_forward, ref_lat)
    step_side_deg = meters_to_degrees(step_side, ref_lat)
    
    # 6. 确定扫描方向（选择较短边作为扫描方向）
    width_x = bounds[2] - bounds[0]  # 经度宽度
    width_y = bounds[3] - bounds[1]   # 纬度宽度
    along_x = width_x >= width_y
    
    candidates = []
    candidate_id = 0
    
    if along_x:
        # 沿X轴（经度）扫描
        y = bounds[1]  # 从最小纬度开始
        dir = 1  # 方向：1=正向，-1=反向
        
        while y <= bounds[3]:
            x_start = bounds[0] if dir > 0 else bounds[2]
            x_end = bounds[2] if dir > 0 else bounds[0]
            step = step_side_deg if dir > 0 else -step_side_deg
            
            x = x_start
            while (dir > 0 and x <= x_end) or (dir < 0 and x >= x_end):
                if point_in_polygon(x, y, poly):
                    candidates.append({
                        'id': candidate_id,
                        'lng': x,
                        'lat': y,
                        'pitch': gimbal_pitch
                    })
                    candidate_id += 1
                x += step
            
            y += step_forward_deg
            dir *= -1  # 蛇形扫描
    else:
        # 沿Y轴（纬度）扫描
        x = bounds[0]
        dir = 1
        
        while x <= bounds[2]:
            y_start = bounds[1] if dir > 0 else bounds[3]
            y_end = bounds[3] if dir > 0 else bounds[1]
            step = step_forward_deg if dir > 0 else -step_forward_deg
            
            y = y_start
            while (dir > 0 and y <= y_end) or (dir < 0 and y >= y_end):
                if point_in_polygon(x, y, poly):
                    candidates.append({
                        'id': candidate_id,
                        'lng': x,
                        'lat': y,
                        'pitch': gimbal_pitch
                    })
                    candidate_id += 1
                y += step
            
            x += step_side_deg
            dir *= -1
    
    return candidates