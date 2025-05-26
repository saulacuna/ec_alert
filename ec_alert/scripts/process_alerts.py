from ec_alert.alert.alert_manager import AlertManager
import logging

for handler in logging.root.handlers[:]:
    logging.root.removeHandler(handler)

logging.basicConfig(level=logging.INFO, format='[%(levelname)s] %(message)s')

if __name__ == "__main__":
    manager = AlertManager()
    manager.process_pending_alerts()
    print("✅ Pending alerts processed.")
