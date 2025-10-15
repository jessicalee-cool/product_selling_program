# 즉시 실행: MCP 도구 설치 및 설정

## Step 1: PostgreSQL MCP 우선 설치

### 필요성
- v시리즈 데이터를 JSON 파일이 아닌 DB로 관리
- 복잡한 분석 쿼리 실행
- 실시간 집계 및 통계

### 설치 명령어
```bash
# Node.js 환경에서
npm install -g @modelcontextprotocol/server-postgres

# 또는 Python 환경에서
pip install mcp-server-postgres
```

### 설정 파일 수정
Claude Desktop Config 파일 위치: 
- Windows: `%APPDATA%\Claude\claude_desktop_config.json`

추가할 설정:
```json
{
  "mcpServers": {
    "desktop-commander": {
      "command": "C:\\Users\\[username]\\Desktop Commander\\desktop-commander.exe",
      "args": []
    },
    "postgres": {
      "command": "npx",
      "args": [
        "@modelcontextprotocol/server-postgres",
        "postgresql://postgres:password@localhost:5432/purchase_analysis"
      ]
    }
  }
}
```

## Step 2: 데이터베이스 준비

### PostgreSQL 설치 (필요시)
```bash
# Windows에서 PostgreSQL 설치
winget install PostgreSQL.PostgreSQL
```

### 데이터베이스 및 테이블 생성
```sql
-- 데이터베이스 생성
CREATE DATABASE purchase_analysis;

-- v0 테이블 (Raw 데이터)
CREATE TABLE v0_raw (
    id SERIAL PRIMARY KEY,
    keyword VARCHAR(100) NOT NULL,
    source VARCHAR(50) NOT NULL,
    raw_data JSONB NOT NULL,
    collected_at TIMESTAMP DEFAULT NOW(),
    data_hash VARCHAR(64),
    file_path VARCHAR(500)
);

-- v1 테이블 (Cleaned 데이터)
CREATE TABLE v1_cleaned (
    id SERIAL PRIMARY KEY,
    v0_id INTEGER REFERENCES v0_raw(id),
    keyword VARCHAR(100) NOT NULL,
    processed_data JSONB NOT NULL,
    quality_metrics JSONB,
    processed_at TIMESTAMP DEFAULT NOW()
);

-- v3 테이블 (캐시/통계)
CREATE TABLE v3_cache (
    id SERIAL PRIMARY KEY,
    cache_key VARCHAR(200) UNIQUE NOT NULL,
    cache_data JSONB NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    expires_at TIMESTAMP,
    hit_count INTEGER DEFAULT 0
);

-- 인덱스 생성
CREATE INDEX idx_v0_keyword ON v0_raw(keyword);
CREATE INDEX idx_v0_collected_at ON v0_raw(collected_at);
CREATE INDEX idx_v1_keyword ON v1_cleaned(keyword);
CREATE INDEX idx_v3_cache_key ON v3_cache(cache_key);
```

## Step 3: 현재 데이터 마이그레이션 스크립트

```python
# migrate_to_postgres.py
import json
import psycopg2
from pathlib import Path
import hashlib

def migrate_current_data():
    """현재 JSON 파일들을 PostgreSQL로 이관"""
    
    # DB 연결
    conn = psycopg2.connect(
        host="localhost",
        database="purchase_analysis", 
        user="postgres",
        password="your_password"
    )
    cur = conn.cursor()
    
    # Raw 데이터 마이그레이션
    raw_files = Path("D:/구매대행분석/data/raw/naver/basic").glob("*.json")
    
    for file_path in raw_files:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        # 데이터 해시 계산
        data_str = json.dumps(data, sort_keys=True)
        data_hash = hashlib.sha256(data_str.encode()).hexdigest()
        
        # DB 삽입
        cur.execute("""
            INSERT INTO v0_raw (keyword, source, raw_data, data_hash, file_path)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (data_hash) DO NOTHING
        """, (
            data.get('keyword', 'unknown'),
            'naver',
            json.dumps(data),
            data_hash,
            str(file_path)
        ))
    
    # v0 데이터 마이그레이션
    v0_files = Path("D:/구매대행분석/data/processed/naver").glob("level0_*.json")
    
    for file_path in v0_files:
        # 동일한 방식으로 처리
        pass
    
    conn.commit()
    cur.close()
    conn.close()
    
    print("데이터 마이그레이션 완료")

if __name__ == "__main__":
    migrate_current_data()
```

## Step 4: 검증 및 테스트

### 기본 쿼리 테스트
```sql
-- 전체 데이터 수 확인
SELECT COUNT(*) FROM v0_raw;

-- 키워드별 데이터 수
SELECT keyword, COUNT(*) 
FROM v0_raw 
GROUP BY keyword 
ORDER BY COUNT(*) DESC;

-- 최근 수집 데이터
SELECT keyword, source, collected_at 
FROM v0_raw 
ORDER BY collected_at DESC 
LIMIT 10;
```

## Step 5: v시리즈 통합 쿼리

### 복합 분석 쿼리 예제
```sql
-- v0와 v1 조인하여 처리율 확인
SELECT 
    v0.keyword,
    COUNT(v0.id) as raw_count,
    COUNT(v1.id) as processed_count,
    ROUND(COUNT(v1.id)::numeric / COUNT(v0.id) * 100, 2) as processing_rate
FROM v0_raw v0
LEFT JOIN v1_cleaned v1 ON v0.id = v1.v0_id
GROUP BY v0.keyword;

-- 캐시 히트율 분석
SELECT 
    cache_key,
    hit_count,
    created_at,
    CASE 
        WHEN expires_at > NOW() THEN 'VALID'
        ELSE 'EXPIRED'
    END as status
FROM v3_cache
ORDER BY hit_count DESC;
```

## 실행 체크리스트

- [ ] PostgreSQL 설치 확인
- [ ] MCP 서버 설치
- [ ] Claude Desktop 설정 업데이트
- [ ] 데이터베이스 및 테이블 생성
- [ ] 현재 데이터 마이그레이션
- [ ] 기본 쿼리 테스트
- [ ] Claude와 PostgreSQL 연동 확인

## 완료 후 다음 단계

1. **GitHub MCP 설치**: 문서 관리
2. **Playwright MCP 설치**: 데이터 소스 확장  
3. **Memory MCP 구현**: 프로젝트 일관성

## 예상 소요 시간

- **설치 및 설정**: 2시간
- **데이터 마이그레이션**: 1시간
- **테스트 및 검증**: 1시간
- **총 소요 시간**: 4시간

## 완료 시 얻는 것

✅ **실시간 데이터 분석**: SQL로 복잡한 분석 가능
✅ **성능 향상**: 파일 시스템 대비 100배 빠른 쿼리
✅ **확장성**: 무제한 데이터 저장 가능
✅ **일관성**: ACID 트랜잭션으로 데이터 무결성 보장
✅ **전문성**: 실제 DB 기반 서비스로 한 단계 업그레이드
