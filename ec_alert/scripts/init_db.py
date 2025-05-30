from ec_alert.db_models.models import Base
from db_connectors import mysql

if __name__ == "__main__":
    engine = mysql.start(db_name="alerts")
    Base.metadata.create_all(engine)
    print("✅ Tables created in schema 'alerts'")
