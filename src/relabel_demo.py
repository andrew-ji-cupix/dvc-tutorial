#!/usr/bin/env python3
"""
데이터 라벨링 수정 데모

시나리오:
1. 특정 클래스의 이미지를 다른 클래스로 재라벨링
2. DVC로 변경사항 추적
3. Git으로 라벨 변경 이력 관리

예제: cat 클래스의 일부 이미지를 dog 클래스로 재분류
"""

import os
import shutil
import json
from pathlib import Path
from datetime import datetime
import random


def relabel_images(source_class, target_class, num_images, data_dir='train'):
    """
    특정 클래스의 이미지를 다른 클래스로 재라벨링

    Args:
        source_class: 원본 클래스 이름
        target_class: 대상 클래스 이름
        num_images: 이동할 이미지 개수
        data_dir: 데이터 디렉토리 ('train' 또는 'test')

    Returns:
        dict: 재라벨링 통계
    """
    source_dir = Path(data_dir) / source_class
    target_dir = Path(data_dir) / target_class

    # 디렉토리 확인
    if not source_dir.exists():
        raise ValueError(f"Source directory not found: {source_dir}")
    if not target_dir.exists():
        raise ValueError(f"Target directory not found: {target_dir}")

    # 원본 클래스의 이미지 목록 가져오기
    images = [f for f in os.listdir(source_dir)
              if f.endswith(('.png', '.jpg', '.jpeg'))]

    if len(images) < num_images:
        print(f"Warning: Only {len(images)} images available in {source_class}")
        num_images = len(images)

    # 랜덤하게 이미지 선택
    random.seed(42)
    selected_images = random.sample(images, num_images)

    # 이미지 이동
    moved_files = []
    for img_name in selected_images:
        source_path = source_dir / img_name
        target_path = target_dir / img_name

        # 파일명 충돌 방지
        if target_path.exists():
            base_name = target_path.stem
            ext = target_path.suffix
            counter = 1
            while target_path.exists():
                target_path = target_dir / f"{base_name}_relabel_{counter}{ext}"
                counter += 1

        shutil.move(str(source_path), str(target_path))
        moved_files.append({
            'original': str(source_path),
            'new': str(target_path)
        })

    # 통계 생성
    stats = {
        'timestamp': datetime.now().isoformat(),
        'data_dir': data_dir,
        'source_class': source_class,
        'target_class': target_class,
        'num_images_moved': len(moved_files),
        'moved_files': moved_files,
        'source_remaining': len([f for f in os.listdir(source_dir)
                                  if f.endswith(('.png', '.jpg', '.jpeg'))]),
        'target_total': len([f for f in os.listdir(target_dir)
                             if f.endswith(('.png', '.jpg', '.jpeg'))])
    }

    return stats


def create_relabeling_report(stats, output_file='relabeling_report.json'):
    """재라벨링 리포트 생성"""
    with open(output_file, 'w') as f:
        json.dump(stats, f, indent=2)

    print(f"\n{'='*60}")
    print("데이터 재라벨링 완료!")
    print(f"{'='*60}")
    print(f"데이터셋: {stats['data_dir']}/")
    print(f"변경: {stats['source_class']} → {stats['target_class']}")
    print(f"이동된 이미지: {stats['num_images_moved']}개")
    print(f"{stats['source_class']} 남은 이미지: {stats['source_remaining']}개")
    print(f"{stats['target_class']} 총 이미지: {stats['target_total']}개")
    print(f"\n리포트 저장: {output_file}")
    print(f"{'='*60}\n")


def demo_scenario_1():
    """
    시나리오 1: cat → dog 재라벨링 (소규모)
    실수로 cat으로 분류된 dog 이미지를 바로잡는 상황
    """
    print("\n" + "="*60)
    print("시나리오 1: 라벨 오류 수정 (cat → dog)")
    print("="*60)
    print("상황: 데이터 검수 중 cat으로 잘못 분류된 dog 이미지 5개 발견")
    print("액션: 해당 이미지를 dog 클래스로 재분류\n")

    stats = relabel_images(
        source_class='cat',
        target_class='dog',
        num_images=5,
        data_dir='train'
    )

    create_relabeling_report(stats, 'relabeling_report_scenario1.json')

    print("\nDVC 명령어:")
    print("  dvc add train          # 변경사항 추적")
    print("  git add train.dvc relabeling_report_scenario1.json")
    print("  git commit -m 'Fix: Correct 5 mislabeled cat→dog images'")
    print("  dvc push              # S3에 업로드\n")

    return stats


