# 간단한 로깅 유틸리티 (임시 우회용)
import logging

def get_logger(name):
    """간단한 로거 반환"""
    logger = logging.getLogger(name)
    logger.setLevel(logging.ERROR)  # 오버플로우 방지를 위해 ERROR 레벨만
    
    # 핸들러가 없을 때만 추가
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setLevel(logging.ERROR)
        formatter = logging.Formatter('%(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    
    return logger
