from ec_alert.mattermost_notifier.notifier import MattermostNotifier

if __name__ == "__main__":
    notifier = MattermostNotifier()

    # Example alert data for test
    test_alert = {
        "description": "SOLO PRUEBA: Intento 2. PD. SOY SAUL 🤪",
        "kpi_value": 65.3,
        "threshold": 80.0,
        "visualization_link": "https://grafana.localhost/alert-detail",
        "channel": "alertas-sre"
    }

    notifier.send_alert(test_alert)
    print("✅ Test alert sent to Mattermost")

