from ec_alert.detectors.manager import DetectorManager

if __name__ == "__main__":
    manager = DetectorManager()
    manager.run_all()
    print("✅ All active detectors evaluated.")
