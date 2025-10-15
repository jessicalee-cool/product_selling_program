# MCP 도구 설치 및 설정 가이드

## 개념 설계 강화를 위한 추가 MCP 도구들

### 1. PostgreSQL MCP 서버
```bash
npm install @modelcontextprotocol/server-postgres
```

**설정 (claude_desktop_config.json)**
```json
{
  "mcpServers": {
    "postgres": {
      "command": "node",
      "args": [
        "path/to/server-postgres/dist/index.js"
      ],
      "env": {
        "POSTGRES_CONNECTION_STRING": "postgresql://user:password@localhost:5432/purchase_analysis"
      }
    }
  }
}
```

**활용 목적:**
- v시리즈 데이터 직접 저장/조회
- 복잡한 분석 쿼리 실행
- 실시간 데이터 집계

### 2. GitHub MCP 서버
```bash
npm install @modelcontextprotocol/server-github
```

**설정**
```json
{
  "mcpServers": {
    "github": {
      "command": "node",
      "args": [
        "path/to/server-github/dist/index.js"
      ],
      "env": {
        "GITHUB_PERSONAL_ACCESS_TOKEN": "your_token_here"
      }
    }
  }
}
```

**활용 목적:**
- 설계 문서 버전 관리
- 코드 리뷰 및 협업
- 이슈 트래킹

### 3. Playwright MCP 서버
```bash
npm install @modelcontextprotocol/server-playwright
```

**활용 목적:**
- API 없는 사이트 크롤링
- 동적 웹페이지 수집
- 브라우저 자동화

### 4. Memory MCP (커스텀)
**활용 목적:**
- 프로젝트 진행 상황 지속 추적
- 설계 결정사항 누적
- 장기 프로젝트 일관성

## 통합 활용 시나리오

### 시나리오 1: v시리즈 DB 설계
1. **PostgreSQL MCP**: 테이블 구조 설계 및 생성
2. **Desktop Commander**: 현재 데이터 분석
3. **GitHub MCP**: 스키마 버전 관리

### 시나리오 2: 데이터 소스 확장
1. **Playwright MCP**: 쿠팡, 11번가 크롤링 설계
2. **Desktop Commander**: 크롤링 스크립트 실행
3. **PostgreSQL MCP**: 수집된 데이터 저장

### 시나리오 3: 완벽한 개념 설계
1. **Memory MCP**: 설계 과정 전체 기록
2. **GitHub MCP**: 문서화 및 버전 관리
3. **PostgreSQL MCP**: 데이터 모델 검증
4. **Desktop Commander**: 실제 구현 및 테스트

## 설치 우선순위

### 즉시 필요 (⭐⭐⭐⭐⭐)
1. **PostgreSQL MCP**: 데이터 구조 설계 필수
2. **GitHub MCP**: 문서 관리 필수

### 단기 필요 (⭐⭐⭐⭐)
3. **Playwright MCP**: 데이터 소스 확장
4. **Memory MCP**: 프로젝트 일관성

## 설치 순서 권장사항

```bash
# 1단계: PostgreSQL 설정
npm install @modelcontextprotocol/server-postgres

# 2단계: GitHub 연동
npm install @modelcontextprotocol/server-github

# 3단계: Playwright 설치
npm install @modelcontextprotocol/server-playwright

# 4단계: Claude Desktop 재시작
```

## 기대 효과

### PostgreSQL MCP 활용시
- v시리즈 데이터 직접 분석
- 복잡한 조인 쿼리 실행
- 실시간 집계 및 통계

### GitHub MCP 활용시
- 설계 문서 체계적 관리
- 진행 상황 투명성
- 협업 가능성

### Playwright MCP 활용시
- 데이터 소스 10배 확장
- 경쟁사 모니터링
- 동적 데이터 수집

### Memory MCP 활용시
- 프로젝트 일관성 유지
- 의사결정 근거 보존
- 장기 진행 추적
