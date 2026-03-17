from utils.logger import logger
from data_module import DataModule
from position_manager import PositionManager
from config import STOCK_CODE, INITIAL_POSITION

if __name__ == "__main__":
    logger.info("=== A股日内波动捕捉框架 Day 1 测试启动 ===")
    logger.info(f"目标股票: {STOCK_CODE}，初始持仓: {INITIAL_POSITION}股")

    data = DataModule()
    position = PositionManager()

    # 测试数据获取（验证流动性+实时K线）
    df = data.get_latest_minute_data(periods=20)
    if not df.empty:
        print("\n最新1分钟数据预览（最后3条）:")
        print(df.tail(3)[['timestamp', 'open', 'high', 'low', 'close', 'volume']])

    # 测试仓位管理 + 强制回补（严格遵守持仓不变）
    position.sell(5000)
    position.buy_back(2000)
    status = position.get_status()
    print(f"\n仓位状态: {status}")

    position.force_buy_back_all()
    print("强制回补测试完成，净持仓应恢复初始值")

    logger.info("=== Day 1 测试完成 ===\n请把完整控制台输出（包括所有日志）复制回复给我，我将立即确认并启动Day 2（信号模块+定时调度）。")