import numpy as np
from typing import List, Dict

def lnglat_to_meters_approx(lng: float, lat: float, ref_lng: float, ref_lat: float) -> tuple:
    """
    将经纬度转换为局部米制坐标（近似）
    
    近似公式（小范围区域）：
    - 1度纬度 ≈ 111,000 米
    - 1度经度 ≈ 111,000 × cos(纬度) 米
    """
    dy = (lat - ref_lat) * 111000  # 南北方向（米）
    dx = (lng - ref_lng) * 111000 * np.cos(np.radians(ref_lat))  # 东西方向（米）
    return dx, dy

def meters_to_lnglat_approx(x: float, y: float, ref_lng: float, ref_lat: float) -> tuple:
    """米制坐标转回经纬度"""
    lat = ref_lat + y / 111000
    lng = ref_lng + x / (111000 * np.cos(np.radians(ref_lat)))
    return lng, lat

def meters_to_degrees(meters: float, lat: float) -> float:
    """米转换为度（经度方向）"""
    return meters / (111000 * np.cos(np.radians(lat)))

def degrees_to_meters(degrees: float, lat: float) -> float:
    """度转换为米（经度方向）"""
    return degrees * 111000 * np.cos(np.radians(lat))