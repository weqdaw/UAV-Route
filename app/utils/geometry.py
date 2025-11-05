import numpy as np
from shapely.geometry import Polygon, Point
from typing import List, Dict

def point_in_polygon(x: float, y: float, polygon: Polygon) -> bool:
    """射线法判断点是否在多边形内"""
    point = Point(x, y)
    return polygon.contains(point) or polygon.touches(point)

def polygon_area(polygon: Polygon) -> float:
    """计算多边形面积（平方米，近似）"""
    # Shapely计算的是度²，需要转换为米²
    bounds = polygon.bounds
    center_lat = (bounds[1] + bounds[3]) / 2
    area_deg2 = polygon.area
    # 转换为平方米（近似）
    area_m2 = area_deg2 * (111000 ** 2) * (np.cos(np.radians(center_lat)) ** 2)
    return area_m2

def get_polygon_bounds(polygon: Polygon) -> Dict:
    """获取多边形包围盒"""
    bounds = polygon.bounds  # (minx, miny, maxx, maxy)
    return {
        'min_lng': bounds[0],
        'min_lat': bounds[1],
        'max_lng': bounds[2],
        'max_lat': bounds[3]
    }