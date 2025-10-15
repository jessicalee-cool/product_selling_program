# search_trend_config.json 수정 내역

## 수정 일시
2025-08-04 12:07:09

## 백업 파일
search_trend_config.json.backup_20250804_120709_before_keyword_split

## 수정 내용
### 제거된 키워드 (5개)
- 가구/인테리어
- 스포츠/레저
- 출산/육아
- 자동차/공구
- 완구/취미

### 추가된 키워드 (10개)
1. 가구 (gender: a, age: 30-50)
2. 인테리어 (gender: a, age: 30-50)
3. 스포츠 (gender: a, age: 20-40)
4. 레저 (gender: a, age: 20-40)
5. 출산 (gender: f, age: 20-40)
6. 육아 (gender: f, age: 20-40)
7. 자동차 (gender: m, age: 30-50)
8. 공구 (gender: m, age: 30-50)
9. 완구 (gender: a, age: 30-50)
10. 취미 (gender: a, age: 30-50)

## 결과
- 총 키워드: 113개 → 118개
- 기존 설정 모두 유지 (sort, filter, item_count 등)
- demographics만 적절히 조정
