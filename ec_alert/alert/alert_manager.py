from sqlalchemy import text
from db_connectors import mysql
from ec_alert.mattermost_notifier.notifier import MattermostNotifier
import logging

class AlertManager:
    """
    Manages pending alerts stored in the alerts.alert table.
    Responsible for:
      - Retrieving alerts not yet launched (launched IS NULL)
      - Sending notifications (e.g., to Mattermost)
      - Marking alerts as launched with current timestamp
    """

    def __init__(self):
        self.engine = mysql.start(db_name="alerts")
        self.notifier = MattermostNotifier()
        logging.basicConfig(level=logging.INFO, format='[%(levelname)s] %(message)s')

    def get_pending_alerts(self):
        """
        Returns all alerts that have not yet been launched.
        """
        with self.engine.connect() as conn:
            result = conn.execute(text("""
            SELECT d.detector_class, a.*
            FROM alerts.alert a
            JOIN alerts.detector d ON a.detector_id = d.id
            WHERE a.launched IS NULL
            ORDER BY a.ts
            """)).mappings().fetchall()
        logging.info(f"🔔 Found {len(result)} pending alerts.")
        return result

    def mark_as_launched(self, alert_id):
        """
        Marks a given alert as launched by setting the launched timestamp to NOW().
        """
        with self.engine.connect() as conn:
            conn.execute(text("""
                UPDATE alerts.alert
                SET launched = NOW()
                WHERE id = :alert_id
            """), {"alert_id": alert_id})
        logging.info(f"✅ Alert ID {alert_id} marked as launched.")

    def process_pending_alerts(self):
        """
        Processes all pending alerts.
        Sends them to Mattermost and marks as launched.
        """
        alerts = self.get_pending_alerts()
        for alert in alerts:
            payload = {
                "detector_class": alert["detector_class"],
                "description": alert["description"],
                "kpi_value": alert["kpi_value"],
                "kpi_value_absolute": alert["kpi_value_absolute"],
                "threshold": alert["threshold"],
                "visualization_link": alert["visualization_link"],
                "channel": alert["notify_channel"],
                "alert_category": alert["alert_category"],
                "critical_alert": alert["critical_alert"]
            }
            self.notifier.send_alert(payload)
            self.mark_as_launched(alert["id"])
