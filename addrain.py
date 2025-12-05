import cv2
import numpy as np
import glob
import os
import argparse
import random
import math

def get_noise(img, value=10):
    """
    为输入图像生成噪声效果。

    Args:
        img: 输入图像，numpy数组格式
        value (int, optional): 噪声强度值，默认为10。数值越大，噪声越明显

    Returns:
        numpy.ndarray: 生成的噪声图像，与输入图像具有相同的尺寸

    Process:
        1. 生成与输入图像相同尺寸的随机噪声矩阵
        2. 根据value值调整噪声强度
        3. 使用特定卷积核进行滤波处理，使噪声更加自然
    """
    noise = np.random.uniform(0, 256, img.shape[0:2])
    v = value * 0.01
    noise[np.where(noise < (256 - v))] = 0
    k = np.array([[0, 0.1, 0],
                  [0.1, 8, 0.1],
                  [0, 0.1, 0]])
    noise = cv2.filter2D(noise, -1, k)
    return noise

def rain_blur(noise, length=10, angle=0, w=1):
    trans = cv2.getRotationMatrix2D((length / 2, length / 2), angle - 45, 1 - length / 100.0)
    dig = np.diag(np.ones(length))  
    k = cv2.warpAffine(dig, trans, (length, length))  
    k = cv2.GaussianBlur(k, (w, w), 0) 
    blurred = cv2.filter2D(noise, -1, k) 
    cv2.normalize(blurred, blurred, 0, 255, cv2.NORM_MINMAX)
    blurred = np.array(blurred, dtype=np.uint8)
    return blurred

def alpha_rain(rain, img, img_name, out_dir, beta=0.8):
    rain = np.expand_dims(rain, 2)
    rain_result = img.copy()  
    rain = np.array(rain, dtype=np.float32)  
    rain_result[:, :, 0] = rain_result[:, :, 0] * (255 - rain[:, :, 0]) / 255.0 + beta * rain[:, :, 0]
    rain_result[:, :, 1] = rain_result[:, :, 1] * (255 - rain[:, :, 0]) / 255 + beta * rain[:, :, 0]
    rain_result[:, :, 2] = rain_result[:, :, 2] * (255 - rain[:, :, 0]) / 255 + beta * rain[:, :, 0]
    cv2.imwrite(os.path.join(out_dir, os.path.basename(img_name)), rain_result)

def add_rain(rain, img, img_name, out_dir, alpha=0.9):
    rain = np.expand_dims(rain,2)
    rain = np.repeat(rain,3,2)
    rain_result = cv2.addWeighted(img,alpha,rain,1-alpha,1)
    cv2.imwrite(os.path.join(out_dir, os.path.basename(img_name)), rain_result)

# 新增：计算图像的相对尺度因子（以1080P为基准）
def get_scale_factor(img_shape):
    h, w = img_shape[:2]
    # 基准分辨率：1920x1080（1080P），计算当前图像与基准的比例
    base_h, base_w = 1024, 1024
    # 取宽高比例的均值，避免拉伸导致的尺度偏差
    scale_h = h / base_h
    scale_w = w / base_w
    scale_factor = math.sqrt(scale_h * scale_w)  # 面积比例的平方根（线性尺度）
    return scale_factor

def process(img_name, out_dir, noise_base, rain_len_base, rain_angle, rain_thickness_base, alpha):
    img = cv2.imread(img_name)
    # 1. 获取图像尺度因子
    scale_factor = get_scale_factor(img.shape)
    
    # 2. 动态调整参数（基于尺度因子）
    # 噪声值：尺度越大（图像分辨率越高），噪声值按比例增大，保证雨雾密度一致
    noise = int(noise_base * scale_factor)
    # 雨线长度：分辨率越高，雨线像素长度按比例增加，保证视觉长度一致
    rain_len = int(rain_len_base * scale_factor)
    # 雨线厚度：分辨率越高，厚度按比例增加，保证雾感粒度一致
    rain_thickness = max(3, int(rain_thickness_base * scale_factor))  # 最小厚度3，避免过细
    # 角度/alpha：无需尺度调整（角度是视觉方向，alpha是融合度，与分辨率无关）
    
    # 3. 原有逻辑（使用动态调整后的参数）
    noise_map = get_noise(img, value=noise)
    rain = rain_blur(noise_map, length=rain_len, angle=rain_angle, w=rain_thickness)
    alpha_rain(rain, img, img_name, out_dir, beta=alpha)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="dataset")
    parser.add_argument("--input_dir", type=str, default='C:\\Users\\26799\\CodeProjects\\HQ-RAIN-main\\img\\*.png')
    parser.add_argument("--output_dir", type=str, default='C:\\Users\\26799\\CodeProjects\\HQ-RAIN-main\\rain\\')
    parser.add_argument("--noise", type=int, default=700)  # 基准噪声（1080P）
    parser.add_argument("--rain_len", type=int, default=10) # 基准雨线长度（1080P）
    parser.add_argument("--rain_angle", type=int, default=20)
    parser.add_argument("--rain_thickness", type=int, default=8) # 基准厚度（1080P）
    parser.add_argument("--alpha", type=float, default=0.5) # 基准融合度（1080P）

    config = parser.parse_args()

    for file in glob.glob(config.input_dir):
        # # 生成基准参数（雨雾效果的基础值，1080P下的最优值）
        # noise_base = random.randint(600, 1000)    # 1080P基准噪声
        # rain_len_base = random.randint(5, 15)    # 1080P基准雨线长度
        # rain_angle = random.randint(-30, 30)     # 角度无需基准，直接随机
        # rain_thickness_base = 3 #random.randint(7, 9) # 1080P基准厚度
        # alpha = 0.8       # 融合度无需基准
        
        # 传入基准参数，在process内部自适应尺度
        process(img_name = file,
                out_dir = config.output_dir,
                noise_base = config.noise,
                rain_len_base = config.rain_len,
                rain_angle = config.rain_angle,
                rain_thickness_base = config.rain_thickness,
                alpha = config.alpha)
    print("完成去雨!")