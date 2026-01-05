#!/usr/bin/env python3
"""
CIFAR-10 데이터 전처리 파이프라인
정규화, 증강, 품질 체크 적용
"""

import os
import yaml
from pathlib import Path
from PIL import Image, ImageEnhance, ImageOps
import numpy as np
import json
from tqdm import tqdm
import shutil
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from utils import set_seed, ensure_dir


def load_params():
    """params.yaml에서 파라미터 로드"""
    with open('params.yaml', 'r') as f:
        return yaml.safe_load(f)


def normalize_image(img, mean, std):
    """이미지 정규화 적용"""
    img_array = np.array(img).astype(np.float32) / 255.0
    img_array = (img_array - mean) / std
    # 저장을 위해 0-255로 다시 스케일링
    img_array = ((img_array * std + mean) * 255).clip(0, 255).astype(np.uint8)
    return Image.fromarray(img_array)


def augment_image(img, params):
    """데이터 증강 적용"""
    # 수평 뒤집기
    if params.get('horizontal_flip') and np.random.random() > 0.5:
        img = ImageOps.mirror(img)

    # 회전
    rotation = params.get('rotation_degrees', 0)
    if rotation > 0:
        angle = np.random.uniform(-rotation, rotation)
        img = img.rotate(angle, fillcolor=(128, 128, 128))

    # 밝기 조정
    brightness = params.get('brightness_factor', 0)
    if brightness > 0:
        factor = np.random.uniform(1 - brightness, 1 + brightness)
        enhancer = ImageEnhance.Brightness(img)
        img = enhancer.enhance(factor)

    # 대비 조정
    contrast = params.get('contrast_factor', 0)
    if contrast > 0:
        factor = np.random.uniform(1 - contrast, 1 + contrast)
        enhancer = ImageEnhance.Contrast(img)
        img = enhancer.enhance(factor)

    return img


def process_dataset(input_dir, output_dir, params, split_name):
    """데이터셋 분할 처리"""
    stats = {
        'total_images': 0,
        'processed_images': 0,
        'skipped_images': 0,
        'class_distribution': {}
    }

    classes = sorted([d for d in os.listdir(input_dir)
                     if os.path.isdir(os.path.join(input_dir, d)) and not d.startswith('.')])

    for class_name in classes:
        input_class_dir = os.path.join(input_dir, class_name)
        output_class_dir = os.path.join(output_dir, class_name)
        ensure_dir(output_class_dir)

        images = [f for f in os.listdir(input_class_dir)
                 if f.endswith(('.png', '.jpg', '.jpeg'))]

        # 서브셋 활성화 시
        if params['subset']['enabled']:
            sample_size = (params['subset']['train_samples_per_class']
                          if split_name == 'train'
                          else params['subset']['test_samples_per_class'])
            images = images[:sample_size]

        stats['class_distribution'][class_name] = 0

        for img_name in tqdm(images, desc=f"{split_name}/{class_name}"):
            stats['total_images'] += 1

            try:
                img_path = os.path.join(input_class_dir, img_name)
                img = Image.open(img_path).convert('RGB')

                # 품질 체크
                file_size = os.path.getsize(img_path)
                if (file_size < params['quality']['min_size'] or
                    file_size > params['quality']['max_size']):
                    stats['skipped_images'] += 1
                    continue

                # 리사이징
                if params['resize']['enabled']:
                    size = (params['resize']['width'], params['resize']['height'])
                    img = img.resize(size, Image.LANCZOS)

                # 정규화
                if params['normalize']['enabled']:
                    img = normalize_image(
                        img,
                        np.array(params['normalize']['mean']),
                        np.array(params['normalize']['std'])
                    )

                # 증강 (학습 데이터만)
                if split_name == 'train' and params['augmentation']['enabled']:
                    img = augment_image(img, params['augmentation'])

                # 저장
                output_path = os.path.join(output_class_dir, img_name)
                img.save(output_path, quality=95)

                stats['processed_images'] += 1
                stats['class_distribution'][class_name] += 1

            except Exception as e:
                print(f"Error processing {img_path}: {e}")
                stats['skipped_images'] += 1

    return stats


def main():
    # 재현성을 위한 시드 설정
    set_seed(42)

    params = load_params()['preprocess']

    # 출력 디렉토리 초기화
    if os.path.exists(params['output_dir']):
        shutil.rmtree(params['output_dir'])

    # 출력 디렉토리 생성
    train_output = os.path.join(params['output_dir'], 'train')
    test_output = os.path.join(params['output_dir'], 'test')
    ensure_dir(train_output)
    ensure_dir(test_output)

    # 데이터셋 처리
    print("=" * 60)
    print("CIFAR-10 데이터 전처리 시작")
    print("=" * 60)

    print("\n[1/2] 학습 데이터 처리 중...")
    train_stats = process_dataset(params['train_dir'], train_output, params, 'train')

    print("\n[2/2] 테스트 데이터 처리 중...")
    test_stats = process_dataset(params['test_dir'], test_output, params, 'test')

    # 메트릭 저장
    metrics = {
        'preprocessing': {
            'parameters': params,
            'train': train_stats,
            'test': test_stats,
            'total_processed': train_stats['processed_images'] + test_stats['processed_images'],
            'total_skipped': train_stats['skipped_images'] + test_stats['skipped_images']
        }
    }

    with open('metrics.json', 'w') as f:
        json.dump(metrics, f, indent=2)

    # 결과 출력
    print("\n" + "=" * 60)
    print("전처리 완료!")
    print("=" * 60)
    print(f"학습 데이터: {train_stats['processed_images']}/{train_stats['total_images']} 처리됨")
    print(f"테스트 데이터: {test_stats['processed_images']}/{test_stats['total_images']} 처리됨")
    print(f"총 스킵: {metrics['preprocessing']['total_skipped']}")
    print(f"\n메트릭 저장됨: metrics.json")
    print(f"출력 디렉토리: {params['output_dir']}/")


if __name__ == '__main__':
    main()
