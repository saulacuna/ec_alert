from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional, Dict, List
from pathlib import Path

from ec_alert.detectors.detector_config import DetectorConfig
from ec_alert.alert.alert_result import AlertResult
from sqlalchemy import text
from db_connectors import mysql


@dataclass
class BaseDetector(ABC):
    """
    Abstract base detector with unified config and alert logic.
    """

    name: str = ""
    kpi_value: Optional[float] = None
    triggered: Optional[bool] = None
    config: DetectorConfig = field(init=False)

    def __init__(self, **kwargs):
        """
        Initializes the base detector with parsed DetectorConfig.
        """
        self.name = kwargs.get("name", self.__class__.__name__)
        self.kpi_value = None
        self.triggered = None
        self.config = DetectorConfig(kwargs, detector_class=self.__class__.__name__)

    @abstractmethod
    def evaluate(self) -> List[Dict]:
        """
        Executes the detector logic and returns one or more alerts.

        Returns:
            List[Dict]: List of AlertResult dictionaries.
        """
        pass

    def get_default_query_filename(self) -> str:
        """
        Returns the default SQL filename declared in the subclass.

        Returns:
            str: SQL filename.

        Raises:
            NotImplementedError: If the subclass has not defined `default_query_filename`.
        """
        if not hasattr(self.__class__, "default_query_filename"):
            raise NotImplementedError("Subclasses must define `default_query_filename` as a class attribute.")
        return self.__class__.default_query_filename


    def get_default_visualization_link(self) -> str:
        """
        Returns the default visualization link declared in the subclass.

        Returns:
            str: Visualization URL.

        Raises:
            NotImplementedError: If the subclass has not defined `default_visualization_link`.
        """
        if not hasattr(self.__class__, "default_visualization_link"):
            raise NotImplementedError("Subclasses must define `default_visualization_link` as a class attribute.")
        return self.__class__.default_visualization_link

    def get_database_name(self) -> str:
        """
        Returns the default database name declared in the subclass.

        Returns:
            str: Database name.

        Raises:
            NotImplementedError: If the subclass has not defined `default_database_name`.
        """
        value = getattr(self, "default_database_name", None)
        if value is None:
            raise NotImplementedError("Subclasses must implement `default_database_name` as a class attribute.")
        return value


    def fetch_query_results(self, fetch: str = "all") -> List[Dict]:
        """
        Executes the detector's SQL query and returns the results safely.

        Args:
            fetch (str): Either 'all' or 'one', depending on expected results.

        Returns:
            List[Dict]: List of rows (or single row wrapped in list if fetch='one').

        Raises:
            Returns an AlertResult wrapped in a list if execution fails.
        """
        try:
            with mysql.start(self.get_database_name()).connect() as conn:
                query = self.load_query()
                result_proxy = conn.execute(text(query)).mappings()
                rows = [dict(result_proxy.fetchone())] if fetch == "one" else [dict(row) for row in
                                                                               result_proxy.fetchall()]
                return rows
        except Exception as e:
            return [AlertResult(
                triggered=True,
                description=f"Query execution failed: {e}",
                threshold=self.config.threshold(),
                channel=self.config.channel,
                visualization_link=self.config.visualization_link or self.get_default_visualization_link()
            ).to_dict()]

    def load_query(self) -> str:
        """
        Loads SQL content using config path or derived default.

        Returns:
            str: SQL query string.
        """
        filename = self.config.query_path or self.get_default_query_filename()
        path = self.resolve_query_path(filename)
        if not path.exists():
            raise FileNotFoundError(f"Query file not found: {path}")
        return path.read_text(encoding="utf-8")

    def get_local_query_path(self, filename: str) -> Path:
        """
        Returns the absolute path to a SQL file in the local dev filesystem.

        Args:
            filename (str): SQL file name.

        Returns:
            Path: Resolved full path to the file.
        """
        filename = Path(filename).name
        base = Path(__file__).resolve().parent.parent / "queries"
        return (base / filename).resolve()

    def resolve_query_path(self, filename: str) -> Path:
        """
        Resolves SQL file path, supporting both local and packaged installations.

        Args:
            filename (str): SQL file name.

        Returns:
            Path: Resolved query file path.
        """
        filename = Path(filename).name
        try:
            from importlib_resources import files
            return files("queries").joinpath(filename)
        except (ImportError, ModuleNotFoundError):
            return self.get_local_query_path(filename)

    def build_alerts_from_rows(
        self,
        rows: List[dict],
        *,
        key_field: str,
        value_field: str,
        description_template: str
    ) -> List[Dict]:
        """
        Helper to build AlertResult dicts from SQL result rows.

        Args:
            rows (List[dict]): SQL result rows.
            key_field (str): Field used to segment thresholds.
            value_field (str): Field with the KPI value.
            description_template (str): Markdown template using {key}, {value}, {threshold}.

        Returns:
            List[Dict]: AlertResult dictionaries (one per violated threshold).
        """
        thresholds = self.config.threshold_config
        common = {
            "visualization_link": self.config.visualization_link or self.get_default_visualization_link(),
            "channel": self.config.channel,
        }

        return [
            AlertResult.from_row_dict(
                row,
                threshold=thresholds.get(row[key_field]),
                key_field=key_field,
                value_field=value_field,
                description_template=description_template,
                **common
            ).to_dict()
            for row in rows
            if float(row[value_field]) < thresholds.get(row[key_field])
        ]