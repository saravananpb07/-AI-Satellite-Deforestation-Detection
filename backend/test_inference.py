import sys
from app.ai.inference import run_inference
from app.config.settings import get_settings

settings = get_settings()
settings.demo_mode = False

try:
    run_inference("dummy_image.jpg", 100.0)
    print("SUCCESS: Inference ran")
except Exception as e:
    print(f"ERROR: {e}")
    sys.exit(1)
