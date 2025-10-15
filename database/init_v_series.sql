-- =============================================
-- v시리즈 데이터베이스 초기 설정 스크립트
-- PostgreSQL 설치 후 pgAdmin 또는 psql에서 실행
-- =============================================

-- 1. 데이터베이스 생성
CREATE DATABASE purchase_db
    WITH 
    OWNER = postgres
    ENCODING = 'UTF8'
    CONNECTION LIMIT = -1;

-- purchase_db에 연결 후 아래 실행
-- pgAdmin에서는 purchase_db 선택 후 Query Tool 열기
\c purchase_db;

-- 2. 스키마 생성
CREATE SCHEMA IF NOT EXISTS v_series;

-- 3. v0: Raw 데이터 테이블
CREATE TABLE IF NOT EXISTS v_series.v0_raw (
    id SERIAL PRIMARY KEY,
    keyword VARCHAR(200) NOT NULL,
    source VARCHAR(50) NOT NULL,
    source_type VARCHAR(50),
    raw_data JSONB NOT NULL,
    file_path VARCHAR(500),
    collected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 인덱스 추가
CREATE INDEX idx_v0_keyword ON v_series.v0_raw(keyword);
CREATE INDEX idx_v0_source ON v_series.v0_raw(source);
CREATE INDEX idx_v0_collected ON v_series.v0_raw(collected_at);

-- 4. v1: Cleaned 데이터 테이블
CREATE TABLE IF NOT EXISTS v_series.v1_cleaned (
    id SERIAL PRIMARY KEY,
    v0_id INTEGER REFERENCES v_series.v0_raw(id),
    keyword VARCHAR(200) NOT NULL,
    cleaned_data JSONB NOT NULL,
    data_quality JSONB,
    duplicate_removed BOOLEAN DEFAULT FALSE,
    encoding_fixed BOOLEAN DEFAULT FALSE,
    processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 인덱스 추가
CREATE INDEX idx_v1_keyword ON v_series.v1_cleaned(keyword);
CREATE INDEX idx_v1_processed ON v_series.v1_cleaned(processed_at);

-- 5. v2: Index 테이블
CREATE TABLE IF NOT EXISTS v_series.v2_index (
    id SERIAL PRIMARY KEY,
    keyword VARCHAR(200) NOT NULL,
    category VARCHAR(100),
    subcategory VARCHAR(100),
    item_count INTEGER DEFAULT 0,
    metadata JSONB,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 인덱스 추가
CREATE INDEX idx_v2_keyword ON v_series.v2_index(keyword);
CREATE INDEX idx_v2_category ON v_series.v2_index(category);

-- 6. v3: Cache 테이블
CREATE TABLE IF NOT EXISTS v_series.v3_cache (
    id SERIAL PRIMARY KEY,
    cache_key VARCHAR(500) UNIQUE NOT NULL,
    cache_type VARCHAR(50) NOT NULL,
    keyword VARCHAR(200),
    cached_data JSONB NOT NULL,
    hit_count INTEGER DEFAULT 0,
    ttl INTEGER DEFAULT 86400,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP + INTERVAL '24 hours'
);

-- 인덱스 추가
CREATE INDEX idx_v3_cache_key ON v_series.v3_cache(cache_key);
CREATE INDEX idx_v3_expires ON v_series.v3_cache(expires_at);

-- 7. v4: Predictions 테이블
CREATE TABLE IF NOT EXISTS v_series.v4_predictions (
    id SERIAL PRIMARY KEY,
    keyword VARCHAR(200) NOT NULL,
    prediction_type VARCHAR(50) NOT NULL,
    prediction_data JSONB NOT NULL,
    confidence_score FLOAT,
    model_version VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 인덱스 추가
CREATE INDEX idx_v4_keyword ON v_series.v4_predictions(keyword);
CREATE INDEX idx_v4_type ON v_series.v4_predictions(prediction_type);

-- 8. 메타데이터 테이블
CREATE TABLE IF NOT EXISTS v_series.metadata (
    id SERIAL PRIMARY KEY,
    table_name VARCHAR(50) NOT NULL,
    record_count BIGINT DEFAULT 0,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) DEFAULT 'active'
);

-- 9. 사용 통계 테이블
CREATE TABLE IF NOT EXISTS v_series.usage_stats (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(100),
    query_type VARCHAR(50),
    v_level VARCHAR(10),
    api_cost DECIMAL(10,2),
    response_time_ms INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 10. 권한 설정
GRANT ALL ON SCHEMA v_series TO postgres;
GRANT ALL ON ALL TABLES IN SCHEMA v_series TO postgres;
GRANT ALL ON ALL SEQUENCES IN SCHEMA v_series TO postgres;

-- 11. 초기 메타데이터 삽입
INSERT INTO v_series.metadata (table_name, record_count, status) VALUES
('v0_raw', 0, 'active'),
('v1_cleaned', 0, 'active'),
('v2_index', 0, 'active'),
('v3_cache', 0, 'active'),
('v4_predictions', 0, 'active');

-- 12. 테스트 데이터 삽입 (선택사항)
INSERT INTO v_series.v0_raw (keyword, source, source_type, raw_data) VALUES
('테스트키워드', 'naver', 'shopping', '{"test": "data", "items": []}'::jsonb);

-- 확인
SELECT 
    'v0_raw' as table_name, COUNT(*) as count FROM v_series.v0_raw
UNION ALL
SELECT 'v1_cleaned', COUNT(*) FROM v_series.v1_cleaned
UNION ALL
SELECT 'v2_index', COUNT(*) FROM v_series.v2_index
UNION ALL
SELECT 'v3_cache', COUNT(*) FROM v_series.v3_cache
UNION ALL
SELECT 'v4_predictions', COUNT(*) FROM v_series.v4_predictions;

-- =============================================
-- 설정 완료!
-- =============================================