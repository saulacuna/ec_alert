from asn1crypto.core import Boolean
from sqlalchemy import (
    Column, Integer, String, Text, Float, DateTime, ForeignKey, func, JSON
)
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class Detector(Base):
    __tablename__ = 'detector'
    __table_args__ = {
        'mysql_engine': 'InnoDB',
        'mysql_charset': 'utf8mb4',
        'schema': 'alerts',
    }

    id = Column(Integer, primary_key=True, autoincrement=True)
    detector_class = Column(String(255), nullable=False)
    schedule = Column(String(64), nullable=False)
    status = Column(String(16), nullable=False, default='inactive')
    config = Column(JSON, nullable=True)
    ts = Column(DateTime, server_default=func.now(), onupdate=func.now())


class Alert(Base):
    __tablename__ = 'alert'
    __table_args__ = {
        'mysql_engine': 'InnoDB',
        'mysql_charset': 'utf8mb4',
        'schema': 'alerts',
    }

    id = Column(Integer, primary_key=True, autoincrement=True)
    detector_id = Column(Integer, nullable=False)
    description = Column(Text, nullable=True)
    kpi_value = Column(Float, nullable=True)
    kpi_value_absolute = Column(Float, nullable=True)
    threshold = Column(Float, nullable=True)
    visualization_link = Column(String(1024), nullable=True)
    launched = Column(DateTime, nullable=True, default=None)
    ts = Column(DateTime, server_default=func.now(), onupdate=func.now())
    notify_channel = Column(String(100), nullable=False)
    alert_category = Column(String(50), default='default')
    critical_alert = Column(Boolean, default=False)