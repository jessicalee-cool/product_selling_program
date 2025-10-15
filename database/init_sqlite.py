#!/usr/bin/env python3
"""
SQLite 데이터베이스 초기화 스크립트
구매대행분석 프로젝트용
"""

import sqlite3
import os
import json
from datetime import datetime

# 데이터베이스 경로
DB_PATH = r"D:\구매대행분석\database\purchase_analysis.db"

def init_database():
    """SQLite 데이터베이스 초기화"""
    
    # 디렉토리 생성
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    
    # 데이터베이스 연결
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print("🗄️ SQLite 데이터베이스 초기화 중...")
    
    try:
        # v0: Raw 데이터 테이블
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS v0_raw (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                keyword TEXT NOT NULL,
                source TEXT NOT NULL,
                source_type TEXT,
                raw_data TEXT NOT NULL,
                file_path TEXT,
                collected_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # v1: Cleaned 데이터 테이블
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS v1_cleaned (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                v0_id INTEGER REFERENCES v0_raw(id),
                keyword TEXT NOT NULL,
                cleaned_data TEXT NOT NULL,
                data_quality TEXT,
                duplicate_removed INTEGER DEFAULT 0,
                encoding_fixed INTEGER DEFAULT 0,
                processed_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # v2: Index 테이블
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS v2_index (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                keyword TEXT NOT NULL,
                category TEXT,
                subcategory TEXT,
                item_count INTEGER DEFAULT 0,
                metadata TEXT,
                last_updated DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # v3: Cache 테이블
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS v3_cache (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cache_key TEXT UNIQUE NOT NULL,
                cache_type TEXT NOT NULL,
                keyword TEXT,
                cached_data TEXT NOT NULL,
                hit_count INTEGER DEFAULT 0,
                ttl INTEGER DEFAULT 86400,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                expires_at DATETIME DEFAULT (datetime('now', '+24 hours'))
            )
        ''')
        
        # v4: Predictions 테이블
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS v4_predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                keyword TEXT NOT NULL,
                prediction_type TEXT NOT NULL,
                prediction_data TEXT NOT NULL,
                confidence_score REAL,
                model_version TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 인덱스 생성
        indexes = [
            "CREATE INDEX IF NOT EXISTS idx_v0_keyword ON v0_raw(keyword)",
            "CREATE INDEX IF NOT EXISTS idx_v0_source ON v0_raw(source)",
            "CREATE INDEX IF NOT EXISTS idx_v0_collected ON v0_raw(collected_at)",
            "CREATE INDEX IF NOT EXISTS idx_v1_keyword ON v1_cleaned(keyword)",
            "CREATE INDEX IF NOT EXISTS idx_v1_processed ON v1_cleaned(processed_at)",
            "CREATE INDEX IF NOT EXISTS idx_v2_keyword ON v2_index(keyword)",
            "CREATE INDEX IF NOT EXISTS idx_v2_category ON v2_index(category)",
            "CREATE INDEX IF NOT EXISTS idx_v3_cache_key ON v3_cache(cache_key)",
            "CREATE INDEX IF NOT EXISTS idx_v3_expires ON v3_cache(expires_at)",
            "CREATE INDEX IF NOT EXISTS idx_v4_keyword ON v4_predictions(keyword)",
            "CREATE INDEX IF NOT EXISTS idx_v4_type ON v4_predictions(prediction_type)"
        ]
        
        for index_sql in indexes:
            cursor.execute(index_sql)
        
        # 테스트 데이터 삽입
        test_data = {
            "test": "data",
            "timestamp": datetime.now().isoformat(),
            "platform": "naver",
            "items": ["item1", "item2", "item3"]
        }
        
        cursor.execute('''
            INSERT OR IGNORE INTO v0_raw (keyword, source, source_type, raw_data) 
            VALUES (?, ?, ?, ?)
        ''', ('테스트키워드', 'naver', 'shopping', json.dumps(test_data, ensure_ascii=False)))
        
        # 변경사항 저장
        conn.commit()
        
        # 테이블 확인
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        print("✅ 데이터베이스 초기화 완료!")
        print(f"📍 데이터베이스 위치: {DB_PATH}")
        print(f"📊 생성된 테이블: {len(tables)}개")
        
        for table in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
            count = cursor.fetchone()[0]
            print(f"   - {table[0]}: {count}개 레코드")
        
        return True
        
    except Exception as e:
        print(f"❌ 오류 발생: {e}")
        return False
        
    finally:
        conn.close()

if __name__ == "__main__":
    success = init_database()
    if success:
        print("\n🎉 SQLite 데이터베이스가 성공적으로 초기화되었습니다!")
    else:
        print("\n💥 데이터베이스 초기화에 실패했습니다.")
