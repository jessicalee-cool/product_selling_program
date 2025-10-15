# Datalab 통합 검증 표준 절차

## 검증 대상 파일
- 통합 파일: `data\raw\naver\basic\integrated\{날짜}\*_naver_integrated_{키워드}.json`
- 원본 파일: `data\raw\naver\basic\datalab\{날짜}\*_naver_datalab_{키워드}.json`

## 표준 검증 절차

### 1. 수량 확인 (3개 값이 모두 일치해야 함)
```python
# 반드시 이 순서로 확인
1. sources_information['datalab']['