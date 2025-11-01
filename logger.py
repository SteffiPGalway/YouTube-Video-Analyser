# logger.py
import logging
import os

LOG_FILE = "app.log"

# Ensure log file exists in writable directory
if not os.path.exists(LOG_FILE):
    with open(LOG_FILE, "w"):
        pass

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler()  # Also prints logs to Streamlit console
    ]
)

logger = logging.getLogger("YouTubeAnalyzer")
