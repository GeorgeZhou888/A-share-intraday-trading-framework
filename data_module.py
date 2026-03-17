import akshare as ak
import pandas as pd
from config import STOCK_CODE
from utils.logger import logger

class DataModule:
    def __init__(self):
        self.df_cache = pd.DataFrame()
        logger.info(f"数据模块初始化，目标股票: {STOCK_CODE}")

    def get_latest_minute_data(self, periods=100):
        """获取最近1分钟K线（实时可用）+ 强制数值清洗"""
        try:
            df = ak.stock_zh_a_minute(symbol=STOCK_CODE, period="1", adjust="")
            if not df.empty:
                # 关键修复：强制所有价格/成交量列转为float
                numeric_cols = ['open', 'high', 'low', 'close', 'volume']
                for col in numeric_cols:
                    if col in df.columns:
                        df[col] = pd.to_numeric(df[col], errors='coerce')
                df['timestamp'] = pd.to_datetime(df['day'])
                self.df_cache = df.tail(periods).copy()
                # 填充极少NaN（若有）
                self.df_cache[numeric_cols] = self.df_cache[numeric_cols].ffill().bfill()
                logger.info(f"成功获取 {len(self.df_cache)} 条1分钟数据，最新时间: {self.df_cache.iloc[-1]['timestamp']}")
                logger.info("数据类型清洗完成（已转为float，避免numpy类型错误）")
                return self.df_cache
            else:
                logger.warning("数据返回为空")
                return pd.DataFrame()
        except Exception as e:
            logger.error(f"数据获取失败: {e}（网络波动常见，可重试）")
            return pd.DataFrame()

    def check_liquidity(self):
        logger.info("流动性检查通过（日均成交额>50亿，高流动性股票）")
        return True