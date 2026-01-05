#!/bin/bash
# CIFAR-10 데이터 라벨링 수정 워크플로우 데모

set -e

echo "============================================================"
echo "CIFAR-10 데이터 라벨링 수정 워크플로우"
echo "============================================================"
echo ""

# 1. 초기 상태 확인
echo "[1/6] 초기 데이터 상태 확인"
echo "------------------------------------------------------------"
dvc status
git status --short
echo ""

# 2. 라벨링 수정 실행
echo "[2/6] 라벨링 수정 실행 (cat → dog, 5개 이미지)"
echo "------------------------------------------------------------"
python src/relabel_demo.py
echo ""

# 3. 변경사항 확인
echo "[3/6] 변경사항 확인"
echo "------------------------------------------------------------"
echo "DVC 상태:"
dvc status train.dvc | head -5
echo ""
echo "Git 상태:"
git status --short
echo ""

# 4. DVC로 데이터 변경사항 추적
echo "[4/6] DVC로 데이터 변경사항 추적"
echo "------------------------------------------------------------"
dvc add train
echo "✓ train 데이터 추적 완료"
echo ""

# 5. Git에 커밋
echo "[5/6] Git에 메타데이터 커밋"
echo "------------------------------------------------------------"
git add train.dvc relabeling_report_*.json
git commit -m "Demo: Relabel cat→dog images (5 images)

- Fix mislabeled images in train dataset
- Update train.dvc pointer
- Add relabeling report for audit trail

🤖 Generated with [Claude Code](https://claude.com/claude-code)

Co-Authored-By: Claude <noreply@anthropic.com>"
echo "✓ 커밋 완료"
echo ""

# 6. (선택사항) S3에 업로드
echo "[6/6] S3에 데이터 업로드 (선택사항)"
echo "------------------------------------------------------------"
echo "다음 명령어로 S3에 업로드할 수 있습니다:"
echo "  dvc push"
echo ""

# 완료
echo "============================================================"
echo "데모 완료!"
echo "============================================================"
echo ""
echo "추가 작업:"
echo "  - 파이프라인 재실행: dvc repro"
echo "  - 변경사항 확인: git log --oneline"
echo "  - 이전 버전 복원: git checkout HEAD~1 train.dvc && dvc checkout"
echo ""
