import json
import sys
import os
sys.path.insert(0, os.getcwd())
# sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from db_connectors import mysql
from detectors import DETECTOR_CLASSES
from sqlalchemy import text

def run_first_active_detector():
    engine = mysql.start(db_name="alerts")

    with engine.connect() as conn:
        result = conn.execute(text("""
            SELECT id, detector_class, config
            FROM detector
            WHERE status = 'active'
            ORDER BY id ASC
            LIMIT 1
        """)).mappings().fetchone()
        # print(result)
        if not result:
            print("❌ No active detectors found.")
            # return

    detector_id = result["id"]
    class_name = result["detector_class"]
    raw_config = result["config"]
    config = json.loads(raw_config) if isinstance(raw_config, str) else (raw_config or {})

    DetectorClass = DETECTOR_CLASSES[class_name]
    detector = DetectorClass(**config)

    print(f"▶️ Running detector: {class_name} (id={detector_id})")
    output = detector.evaluate()
    print("✅ Result:", json.dumps(output, indent=2))

if __name__ == "__main__":
    run_first_active_detector()
