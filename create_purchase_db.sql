-- purchase_db 데이터베이스 생성 스크립트
-- 실행일: 2025-08-16

-- 기존 데이터베이스가 있으면 삭제 (주의: 데이터 손실)
DROP DATABASE IF EXISTS purchase_db;

-- purchase_db 데이터베이스 생성
CREATE DATABASE purchase_db
    WITH 
    OWNER = postgres
    ENCODING = 'UTF8'
    LC_COLLATE = 'Korean_Korea.949'
    LC_CTYPE = 'Korean_Korea.949'
    TABLESPACE = pg_default
    CONNECTION LIMIT = -1;

-- 데이터베이스 생성 확인
\c purchase_db;

-- 기본 테이블 생성 (향후 확장용)
CREATE TABLE IF NOT EXISTS system_info (
    id SERIAL PRIMARY KEY,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    info_type VARCHAR(50),
    info_value TEXT,
    description TEXT
);

-- 초기 데이터 입력
INSERT INTO system_info (info_type, info_value, description) 
VALUES ('database_version', '1.0.0', 'Initial database setup for purchase analysis project');

-- 생성 완료 메시지
SELECT 'purchase_db 데이터베이스 생성 완료!' as status;