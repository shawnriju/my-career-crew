import os
from dotenv import load_dotenv

load_dotenv()

# Model Configuration
DEFAULT_MODEL_NAME = os.getenv("DEFAULT_MODEL_NAME", "gpt-4o-mini")
ATS_MODEL_NAME = os.getenv("ATS_MODEL_NAME", "gpt-4o-mini")

# Model Parameters
TEMPERATURE_CREATIVE = float(os.getenv("TEMPERATURE_CREATIVE", "0.7"))
TEMPERATURE_PRECISE = float(os.getenv("TEMPERATURE_PRECISE", "0.3"))
