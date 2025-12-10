import cv2
import numpy as np
import glob
import os
import argparse
import random
import math

def get_noise(img, value=10):
    """
    生成噪声图层，用于进一步生成雨线。
    value 为强度基准，数值越大雨点越多。
    """
    h, w = img.shape[0:2]
    noise = np.random.uniform(0, 256, (h, w)).astype(np.float32)
    v = float(value) * 0.01
    noise[noise < (256 - v)] = 0
    k = np.array([[0, 0.1, 0],
                  [0.1, 8, 0.1],
                  [0.1, 0, 0.1]])
    noise = cv2.filter2D(noise, -1, k)
    return noise

def _odd_kernel(k):
    k = max(1, int(k))
    if k % 2 == 0:
        k += 1
    return k

def rain_blur(noise, length=10, angle=0, w=1):
    """把噪声经旋转对角核与高斯模糊处理，得到线状雨条层。"""
    length = max(3, int(length))
    w = max(1, int(w))
    try:
        trans = cv2.getRotationMatrix2D((length / 2, length / 2), angle - 45, 1 - length / 100.0)
        dig = np.diag(np.ones(length)).astype(np.float32)
        k = cv2.warpAffine(dig, trans, (length, length))
        gk = _odd_kernel(w)
        k = cv2.GaussianBlur(k, (gk, gk), 0)
        blurred = cv2.filter2D(noise, -1, k)
        cv2.normalize(blurred, blurred, 0, 255, cv2.NORM_MINMAX)
        blurred = np.array(blurred, dtype=np.uint8)
        return blurred
    except Exception:
        # 出错时返回简单阈值噪声
        tmp = (noise > np.mean(noise)).astype(np.uint8) * 255
        return tmp

def blend_rain(img, rain_layer, mode='alpha', alpha=0.5):
    """多种混合模式：alpha（自定义）、add、screen。"""
    rain = np.expand_dims(rain_layer, 2).astype(np.float32)
    rain = np.repeat(rain, 3, 2)
    img_f = img.astype(np.float32)
    alpha = float(alpha)
    if mode == 'alpha':
        beta = alpha
        res = img_f * (255.0 - rain) / 255.0 + beta * rain
        return np.clip(res, 0, 255).astype(np.uint8)
    elif mode == 'add':
        res = cv2.addWeighted(img_f, 1.0 - alpha, rain, alpha, 0)
        return np.clip(res, 0, 255).astype(np.uint8)
    elif mode == 'screen':
        screen = 255.0 - (255.0 - img_f) * (255.0 - rain) / 255.0
        res = img_f * (1 - alpha) + screen * alpha
        return np.clip(res, 0, 255).astype(np.uint8)
    else:
        res = cv2.addWeighted(img_f, 1.0 - alpha, rain, alpha, 0)
        return np.clip(res, 0, 255).astype(np.uint8)


def apply_lens_blur(img, strength=0.0):
    """对整图应用高斯模糊作为简易镜头模糊。strength 越大模糊越强。"""
    try:
        s = float(strength)
    except Exception:
        return img
    if s <= 0.01:
        return img
    k = _odd_kernel(max(1, int(round(s * 3))))
    return cv2.GaussianBlur(img, (k, k), 0)

def get_scale_factor(img_shape):
    h, w = img_shape[:2]
    base_h, base_w = 1024, 1024
    scale_h = float(h) / base_h
    scale_w = float(w) / base_w
    scale_factor = math.sqrt(scale_h * scale_w)
    return scale_factor

def process(img_name, out_dir, noise_base, rain_len_base, rain_angle, rain_thickness_base, alpha,
            layers=1, blend_mode='alpha', lens_blur=0.0, seed=None, jitter=0.2):
    if seed is not None:
        np.random.seed(seed)
        random.seed(seed)
    img = cv2.imread(img_name)
    if img is None:
        return
    os.makedirs(out_dir, exist_ok=True)
    scale_factor = get_scale_factor(img.shape)
    final = img.copy().astype(np.uint8)
    h, w = img.shape[:2]
    # 按层合成，从背景到前景
    for i in range(layers):
        t = 0 if layers <= 1 else (i / (layers - 1))
        # 背景层较弱，前景层较强
        layer_noise = int(max(1, noise_base * scale_factor * (0.6 + 0.8 * t)))
        # 根据 jitter 控制抖动幅度（例如 jitter=0.2 表示 0.8-1.2）
        j = float(jitter) if jitter is not None else 0.2
        if j < 0:
            j = 0.0
        rand_factor = random.uniform(1.0 - j, 1.0 + j)
        layer_len = int(max(3, rain_len_base * scale_factor * (0.8 + 0.8 * t) * rand_factor))
        layer_thickness = int(max(1, rain_thickness_base * scale_factor * (0.6 + 0.8 * t) * rand_factor))
        # 对角度按同一随机因子抖动（保留符号）
        angle_variation = float(rain_angle) * rand_factor
        noise_map = get_noise(img, value=layer_noise)
        rain_layer = rain_blur(noise_map, length=layer_len, angle=angle_variation, w=layer_thickness)
        layer_alpha = float(alpha) * (0.6 + 0.4 * t)
        final = blend_rain(final, rain_layer, mode=blend_mode, alpha=layer_alpha)
    if lens_blur and float(lens_blur) > 0.01:
        final = apply_lens_blur(final, float(lens_blur))
    out_path = os.path.join(out_dir, os.path.basename(img_name))
    cv2.imwrite(out_path, final)

def main():
    parser = argparse.ArgumentParser(description='增强型雨层合成脚本')
    parser.add_argument('--input_dir', type=str, default='C:\\Users\\26799\\CodeProjects\\HQ-RAIN-main\\img\\*.png')
    parser.add_argument('--output_dir', type=str, default='C:\\Users\\26799\\CodeProjects\\HQ-RAIN-main\\rain\\')
    parser.add_argument('--noise', type=int, default=700, help='基准噪声强度（1080P）')
    parser.add_argument('--rain_len', type=int, default=10, help='基准雨线长度（像素，1080P）')
    parser.add_argument('--rain_angle', type=float, default=20.0, help='雨线角度，度')
    parser.add_argument('--rain_thickness', type=int, default=8, help='基准雨线厚度（像素，1080P）')
    parser.add_argument('--alpha', type=float, default=0.5, help='融合强度 0-1')
    parser.add_argument('--blend_mode', type=str, default='alpha', choices=['alpha', 'add', 'screen'], help='混合模式')
    parser.add_argument('--layers', type=int, default=1, help='雨层数量（建议 1-4）')
    parser.add_argument('--lens_blur', type=float, default=0.0, help='镜头模糊强度（0 无）')
    parser.add_argument('--seed', type=int, default=None, help='随机种子（可复现）')
    parser.add_argument('--jitter', type=float, default=0.2, help='参数抖动幅度（例如 0.2 表示 rain_len/angle/thickness 在 0.8-1.2 之间随机）')
    config = parser.parse_args()

    for file in glob.glob(config.input_dir):
        process(img_name=file,
                out_dir=config.output_dir,
                noise_base=config.noise,
                rain_len_base=config.rain_len,
                rain_angle=config.rain_angle,
                rain_thickness_base=config.rain_thickness,
                alpha=config.alpha,
                layers=max(1, config.layers),
                blend_mode=config.blend_mode,
            lens_blur=config.lens_blur,
            seed=config.seed,
            jitter=config.jitter)
    print('生成完成: 输出目录 ->', config.output_dir)

if __name__ == '__main__':
    main()
