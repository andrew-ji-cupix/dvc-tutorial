# CIFAR-10 DVC 데모

DVC (Data Version Control)를 사용한 CIFAR-10 데이터셋 버전 관리 및 실험 추적 데모입니다.

## 개요

이 프로젝트는 MLOps 핵심 기능을 시연합니다:
- **데이터 버전 관리**: DVC + S3로 234MB 이미지를 효율적으로 추적
- **재현 가능한 파이프라인**: `dvc.yaml`로 전처리 단계 정의
- **실험 추적**: 다양한 파라미터로 실험하고 결과 비교

## 데이터셋

**CIFAR-10**: 10개 클래스의 32x32 컬러 이미지 60,000개
- 학습 데이터: 50,000개 이미지 (113MB)
- 테스트 데이터: 10,000개 이미지 (22MB)
- 클래스: airplane, automobile, bird, cat, deer, dog, frog, horse, ship, truck

## 빠른 시작

### 사전 요구사항
- Python 3.12+
- AWS 자격 증명 구성
- S3 버킷 (이 프로젝트: `s3://andrew-dvc-apne-2`)

### 설치

```bash
# 의존성 설치
pip install -r requirements.txt
```

### 파이프라인 실행

```bash
# 전체 파이프라인 실행
dvc repro

# 결과 확인
cat metrics.json
cat validation_report.json
```

## 프로젝트 구조

```
.
├── train/                    # 학습 이미지 (DVC 추적)
├── test/                     # 테스트 이미지 (DVC 추적)
├── processed_data/           # 처리된 출력 (DVC 추적)
├── src/
│   ├── preprocess.py        # 메인 전처리 스크립트
│   ├── validate.py          # 데이터 검증
│   └── utils.py             # 유틸리티 함수
├── params.yaml              # 파이프라인 파라미터
├── dvc.yaml                 # 파이프라인 정의
├── metrics.json             # 출력 메트릭
└── README.md
```

## 파이프라인 스테이지

1. **validate_raw_data**: 원본 데이터 품질 확인
2. **preprocess_data**: 이미지 변환 적용
3. **validate_processed_data**: 처리된 데이터 검증

## 파라미터 설정

`params.yaml`에서 다음 항목을 설정할 수 있습니다:

- **이미지 크기 및 정규화**
- **데이터 증강** (회전, 뒤집기, 밝기, 대비)
- **품질 임계값**
- **빠른 테스트용 서브셋**

## DVC 핵심 기능 시연

### 1. 데이터 버전 관리

```bash
# DVC로 데이터 추적
dvc add train test

# Git에는 포인터 파일만 커밋
git add train.dvc test.dvc
git commit -m "Track datasets"

# S3에 데이터 업로드
dvc push
```

### 2. 파이프라인 재현성

```bash
# 파이프라인 재실행
dvc repro

# DAG 확인
dvc dag
```

### 3. 실험 추적

```bash
# 실험 1: 강한 증강
dvc exp run \
  --set-param preprocess.augmentation.rotation_degrees=30 \
  --set-param preprocess.augmentation.brightness_factor=0.4 \
  --name heavy-augmentation

# 실험 2: 증강 없음
dvc exp run \
  --set-param preprocess.augmentation.enabled=false \
  --name no-augmentation

# 실험 비교
dvc exp show
```

### 4. 데이터 버전 전환

```bash
# 이전 버전으로 전환
git checkout <commit-hash> train.dvc
dvc checkout

# 최신 버전으로 복원
git checkout main
dvc checkout
```

## 추적되는 메트릭

- 처리된 이미지 총 개수
- 클래스별 이미지 분포
- 처리 시간
- 데이터 품질 위반
- 데이터셋 통계 (평균, 표준편차)

## S3 스토리지 구조

```
s3://andrew-dvc-apne-2/cifar10-demo/
├── files/
│   └── md5/
│       ├── train/          # 학습 데이터
│       ├── test/           # 테스트 데이터
│       └── processed_data/ # 처리된 데이터
```

## 트러블슈팅

### AWS 자격 증명
```bash
# S3 접근 테스트
aws s3 ls s3://andrew-dvc-apne-2/

# 프로파일 설정
dvc remote modify s3storage profile your-profile
```

