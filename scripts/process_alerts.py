from alert.alert_manager import AlertManager

if __name__ == "__main__":
    manager = AlertManager()
    manager.process_pending_alerts()
    print("✅ Pending alerts processed.")
