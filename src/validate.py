#!/usr/bin/env python3
"""
데이터 검증 및 품질 메트릭
"""

import os
import argparse
import json
import numpy as np
from PIL import Image
from pathlib import Path
from collections import defaultdict
import yaml


def load_params():
    """params.yaml에서 파라미터 로드"""
    with open('params.yaml', 'r') as f:
        return yaml.safe_load(f)


def calculate_image_stats(img_path):
    """이미지 통계 계산"""
    img = Image.open(img_path).convert('RGB')
    img_array = np.array(img).astype(np.float32) / 255.0

    return {
        'mean': img_array.mean(axis=(0, 1)).tolist(),
        'std': img_array.std(axis=(0, 1)).tolist(),
        'min': float(img_array.min()),
        'max': float(img_array.max()),
        'size': list(img.size),
        'file_size': os.path.getsize(img_path)
    }


def validate_dataset(input_dirs, params):
    """데이터셋 검증 및 통계 계산"""
    stats = {
        'total_images': 0,
        'total_size_mb': 0,
        'class_distribution': {},
        'global_mean': [0, 0, 0],
        'global_std': [0, 0, 0],
        'corrupted_images': 0,
        'size_violations': 0
    }

    all_means = []
    all_stds = []

    for input_dir in input_dirs:
        if not os.path.exists(input_dir):
            print(f"경고: 디렉토리가 존재하지 않음 - {input_dir}")
            continue

        classes = [d for d in os.listdir(input_dir)
                  if os.path.isdir(os.path.join(input_dir, d)) and not d.startswith('.')]

        for class_name in classes:
            class_dir = os.path.join(input_dir, class_name)
            images = [f for f in os.listdir(class_dir)
                     if f.endswith(('.png', '.jpg', '.jpeg'))]

            if class_name not in stats['class_distribution']:
                stats['class_distribution'][class_name] = 0

            for img_name in images:
                img_path = os.path.join(class_dir, img_name)
                stats['total_images'] += 1

                try:
                    img_stats = calculate_image_stats(img_path)
                    all_means.append(img_stats['mean'])
                    all_stds.append(img_stats['std'])

                    stats['total_size_mb'] += img_stats['file_size'] / (1024 * 1024)
                    stats['class_distribution'][class_name] += 1

                    # 품질 제약 체크
                    if params['validation']['calculate_stats']:
                        min_size = params['preprocess']['quality']['min_size']
                        max_size = params['preprocess']['quality']['max_size']
                        if (img_stats['file_size'] < min_size or
                            img_stats['file_size'] > max_size):
                            stats['size_violations'] += 1

                except Exception as e:
                    stats['corrupted_images'] += 1
                    print(f"손상된 이미지: {img_path} - {e}")

    # 전역 통계 계산
    if all_means:
        stats['global_mean'] = np.mean(all_means, axis=0).tolist()
        stats['global_std'] = np.mean(all_stds, axis=0).tolist()

    # 클래스 균형 체크
    if stats['class_distribution']:
        values = list(stats['class_distribution'].values())
        stats['class_balance'] = {
            'min': int(min(values)),
            'max': int(max(values)),
            'mean': float(np.mean(values)),
            'std': float(np.std(values))
        }

    return stats


def main():
    parser = argparse.ArgumentParser(description='CIFAR-10 데이터 검증')
    parser.add_argument('--input', action='append', required=True,
                       help='검증할 입력 디렉토리')
    parser.add_argument('--output', required=True,
                       help='검증 결과 JSON 파일 경로')
    args = parser.parse_args()

    params = load_params()

    print("=" * 60)
    print("데이터 검증 시작")
    print("=" * 60)
    print(f"입력 디렉토리: {', '.join(args.input)}")

    stats = validate_dataset(args.input, params)

    with open(args.output, 'w') as f:
        json.dump(stats, f, indent=2)

    print("\n검증 완료!")
    print(f"총 이미지: {stats['total_images']}")
    print(f"총 크기: {stats['total_size_mb']:.2f} MB")
    print(f"손상된 이미지: {stats['corrupted_images']}")
    print(f"크기 위반: {stats['size_violations']}")
    print(f"\n결과 저장: {args.output}")


if __name__ == '__main__':
    main()
