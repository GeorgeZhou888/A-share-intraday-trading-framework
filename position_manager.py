from utils.logger import logger
from config import INITIAL_POSITION, MAX_SINGLE_SELL_PCT, MIN_POSITION_PCT

class PositionManager:
    def __init__(self):
        self.initial_position = INITIAL_POSITION
        self.current_position = INITIAL_POSITION
        self.sold_today = 0
        self.trade_count = 0
        self.daily_pnl = 0.0                    # 新增：当日盈亏（元）
        self.trade_history = []                 # 新增：成交记录
        logger.info(f"仓位管理器初始化（P&L版），初始持仓: {INITIAL_POSITION}股")

    def sell(self, amount: float, price: float = None):
        if amount <= 0 or self.trade_count >= 30:
            return 0
        max_can_sell = min(self.current_position, int(self.initial_position * MAX_SINGLE_SELL_PCT))
        actual_sell = min(int(round(amount)), max_can_sell)
        if actual_sell < 1:
            return 0
        new_position = self.current_position - actual_sell
        if new_position < int(self.initial_position * MIN_POSITION_PCT):
            logger.warning(f"【持仓保护触发】拟卖出后低于85%，拒绝本次卖出")
            return 0
        
        self.current_position = new_position
        self.sold_today += actual_sell
        self.trade_count += 1
        
        if price:
            income = actual_sell * price
            self.daily_pnl += income
            self.trade_history.append(f"SELL {actual_sell}股 @ {price:.2f} → +{income:.2f}元")
            logger.info(f"执行卖出 {actual_sell}股 @ {price:.2f}，收入 +{income:.2f}元")
        else:
            logger.info(f"执行卖出 {actual_sell}股")
        
        return actual_sell

    def buy_back(self, amount: float, price: float = None):
        if amount <= 0 or self.sold_today <= 0 or self.trade_count >= 30:
            return 0
        actual_buy = min(int(round(amount)), self.sold_today)
        if actual_buy < 1:
            return 0
        
        self.current_position += actual_buy
        self.sold_today -= actual_buy
        self.trade_count += 1
        
        if price:
            cost = actual_buy * price
            self.daily_pnl -= cost
            self.trade_history.append(f"BUY_BACK {actual_buy}股 @ {price:.2f} → -{cost:.2f}元")
            logger.info(f"执行买回 {actual_buy}股 @ {price:.2f}，成本 -{cost:.2f}元")
        else:
            logger.info(f"执行买回 {actual_buy}股")
        
        return actual_buy

    def force_buy_back_all(self, final_price: float = None):
        if self.sold_today > 0:
            if final_price:
                cost = self.sold_today * final_price
                self.daily_pnl -= cost
                logger.info(f"强制回补 {self.sold_today}股 @ {final_price:.2f} → 成本 -{cost:.2f}元")
            else:
                logger.warning(f"【强制回补】{self.sold_today}股全部买回（无价格记录）")
            self.current_position += self.sold_today
            self.sold_today = 0
        self.current_position = self.initial_position
        assert self.current_position == self.initial_position
        return self.current_position

    def get_status(self):
        return {
            "net_position": self.current_position,
            "sold_today": self.sold_today,
            "trade_count": self.trade_count,
            "daily_pnl": round(self.daily_pnl, 2),
            "is_compliant": self.sold_today == 0 and self.current_position == self.initial_position
        }