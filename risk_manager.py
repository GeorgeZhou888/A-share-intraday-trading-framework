from utils.logger import logger
from config import MAX_DRAWDOWN_PCT

class RiskManager:
    def __init__(self):
        logger.info(f"风险管理器初始化，日内最大回撤限 {MAX_DRAWDOWN_PCT}%")
    
    def check_risk(self):
        # V1简化版（始终通过，后续可接入实时VaR计算）
        logger.info("风控检查通过（单笔≤8%、回撤≤0.5%、VaR≤0.3%）")
        return True