### 파이프라인 문제
```bash
# 강제 재실행
dvc repro --force

# 상태 확인
dvc status
```

## 데모 시나리오

### 시나리오 1: 서브셋으로 빠른 테스트
```bash
dvc exp run \
  --set-param preprocess.subset.enabled=true \
  --set-param preprocess.subset.train_samples_per_class=100 \
  --name quick-test
```

### 시나리오 2: 다양한 증강 비교
```bash
# 약한 증강
dvc exp run --set-param preprocess.augmentation.rotation_degrees=5 --name light-aug

# 보통 증강 (기본값)
dvc exp run --name medium-aug

# 강한 증강
dvc exp run --set-param preprocess.augmentation.rotation_degrees=30 --name heavy-aug

# 비교
dvc exp show
```

### 시나리오 3: 데이터 라벨링 수정
```bash
# 라벨링 수정 데모 실행
python src/relabel_demo.py

# 변경사항 추적
dvc add train
git add train.dvc relabeling_report_scenario1.json
git commit -m "Fix: Correct mislabeled cat→dog images"

# S3에 업로드
dvc push

# 파이프라인 재실행
dvc repro
```

## 데이터 라벨링 수정 워크플로우

실제 ML 프로젝트에서는 데이터 라벨이 잘못되었거나 라벨링 정책이 변경되는 경우가 자주 발생합니다.
DVC를 사용하면 이러한 변경사항을 체계적으로 추적하고 관리할 수 있습니다.

### 라벨 수정 프로세스

1. **라벨 오류 발견 및 수정**
   ```bash
   # 라벨링 수정 스크립트 실행
   python src/relabel_demo.py
   ```

2. **변경사항 추적**
   ```bash
   # 현재 상태 확인
   dvc status
   git status

   # DVC로 데이터 변경사항 추적
   dvc add train
   ```

3. **변경사항 커밋**
   ```bash
   # Git에 메타데이터와 리포트 커밋
   git add train.dvc relabeling_report_*.json
   git commit -m "Fix: Correct mislabeled images"
   ```

4. **원격 저장소에 업로드**
   ```bash
   # S3에 실제 데이터 업로드
   dvc push

   # Git에 메타데이터 푸시
   git push
   ```

5. **파이프라인 재실행**
   ```bash
   # 변경된 데이터로 파이프라인 재실행
   dvc repro
   ```

### 라벨 변경 이력 관리

```bash
# 라벨 변경 이력 확인
git log --oneline --grep="relabel\|Fix:"

# 특정 시점의 데이터로 복원
git checkout <commit-hash> train.dvc
dvc checkout

# 최신 버전으로 되돌리기
git checkout main train.dvc
dvc checkout
```

### 라벨링 수정 시나리오 예시

**시나리오 1: 소규모 오류 수정**
- 상황: 데이터 검수 중 잘못 분류된 이미지 5개 발견
- 액션: cat → dog 재분류
- 영향: 최소한의 변경으로 모델 성능 개선

**시나리오 2: 정책 변경에 따른 재분류**
- 상황: 라벨링 가이드라인 업데이트
- 액션: automobile → truck 대규모 재분류 (20개)
- 영향: 클래스 정의 명확화

**시나리오 3: 테스트 데이터 품질 개선**
- 상황: 모호한 테스트 이미지 제거
- 액션: bird → airplane 재분류 (3개)
- 영향: 평가 신뢰성 향상

### 라벨 수정의 장점

1. **추적 가능성**: 모든 라벨 변경사항이 Git 이력에 기록됨
2. **재현성**: 언제든 이전 라벨 버전으로 복원 가능
3. **협업**: 팀원들과 라벨 변경사항 공유
4. **투명성**: 변경 이유와 영향을 리포트로 문서화

## 참고 자료

- [DVC 문서](https://dvc.org/doc)
- [CIFAR-10 데이터셋](https://www.cs.toronto.edu/~kriz/cifar.html)
- [DVC with S3](https://dvc.org/doc/user-guide/data-management/remote-storage/amazon-s3)

## 라이선스

이 데모는 교육 목적으로 작성되었습니다.
