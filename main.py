from utils.logger import logger
from data_module import DataModule
from position_manager import PositionManager
from signal_module import SignalModule
from order_executor import OrderExecutor
from risk_manager import RiskManager
from config import STOCK_CODE, INITIAL_POSITION, FORCE_BUYBACK_TIME
import schedule
import time
from datetime import datetime

class IntraDayFramework:
    def __init__(self):
        logger.info("=== A股日内波动捕捉框架 V1.0-P&L版启动 ===")
        self.data = DataModule()
        self.position = PositionManager()
        self.signal_gen = SignalModule()
        self.executor = OrderExecutor(self.position)
        self.risk = RiskManager()
        self.bar_counter = 0
        logger.info(f"目标股票: {STOCK_CODE}，初始持仓: {INITIAL_POSITION}股")

    def trading_job(self):
        now = datetime.now()
        current_time = now.strftime("%H:%M")
        if not ("09:30" <= current_time <= "14:57"):
            if current_time > "14:57":
                logger.info(f"[{current_time}] 已过交易时间窗口，跳过信号生成")
            return
        
        self.bar_counter += 1
        df = self.data.get_latest_minute_data(periods=100)
        if df.empty:
            return
        current_price = float(df.iloc[-1]['close'])          # 新增：取最新close价用于P&L
        current_df = df.copy()
        sig = self.signal_gen.generate_signal(current_df, self.bar_counter)
        
        if sig == "SELL":
            self.executor.execute_order(sig, self.bar_counter, current_price)   # 传price
        elif sig == "BUY_BACK":
            self.executor.execute_order(sig, self.bar_counter, current_price)
        
        logger.info(f"[{current_time}] 信号: {sig} | 持仓: {self.position.current_position} | 待回补: {self.position.sold_today} | 交易次数: {self.position.trade_count}")

    def force_buyback_job(self):
        logger.warning("=== 到达14:57，触发强制100%买回（持仓不变原则） ===")
        final_price = None
        df = self.data.get_latest_minute_data(periods=1)
        if not df.empty:
            final_price = float(df.iloc[-1]['close'])
        self.position.force_buy_back_all(final_price)
        
        status = self.position.get_status()
        logger.info("=== 当日交易结束 ===")
        logger.info(f"净持仓恢复: {status['net_position']}股 | 交易次数: {status['trade_count']} | 当日盈亏: {status['daily_pnl']} 元")
        logger.info("=== P&L报告结束 ===")

if __name__ == "__main__":
    framework = IntraDayFramework()
    schedule.every(1).minutes.do(framework.trading_job)
    schedule.every().day.at(FORCE_BUYBACK_TIME).do(framework.force_buyback_job)
    
    logger.info("框架实时调度已启动（交易时间严格限定9:30-14:57 + P&L计算）")
    logger.info("按 Ctrl+C 退出。")
    
    while True:
        schedule.run_pending()
        time.sleep(1)