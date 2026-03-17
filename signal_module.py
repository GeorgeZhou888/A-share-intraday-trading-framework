import pandas as pd
from config import BOLL_PERIOD, BOLL_STD, COOLING_BARS
from utils.logger import logger

class SignalModule:
    def __init__(self):
        logger.info("信号模块初始化 - 布林带(20,2) 高抛低吸（修复版+冷却机制）")
        self.last_sell_bar = -COOLING_BARS
        self.last_buy_bar = -COOLING_BARS
    
    def generate_signal(self, df: pd.DataFrame, current_bar_idx: int):
        if len(df) < BOLL_PERIOD:
            return "HOLD"
        df = df.copy()
        df['close'] = pd.to_numeric(df['close'], errors='coerce')
        df['middle'] = df['close'].rolling(BOLL_PERIOD).mean()
        df['std'] = df['close'].rolling(BOLL_PERIOD).std()
        df['upper'] = df['middle'] + BOLL_STD * df['std']
        df['lower'] = df['middle'] - BOLL_STD * df['std']
        
        current = df.iloc[-1]
        if pd.isna(current['close']) or pd.isna(current['upper']):
            return "HOLD"
        
        if current['close'] > current['upper'] * 0.999:
            if current_bar_idx - self.last_sell_bar >= COOLING_BARS:
                self.last_sell_bar = current_bar_idx
                logger.info(f"【卖出信号】价格 {current['close']:.2f} > 上轨（冷却通过）")
                return "SELL"
        elif current['close'] < current['lower'] * 1.001:
            if current_bar_idx - self.last_buy_bar >= COOLING_BARS:
                self.last_buy_bar = current_bar_idx
                logger.info(f"【买回信号】价格 {current['close']:.2f} < 下轨（冷却通过）")
                return "BUY_BACK"
        return "HOLD"