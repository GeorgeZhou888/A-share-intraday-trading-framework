from utils.logger import logger
from config import BUY_BACK_RATIO

class OrderExecutor:
    def __init__(self, position_manager):
        self.position = position_manager
    
    def execute_order(self, signal, current_bar_idx: int, price: float = None):
        if signal == "SELL":
            amount = self.position.current_position * 0.06
            actual = self.position.sell(amount, price)
            logger.info(f"订单执行：卖出 {actual}股")
            return actual
        elif signal == "BUY_BACK":
            amount = self.position.sold_today * BUY_BACK_RATIO
            if amount >= 100:
                actual = self.position.buy_back(amount, price)
                logger.info(f"订单执行：买回 {actual}股")
                return actual
        return 0