-- PostgreSQL 데이터베이스 생성 스크립트
-- 실행 방법: psql -U postgres -f create_database.sql

-- purchase_db 데이터베이스 생성
CREATE DATABASE purchase_db
    WITH 
    OWNER = postgres
    ENCODING = 'UTF8'
    LC_COLLATE = 'Korean_Korea.949'
    LC_CTYPE = 'Korean_Korea.949'
    TABLESPACE = pg_default
    CONNECTION LIMIT = -1
    TEMPLATE = template0;

-- 연결 확인
\c purchase_db;

-- v시리즈 테이블 생성
CREATE TABLE IF NOT EXISTS v_series_metadata (
    id SERIAL PRIMARY KEY,
    version VARCHAR(10) NOT NULL,
    keyword VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    data_count INTEGER,
    file_path TEXT
);

-- 성공 메시지
SELECT 'purchase_db 데이터베이스가 성공적으로 생성되었습니다!' as message;