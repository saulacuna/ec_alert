import json
import logging
from sqlalchemy import text
from ec_alert.detectors import DETECTOR_CLASSES
from db_connectors import mysql
from croniter import croniter
from datetime import datetime
from ec_alert.utils.json_utils import sanitize_json


class DetectorManager:
    """
    Manages the execution of all active detectors.
    Loads detector configurations from the database,
    evaluates each one, and inserts alerts if triggered.
    """

    def __init__(self):
        self.engine = mysql.start(db_name="alerts")
        logging.basicConfig(level=logging.INFO, format='[%(levelname)s] %(message)s')

    def get_active_detectors(self):
        """
        Retrieves all active detectors from the database.
        """
        with self.engine.connect() as conn:
            result = conn.execute(text("""
                SELECT id, detector_class, schedule, config
                FROM detector
                WHERE status = 'active'
            """)).mappings().fetchall()
        logging.info(f"Found {len(result)} active detectors.")
        return result

    def get_scheduled_detectors(self, now: datetime):
        """
        Returns only the detectors that should run at the given datetime,
        allowing for a small delay window (±10 seconds).
        """
        active = self.get_active_detectors()
        scheduled = []

        logging.info(f"🕒 now = {now.isoformat()}")

        for detector in active:
            schedule = detector.get("schedule")
            logging.info(f"📋 Checking detector {detector['detector_class']} with schedule: {schedule}")
            if not schedule:
                continue

            try:
                is_match = croniter.match(schedule, now)
                logging.info(f"  → croniter.match(): {is_match}")
            except Exception as e:
                logging.error(f"  ❌ Error in match(): {e}")
                continue

            if is_match:
                logging.info(f"  ✅ Scheduled: detector {detector['id']} -> {detector['detector_class']}")
                scheduled.append(detector)
            else:
                logging.info(f"  ⏭️ Skipped: not scheduled at this minute")

        return scheduled

    def run_all(self):
        """
        Runs evaluation for all active detectors and inserts alerts if triggered.
        """
        for row in self.get_active_detectors():
            self.run_single(row)

    def run_single(self, row):
        """
        Runs a single detector evaluation and inserts alert if needed.
        """
        detector_id = row["id"]
        class_name = row["detector_class"]
        raw_config = row["config"]
        config = json.loads(raw_config) if isinstance(raw_config, str) else (raw_config or {})
        config["__schedule__"] = row["schedule"]

        logging.info(f"🔎 Evaluating detector ID {detector_id} -> {class_name}")

        DetectorClass = DETECTOR_CLASSES[class_name]
        detector = DetectorClass(**config)

        results = detector.evaluate()

        if isinstance(results, dict):
            results = [results]

        for result in results:
            logging.info(f"Result for {class_name}: {json.dumps(sanitize_json(result), indent=2)}")

            if result.get("triggered"):
                description = result.get("description")
                periodicity = result.get("periodicity")
                evaluation_time = result.get("evaluation_time")
                lower_bound = result.get("lower_bound")
                upper_bound = result.get("upper_bound")
                alert_category = result.get("alert_category")
                desc_json = {
                    "message": description,
                    "periodicity": periodicity.upper() if periodicity else None,
                    "evaluation_time": evaluation_time,
                    "alert_category": alert_category
                }
                if lower_bound is not None:
                    desc_json["lower_bound"] = lower_bound
                if upper_bound is not None:
                    desc_json["upper_bound"] = upper_bound
                result["description"] = json.dumps(desc_json)
                logging.warning(f"⚠️ Triggered: inserting alert for detector ID {detector_id} -> {class_name}")
                self.insert_alert(detector_id, result)
            else:
                logging.info(f"✅ Not triggered: no alert for detector ID {detector_id} -> {class_name}")

    def insert_alert(self, detector_id, result):
        """
        Inserts the alert into the alerts.alert table.
        """
        insert_sql = text("""
            INSERT INTO alert (
                detector_id,
                description,
                kpi_value,
                kpi_value_absolute,
                threshold,
                visualization_link,
                notify_channel,
                alert_category,
                critical_alert
            ) VALUES (
                :detector_id,
                :description,
                :kpi_value,
                :kpi_value_absolute,
                :threshold,
                :visualization_link,
                :notify_channel,
                :alert_category,
                :critical_alert
            )
        """)

        with self.engine.connect() as conn:
            conn.execute(insert_sql, {
                "detector_id": detector_id,
                "description": result.get("description"),
                "kpi_value": result.get("kpi_value"),
                "kpi_value_absolute": result.get("kpi_value_absolute"),
                "threshold": result.get("threshold"),
                "visualization_link": result.get("visualization_link"),
                "notify_channel": result.get("channel"),
                "alert_category": result.get("alert_category"),
                "critical_alert": result.get("critical_alert", False)
            })
        logging.info(f"✅ Alert inserted for detector ID {detector_id}")

