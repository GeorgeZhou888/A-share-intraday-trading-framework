# config.py - Day 2 修复版
STOCK_CODE = "sh600519"          
INITIAL_POSITION = 100000        
MAX_SINGLE_SELL_PCT = 0.08       
FORCE_BUYBACK_TIME = "14:57"     

BOLL_PERIOD = 20                 
BOLL_STD = 2.0                   
MAX_DRAWDOWN_PCT = 0.5           

# 新增修复参数（硬编码，严格保护）
MIN_POSITION_PCT = 0.85          # 净持仓最低85%初始（波动上限±15%）
COOLING_BARS = 5                 # 信号冷却期（根K线）
MAX_TRADES_PER_DAY = 30          # 日内交易次数上限
BUY_BACK_RATIO = 0.40            # 买回比例优化为40%