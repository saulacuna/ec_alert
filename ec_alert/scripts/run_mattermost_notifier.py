from ec_alert.mattermost_notifier.notifier import MattermostNotifier
from ec_alert.alert.alert_formatter import build_alert_payload

if __name__ == "__main__":
    notifier = MattermostNotifier()

    test_alert = {
        "detector_class": "TestDetector",
        "description": '{"message": "Test alerta de ejemplo", "periodicity": "HOURLY", "evaluation_time": "2025-07-08 10:00:00", "lower_bound": 10.5, "upper_bound": 25.0}',
        "kpi_value": 18.4,
        "kpi_value_absolute": 74,
        "threshold": 15.0,
        "visualization_link": "https://grafana.localhost/alert-detail",
        "alert_category": "traffic",
        "channel": "alert-sre-test"
    }

    alert_obj = build_alert_payload(test_alert)
    alert_obj.webhook = notifier.webhook
    alert_obj.send()
    print("✅ Test alert built and sent to Mattermost")
