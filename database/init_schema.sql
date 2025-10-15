-- 구매대행분석 SQLite 데이터베이스 스키마
-- 생성일: 2025-08-18
-- 용도: 네이버/카카오/구글 키워드 수집 및 분석

-- v0: Raw 데이터 테이블 (원시 수집 데이터)
CREATE TABLE IF NOT EXISTS v0_raw (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    keyword TEXT NOT NULL,
    source TEXT NOT NULL,
    source_type TEXT,
    raw_data TEXT NOT NULL,  -- JSON 형태 저장
    file_path TEXT,
    collected_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- v1: Cleaned 데이터 테이블 (정제된 데이터)
CREATE TABLE IF NOT EXISTS v1_cleaned (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    v0_id INTEGER REFERENCES v0_raw(id),
    keyword TEXT NOT NULL,
    cleaned_data TEXT NOT NULL,  -- JSON 형태 저장
    data_quality TEXT,  -- JSON 형태 저장
    duplicate_removed INTEGER DEFAULT 0,
    encoding_fixed INTEGER DEFAULT 0,
    processed_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- v2: Index 테이블 (카테고리별 인덱스)
CREATE TABLE IF NOT EXISTS v2_index (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    keyword TEXT NOT NULL,
    category TEXT,
    subcategory TEXT,
    item_count INTEGER DEFAULT 0,
    metadata TEXT,  -- JSON 형태 저장
    last_updated DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- v3: Cache 테이블 (성능 최적화용 캐시)
CREATE TABLE IF NOT EXISTS v3_cache (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cache_key TEXT UNIQUE NOT NULL,
    cache_type TEXT NOT NULL,
    keyword TEXT,
    cached_data TEXT NOT NULL,  -- JSON 형태 저장
    hit_count INTEGER DEFAULT 0,
    ttl INTEGER DEFAULT 86400,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    expires_at DATETIME DEFAULT (datetime('now', '+24 hours'))
);

-- v4: Predictions 테이블 (황금 키워드 예측)
CREATE TABLE IF NOT EXISTS v4_predictions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    keyword TEXT NOT NULL,
    prediction_type TEXT NOT NULL,
    prediction_data TEXT NOT NULL,  -- JSON 형태 저장
    confidence_score REAL,
    model_version TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 성능 최적화용 인덱스 생성
CREATE INDEX IF NOT EXISTS idx_v0_keyword ON v0_raw(keyword);
CREATE INDEX IF NOT EXISTS idx_v0_source ON v0_raw(source);
CREATE INDEX IF NOT EXISTS idx_v0_collected ON v0_raw(collected_at);

CREATE INDEX IF NOT EXISTS idx_v1_keyword ON v1_cleaned(keyword);
CREATE INDEX IF NOT EXISTS idx_v1_processed ON v1_cleaned(processed_at);

CREATE INDEX IF NOT EXISTS idx_v2_keyword ON v2_index(keyword);
CREATE INDEX IF NOT EXISTS idx_v2_category ON v2_index(category);

CREATE INDEX IF NOT EXISTS idx_v3_cache_key ON v3_cache(cache_key);
CREATE INDEX IF NOT EXISTS idx_v3_expires ON v3_cache(expires_at);

CREATE INDEX IF NOT EXISTS idx_v4_keyword ON v4_predictions(keyword);
CREATE INDEX IF NOT EXISTS idx_v4_type ON v4_predictions(prediction_type);

-- 테스트 데이터 삽입 (동작 확인용)
INSERT OR IGNORE INTO v0_raw (keyword, source, source_type, raw_data) 
VALUES ('테스트키워드', 'naver', 'shopping', '{"test": "data", "timestamp": "2025-08-18"}');
