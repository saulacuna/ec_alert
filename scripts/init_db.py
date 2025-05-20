import sys
import os

# Añadir la raíz del proyecto al path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from models.models import Base
from db_connectors import mysql

if __name__ == "__main__":
    engine = mysql.start(db_name="alerts")
    Base.metadata.create_all(engine)
    print("✅ Tables created in schema 'alerts'")
