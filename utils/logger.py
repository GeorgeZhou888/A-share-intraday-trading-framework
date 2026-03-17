from loguru import logger
import sys
from pathlib import Path

def setup_logger():
    log_path = Path("logs")
    log_path.mkdir(exist_ok=True)
    logger.remove()
    logger.add(sys.stdout, level="INFO", format="<green>{time:HH:mm:ss}</green> | <level>{message}</level>")
    logger.add(log_path / "intra_day_{time:YYYY-MM-DD}.log", rotation="1 day", level="DEBUG")
    return logger

logger = setup_logger()