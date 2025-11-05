import numpy as np
from dataclasses import dataclass
from typing import Dict

@dataclass
class CameraProfile:
    """相机配置"""
    sensor_width_mm: float
    sensor_height_mm: float
    res_x: int
    res_y: int
    focal_length_mm: float

# Matrice 4T 相机配置
CAMERA_PROFILES = {
    'wide': CameraProfile(
        sensor_width_mm=9.6,
        sensor_height_mm=7.2,
        res_x=8064,
        res_y=6048,
        focal_length_mm=24
    ),
    'medium_tele': CameraProfile(
        sensor_width_mm=9.6,
        sensor_height_mm=7.2,
        res_x=8064,
        res_y=6048,
        focal_length_mm=70
    ),
    'tele': CameraProfile(
        sensor_width_mm=12.8,
        sensor_height_mm=9.6,
        res_x=8192,
        res_y=6144,
        focal_length_mm=168
    )
}

class CameraModel:
    """相机模型：精确计算GSD和覆盖范围"""
    
    def __init__(self, profile: CameraProfile):
        self.profile = profile
    
    def compute_pixel_size_um(self, axis: str = 'width') -> float:
        """
        计算像素物理尺寸（µm）
        
        公式：p_µm = (S_mm × 1000) / res_px
        """
        if axis == 'width':
            return (self.profile.sensor_width_mm * 1000) / self.profile.res_x
        else:
            return (self.profile.sensor_height_mm * 1000) / self.profile.res_y
    
    def gsd_to_height(self, desired_gsd_cm: float) -> float:
        """
        从GSD计算飞行高度（m）
        
        公式：H(m) = (GSD_cm / 0.1) × (f_mm / p_µm)
        """
        pixel_size_um = self.compute_pixel_size_um('width')
        height = (desired_gsd_cm / 0.1) * (self.profile.focal_length_mm / pixel_size_um)
        return height
    
    def height_to_gsd(self, height_m: float) -> float:
        """
        从高度计算GSD（cm/pixel）
        
        公式：GSD_cm = H_m × (p_µm / f_mm) × 0.1
        """
        pixel_size_um = self.compute_pixel_size_um('width')
        gsd = height_m * (pixel_size_um / self.profile.focal_length_mm) * 0.1
        return gsd
    
    def footprint_at_height(
        self, 
        height_m: float, 
        pitch_deg: float = -90
    ) -> Dict[str, float]:
        """
        计算地面覆盖范围（m）
        
        使用视场角公式：
        - HFOV = 2 × arctan(sensor_width / (2 × focal_length))
        - VFOV = 2 × arctan(sensor_height / (2 × focal_length))
        - 覆盖宽度 = 2 × H × tan(HFOV/2)
        - 覆盖高度 = 2 × H × tan(VFOV/2)
        """
        hfov_rad = 2 * np.arctan(self.profile.sensor_width_mm / (2 * self.profile.focal_length_mm))
        vfov_rad = 2 * np.arctan(self.profile.sensor_height_mm / (2 * self.profile.focal_length_mm))
        
        # 垂直向下（pitch = -90度）
        if abs(pitch_deg + 90) < 1:
            width = 2 * height_m * np.tan(hfov_rad / 2)
            height = 2 * height_m * np.tan(vfov_rad / 2)
        else:
            # 倾斜情况（简化近似）
            pitch_rad = np.radians(pitch_deg)
            width = 2 * height_m * np.tan(hfov_rad / 2) / abs(np.cos(pitch_rad))
            height = 2 * height_m * np.tan(vfov_rad / 2) / abs(np.cos(pitch_rad))
        
        return {'width': width, 'height': height}