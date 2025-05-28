import logging
import os
import yaml
from dotenv import load_dotenv
from ec_alert.utils.alert_formatter import build_alert_payload

ENV_PATH = os.getenv("ECPY_CRED_PATH", "./config/config.yml")
load_dotenv()

class MattermostNotifier:
    """
    Handles the delivery of alert messages to a Mattermost channel using ec_mattermost wrapper.
    """

    def __init__(self):
        with open(ENV_PATH) as f:
            raw_config = yaml.load(f, Loader=yaml.FullLoader)
        self.webhook = raw_config["mattermost"]["webhook"]
        logging.info("📡 MattermostNotifier initialized (webhook loaded)")

    def send_alert(self, alert_data):
        """
        Sends a formatted alert message to Mattermost.

        Args:
            alert_data (dict): Dictionary with alert fields including description, threshold, etc.
                Must contain:
                    - description (str)
                    - kpi_value (float)
                    - threshold (float)
                    - visualization_link (str)
                    - channel (str)
        """
        channel = alert_data.get("channel")
        if not channel:
            raise ValueError("No channel specified in alert data.")

        alert = build_alert_payload(alert_data)
        alert.webhook = self.webhook
        alert.send()

        logging.info(f"📨 Alert sent to Mattermost channel '{alert.channel}'")
