# PostgreSQL 연결 테스트 및 데이터베이스 생성 가이드

## 현재 상황
✅ PostgreSQL 17.6 설치 완료
✅ PostgreSQL 서비스 실행 중 (포트 5432)
❌ pgAdmin 4 연결 문제 (포트 충돌 추정)

## 해결 방법

### 방법 1: Windows 검색으로 SQL Shell 실행
1. Windows 키 누르기
2. "SQL Shell" 또는 "psql" 검색
3. "SQL Shell (psql)" 실행
4. 다음과 같이 입력:
   - Server [localhost]: Enter
   - Database [postgres]: Enter  
   - Port [5432]: Enter
   - Username [postgres]: Enter
   - Password: Purchase2024!

### 방법 2: 명령 프롬프트 사용
1. Win+R → cmd 입력 → Enter
2. 다음 명령 실행:
   ```
   cd "C:\Program Files\PostgreSQL\17\bin"
   psql -U postgres
   ```
3. Password: Purchase2024!

### 데이터베이스 생성 명령
연결 후 다음 SQL 실행:
```sql
CREATE DATABASE purchase_db;
\l
\q
```

## 테스트 방법
Claude Desktop 재시작 후:
"PostgreSQL 데이터베이스 목록 보여줘"

## 문제 해결
- 연결이 안 되면: PostgreSQL 재설치 고려
- pgAdmin 문제: 명령줄 도구로 대체 가능
- MCP는 PostgreSQL 서비스만 필요 (pgAdmin 불필요)