# 데이터 라벨링 수정 가이드

CIFAR-10 데이터셋의 라벨을 수정하고 DVC로 추적하는 방법을 안내합니다.

## 빠른 시작

### 방법 1: Python 스크립트 사용

```bash
# 1. 라벨링 수정 실행
python src/relabel_demo.py

# 2. 변경사항 추적
dvc add train
git add train.dvc relabeling_report_*.json
git commit -m "Fix: Correct mislabeled images"

# 3. S3에 업로드 (선택사항)
dvc push
```

### 방법 2: 자동화 스크립트 사용

```bash
# 전체 워크플로우를 한 번에 실행
./demo_relabel_workflow.sh
```

## 라벨링 수정 프로세스

### 1. 초기 상태 확인

```bash
# 클래스별 이미지 개수 확인
ls -l train/ | grep "^d" | awk '{print $9, $5}'

# DVC 상태 확인
dvc status
```

### 2. 라벨 수정

데모 스크립트는 3가지 시나리오를 제공합니다:

**시나리오 1: 소규모 오류 수정**
- 5개 이미지: cat → dog
- 실수로 잘못 분류된 이미지 수정

**시나리오 2: 정책 변경 재분류**
- 20개 이미지: automobile → truck
- 라벨링 가이드라인 업데이트 반영

**시나리오 3: 테스트 데이터 품질 개선**
- 3개 이미지: bird → airplane
- 모호한 테스트 이미지 제거

### 3. 변경사항 추적

```bash
# DVC로 데이터 변경사항 기록
dvc add train

# Git 상태 확인
git status

# Git에 메타데이터 커밋
git add train.dvc relabeling_report_*.json
git commit -m "Fix: Your commit message here"
```

### 4. 변경사항 배포

```bash
# S3에 실제 데이터 업로드
dvc push

# Git 원격 저장소에 푸시
git push
```

## 맞춤 라벨링 수정

### 직접 이미지 이동

```python
import shutil
from pathlib import Path

# 특정 이미지 이동
source = Path("train/cat/image_001.png")
target = Path("train/dog/image_001.png")
shutil.move(str(source), str(target))
```

### 프로그래밍 방식 수정

```python
from src.relabel_demo import relabel_images, create_relabeling_report

# 원하는 라벨 수정 실행
stats = relabel_images(
    source_class='bird',
    target_class='airplane',
    num_images=10,
    data_dir='train'
)

# 리포트 생성
create_relabeling_report(stats, 'my_relabeling_report.json')
```

## 라벨 변경 이력 관리

### 변경 이력 확인

```bash
# 라벨 변경 커밋만 확인
git log --oneline --grep="relabel\|Fix:"

# 상세 변경 내역
git log --patch train.dvc
```

### 특정 시점으로 복원

```bash
# 이전 커밋으로 롤백
git checkout <commit-hash> train.dvc
dvc checkout

# 최신 버전으로 되돌리기
git checkout main train.dvc
dvc checkout
```

### 라벨 변경 비교

```bash
# 두 버전 간 차이 확인
git diff <old-commit> <new-commit> -- train.dvc

# 현재 버전과 이전 버전 비교
git diff HEAD~1 HEAD -- train.dvc
```

## 파이프라인 재실행

라벨 변경 후 전처리 파이프라인을 재실행하세요:

```bash
# 파이프라인 전체 재실행
dvc repro

# 특정 스테이지만 재실행
dvc repro preprocess_data

# 강제 재실행 (캐시 무시)
dvc repro --force
```

## 모범 사례

### 커밋 메시지 작성

좋은 예:
```
Fix: Correct 5 mislabeled cat→dog images

- Images were incorrectly labeled during initial annotation
- Affects train dataset only
- Expected to improve model accuracy on dog class
```

나쁜 예:
```
Update data
```

### 리포트 파일 관리

- 항상 리포트 파일을 Git에 커밋하세요
- 파일명에 시나리오 또는 날짜를 포함하세요
  - `relabeling_report_scenario1.json`
  - `relabeling_report_2026-01-05.json`

### 백업 및 안전

변경 전 백업 생성:
```bash
# 데이터 백업
cp -r train train_backup_$(date +%Y%m%d)

# 또는 Git 브랜치 생성
git checkout -b backup-before-relabel
git checkout main
```

## 문제 해결

### 이미지 복원

실수로 잘못 이동한 경우:
```bash
# 이전 커밋으로 복원
git checkout HEAD~1 train.dvc
dvc checkout
```

### DVC 캐시 정리

캐시 공간이 부족한 경우:
```bash
# 사용하지 않는 캐시 제거
dvc gc --workspace
```

### 충돌 해결

여러 사람이 동시에 라벨을 수정한 경우:
```bash
# 최신 변경사항 가져오기
git pull
dvc pull

# 충돌 확인 및 해결
git status
```

## 참고 자료

- [DVC 문서](https://dvc.org/doc)
- [데이터 버전 관리 모범 사례](https://dvc.org/doc/use-cases/versioning-data-and-model-files)
- [Git 워크플로우](https://git-scm.com/book/en/v2/Git-Branching-Branching-Workflows)

## 지원

문제가 발생하면:
1. `dvc status`로 현재 상태 확인
2. `git status`로 Git 상태 확인
3. 로그 파일 확인: `.dvc/tmp/`
