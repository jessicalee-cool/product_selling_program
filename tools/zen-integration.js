/**
 * Zen MCP Integration Layer
 * 모든 MCP를 통합 관리하는 경량 래퍼
 * 기존 MCP는 수정하지 않고 통합만 담당
 */

class ZenIntegration {
    constructor(config = {}) {
        // 설정 가능한 옵션들
        this.config = {
            autoCheckpoint: config.autoCheckpoint !== false,  // 기본 true
            checkpointThreshold: config.checkpointThreshold || 0.7,  // 70%
            useSequential: config.useSequential !== false,  // 기본 true
            useMemory: config.useMemory !== false,  // 기본 true
            fallbackOnError: config.fallbackOnError !== false,  // 기본 true
            defaultModel: config.defaultModel || 'gemini-2.5-flash'
        };
        
        this.sessionId = `zen-integrated-${Date.now()}`;
        this.tokenUsage = 0;
        this.conversationHistory = [];
    }
    
    /**
     * 통합 실행 - 모든 MCP 자동 조율
     */
    async execute(task, options = {}) {
        const result = {
            success: false,
            data: null,
            steps: [],
            errors: []
        };
        
        try {
            // 1. Sequential Thinking (복잡한 작업만)
            if (this.config.useSequential && this.isComplexTask(task)) {
                try {
                    const structured = await this.callMCP('sequential-thinking', {
                        thought: task,
                        thoughtNumber: 1,
                        totalThoughts: 3
                    });
                    result.steps.push({ tool: 'sequential-thinking', status: 'success' });
                } catch (e) {
                    if (!this.config.fallbackOnError) throw e;
                    result.errors.push({ tool: 'sequential-thinking', error: e.message });
                }
            }
            
            // 2. 토큰 체크 및 모델 선택
            const model = this.tokenUsage > 150000 ? 'gemini-2.5-pro' : 'claude-opus-4-1';
            
            // 3. Zen 실행 (핵심 작업)
            const zenResult = await this.callMCP('zen', {
                method: options.method || 'chat',
                prompt: task,
                continuation_id: this.sessionId,
                model: options.model || model,
                files: options.files || [],
                confidence: options.confidence || 'exploring'
            });
            
            result.data = zenResult;
            result.steps.push({ tool: 'zen', status: 'success', model });
            
            // 4. Memory 저장 (중요 내용만)
            if (this.config.useMemory && zenResult.important) {
                try {
                    await this.callMCP('memory', {
                        method: 'create_entities',
                        entities: [{
                            name: `Task_${Date.now()}`,
                            entityType: 'Task',
                            observations: [task, zenResult.summary]
                        }]
                    });
                    result.steps.push({ tool: 'memory', status: 'success' });
                } catch (e) {
                    result.errors.push({ tool: 'memory', error: e.message });
                }
            }
            
            // 5. 자동 체크포인트
            if (this.config.autoCheckpoint && this.tokenUsage > this.config.checkpointThreshold) {
                try {
                    await this.callMCP('memory-keeper', {
                        method: 'checkpoint',
                        name: `auto_${Date.now()}`
                    });
                    result.steps.push({ tool: 'checkpoint', status: 'success' });
                } catch (e) {
                    result.errors.push({ tool: 'checkpoint', error: e.message });
                }
            }
            
            result.success = true;
            this.conversationHistory.push({ task, result: zenResult });
            
        } catch (error) {
            result.errors.push({ tool: 'general', error: error.message });
            
            // 실패 시 개별 실행 폴백
            if (this.config.fallbackOnError) {
                console.log('통합 실패, 개별 도구로 폴백...');
                result.data = await this.fallbackExecution(task, options);
            }
        }
        
        return result;
    }
    
    /**
     * 복잡도 판단
     */
    isComplexTask(task) {
        const complexKeywords = ['설계', '구조', '아키텍처', '분석', '디버깅', '최적화'];
        return complexKeywords.some(keyword => task.includes(keyword));
    }
    
    /**
     * MCP 호출 (실제 구현 시 적절한 프로토콜 사용)
     */
    async callMCP(server, params) {
        // 실제 MCP 호출 로직
        console.log(`Calling ${server} with:`, params);
        
        // 시뮬레이션
        return {
            success: true,
            response: `${server} executed`,
            continuation_id: this.sessionId
        };
    }
    
    /**
     * 폴백 실행 (개별 도구 사용)
     */
    async fallbackExecution(task, options) {
        console.log('개별 도구로 실행 중...');
        // 개별 MCP 직접 호출
        return { fallback: true, task };
    }
}

// 사용 예제
async function integratedWork() {
    const integration = new ZenIntegration({
        autoCheckpoint: true,
        checkpointThreshold: 0.7,
        defaultModel: 'gemini-2.5-flash'
    });
    
    // 간단한 작업
    await integration.execute("코드 리뷰", {
        method: 'codereview',
        files: ['./src/main.py']
    });
    
    // 복잡한 작업 (자동으로 Sequential Thinking 사용)
    await integration.execute("네이버 API 통합 아키텍처 설계", {
        method: 'thinkdeep',
        confidence: 'exploring'
    });
}

module.exports = ZenIntegration;