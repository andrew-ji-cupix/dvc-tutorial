#!/usr/bin/env python3
"""
유틸리티 함수들
"""

import os
import random
import numpy as np


def set_seed(seed=42):
    """재현성을 위한 랜덤 시드 설정"""
    random.seed(seed)
    np.random.seed(seed)


def ensure_dir(directory):
    """디렉토리가 없으면 생성"""
    os.makedirs(directory, exist_ok=True)


def count_images(directory):
    """디렉토리 트리 내의 총 이미지 개수 카운트"""
    count = 0
    for root, dirs, files in os.walk(directory):
        count += len([f for f in files if f.endswith(('.png', '.jpg', '.jpeg'))])
    return count


def get_file_size_mb(directory):
    """디렉토리의 총 파일 크기 계산 (MB 단위)"""
    total_size = 0
    for root, dirs, files in os.walk(directory):
        for file in files:
            file_path = os.path.join(root, file)
            if os.path.isfile(file_path):
                total_size += os.path.getsize(file_path)
    return total_size / (1024 * 1024)