def demo_scenario_2():
    """
    시나리오 2: 대규모 재분류 (automobile → truck)
    데이터 라벨링 정책 변경으로 인한 대규모 재분류
    """
    print("\n" + "="*60)
    print("시나리오 2: 정책 변경에 따른 재분류 (automobile → truck)")
    print("="*60)
    print("상황: 픽업트럭을 automobile에서 truck으로 재분류하는 정책 변경")
    print("액션: automobile 클래스의 20개 이미지를 truck으로 이동\n")

    stats = relabel_images(
        source_class='automobile',
        target_class='truck',
        num_images=20,
        data_dir='train'
    )

    create_relabeling_report(stats, 'relabeling_report_scenario2.json')

    print("\nDVC 명령어:")
    print("  dvc add train")
    print("  git add train.dvc relabeling_report_scenario2.json")
    print("  git commit -m 'Policy: Reclassify pickup trucks automobile→truck'")
    print("  dvc push\n")

    return stats


def demo_scenario_3():
    """
    시나리오 3: 테스트 데이터 업데이트 (bird → airplane)
    새로운 관점에서 모호한 이미지 재분류
    """
    print("\n" + "="*60)
    print("시나리오 3: 테스트 데이터 업데이트 (bird → airplane)")
    print("="*60)
    print("상황: 비행중인 새 이미지가 모델에게 너무 어려움")
    print("액션: 테스트셋의 애매한 이미지 3개를 airplane으로 재분류\n")

    stats = relabel_images(
        source_class='bird',
        target_class='airplane',
        num_images=3,
        data_dir='test'
    )

    create_relabeling_report(stats, 'relabeling_report_scenario3.json')

    print("\nDVC 명령어:")
    print("  dvc add test")
    print("  git add test.dvc relabeling_report_scenario3.json")
    print("  git commit -m 'Test: Reclassify ambiguous bird→airplane images'")
    print("  dvc push\n")

    return stats


def show_class_distribution(data_dir='train'):
    """현재 클래스별 이미지 분포 출력"""
    print(f"\n{'='*60}")
    print(f"클래스별 이미지 분포 ({data_dir}/)")
    print(f"{'='*60}")

    classes = sorted([d for d in os.listdir(data_dir)
                     if os.path.isdir(os.path.join(data_dir, d)) and not d.startswith('.')])

    distribution = {}
    for class_name in classes:
        class_dir = Path(data_dir) / class_name
        count = len([f for f in os.listdir(class_dir)
                    if f.endswith(('.png', '.jpg', '.jpeg'))])
        distribution[class_name] = count
        print(f"  {class_name:12s}: {count:5d} images")

    total = sum(distribution.values())
    print(f"{'='*60}")
    print(f"  {'Total':12s}: {total:5d} images\n")

    return distribution


def main():
    """메인 실행 함수"""
    print("\n" + "="*60)
    print("CIFAR-10 데이터 라벨링 수정 데모")
    print("="*60)
    print("이 데모는 다음을 시연합니다:")
    print("  1. 데이터 라벨 수정/재분류")
    print("  2. DVC를 통한 변경사항 추적")
    print("  3. Git을 통한 라벨 변경 이력 관리")
    print("="*60)

    # 초기 분포 확인
    print("\n[초기 상태]")
    show_class_distribution('train')

    # 시나리오 1 실행
    demo_scenario_1()

    # 시나리오 1 후 분포 확인
    print("\n[시나리오 1 이후]")
    show_class_distribution('train')

    # 요약
    print("\n" + "="*60)
    print("데모 완료!")
    print("="*60)
    print("\n다음 단계:")
    print("  1. 변경사항 확인:")
    print("     dvc status")
    print("     git status")
    print("")
    print("  2. DVC에 변경사항 추적:")
    print("     dvc add train")
    print("")
    print("  3. Git에 커밋:")
    print("     git add train.dvc relabeling_report_scenario1.json")
    print("     git commit -m 'Fix: Correct mislabeled cat→dog images'")
    print("")
    print("  4. S3에 업로드:")
    print("     dvc push")
    print("")
    print("  5. 파이프라인 재실행:")
    print("     dvc repro")
    print("")
    print("  6. 이전 버전으로 롤백 (필요시):")
    print("     git checkout HEAD~1 train.dvc")
    print("     dvc checkout")
    print("="*60 + "\n")


if __name__ == '__main__':
    main()
