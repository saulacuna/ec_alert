import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional, Dict, List
from pathlib import Path

from ec_alert.detectors.detector_config import DetectorConfig
from ec_alert.alert.alert_result import AlertResult
from sqlalchemy import text
from db_connectors import mysql
from datetime import datetime, timedelta
import operator
from typing import Callable


@dataclass
class BaseDetector(ABC):
    """
    Abstract base detector with unified config and alert logic.
    """

    name: str = ""
    kpi_value: Optional[float] = None
    triggered: Optional[bool] = None
    critical_alert: Optional[bool] = None
    config: DetectorConfig = field(init=False)

    def __init__(self, **kwargs):
        """
        Initializes the base detector with parsed DetectorConfig.
        """
        logging.basicConfig(level=logging.INFO, format='[%(levelname)s] %(message)s')
        self.name = kwargs.get("name", self.__class__.__name__)
        self.kpi_value = None
        self.kpi_value_absolute = None
        self.triggered = None
        self.critical_alert = False
        self.zscore = None
        self.schedule = kwargs.pop("__schedule__", None)
        self.config = DetectorConfig(kwargs, detector_class=self.__class__.__name__)

    @abstractmethod
    def evaluate(self) -> List[Dict]:
        """
        Executes the detector logic and returns one or more alerts.

        Returns:
            List[Dict]: List of AlertResult dictionaries.
        """
        pass

    def critical_evaluate(self, zscore, zscore_threshold: Optional[float] = None, **context):
        """
        Executes the critical detector logic using double control:
        1. Alert must be triggered
        2. Z-score must be >= threshold
        3. Additional verification based on detector type (if implemented)

        Subclasses can override _additional_verification() for custom critical evaluation logic.

        Args:
            zscore (float): Z-score value from query result
            zscore_threshold (float): Optional override for minimum z-score; defaults to detector config.
            **context: Additional context data for verification (percentage, avg, stddev, etc.)
        """
        threshold = (
            zscore_threshold if zscore_threshold is not None else self.config.critical_zscore_threshold
        )
        if self.triggered and abs(zscore) >= threshold:
            if self._additional_verification(zscore, threshold, **context):
                self.critical_alert = True

    def _additional_verification(self, zscore, zscore_threshold: float, **context) -> bool:
        """
        Additional verification logic that can be overridden by subclasses.
        Default implementation returns True (no additional verification).
        
        Args:
            zscore (float): Z-score value
            zscore_threshold (float): Base z-score threshold
            **context: Additional context data from the specific detector
            
        Returns:
            bool: True if additional verification passes
        """
        return True

    def critical_evaluate_from_rows(self, rows: List[Dict], zscore_field: str = "zscore"):
        """
        Centralized evaluation of critical_alert based on zscore in rows.
        Now passes contextual data to critical_evaluate for enhanced verification.
        Sets self.critical_alert to True if any row meets both zscore and additional criteria.
        """
        for row in rows:
            z = row.get(zscore_field)
            if z is not None:
                try:
                    z = float(z)
                    self.critical_evaluate(zscore=z, **row)
                    if self.critical_alert:
                        return
                except (ValueError, TypeError):
                    continue

    def is_row_critical(
        self,
        row: Dict,
        zscore_field: str = "zscore",
        zscore_threshold: Optional[float] = None
    ) -> bool:
        """
        Evaluates if a single row meets critical criteria without affecting detector state.
        Useful for individual row evaluation in build_alerts_from_rows.
        
        Args:
            row (Dict): Row data from query results
            zscore_field (str): Field name containing the z-score
            zscore_threshold (float): Minimum z-score for critical alert
            
        Returns:
            bool: True if row meets critical criteria
        """

        z = row.get(zscore_field)
        logging.debug(f"  z from row: {z}")
        
        if z is None:
            logging.info(f"  ❌ zscore field '{zscore_field}' not found in row")
            return False
            
        threshold = (
            zscore_threshold if zscore_threshold is not None else self.config.critical_zscore_threshold
        )

        try:
            z = float(z)
            logging.debug(f"  z as float: {z}")
            logging.debug(f"  abs(z): {abs(z)}")
            logging.debug(f"  abs(z) >= zscore_threshold: {abs(z)} >= {threshold} = {abs(z) >= threshold}")

            if abs(z) >= threshold:
                logging.debug(f"  ✅ Base condition met, calling _additional_verification...")
                row_context = {k: v for k, v in row.items() if k != zscore_field}
                return self._additional_verification(z, threshold, **row_context)
            else:
                logging.debug(f"  ❌ Base condition not met, returning False")
                return False
        except (ValueError, TypeError) as e:
            logging.ERROR(f"  ❌ Error converting zscore to float: {e}")
            return False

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
                if fetch == "one":
                    row = result_proxy.fetchone()
                    if row is None:
                        return []
                    return [dict(row)]
                else:
                    return [dict(row) for row in result_proxy.fetchall()]
        except Exception as e:
            return [AlertResult(
                triggered=True,
                description=f"Query execution failed: {e}",
                threshold=self.config.threshold(),
                channel=self.config.channel,
                visualization_link=self.config.visualization_link or self.get_default_visualization_link(),
                alert_category=self.config.alert_category,
                critical_alert=self.critical_alert,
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
            description_template: str,
            comparator: Callable[[float, float], bool] = operator.le
    ) -> List[Dict]:
        """
        Helper to build AlertResult dicts from SQL result rows.

        Args:
            rows (List[dict]): SQL result rows.
            key_field (str): Field used to segment thresholds.
            value_field (str): Field with the KPI value.
            description_template (str): Markdown template using {key}, {value}, {threshold}.
            comparator (Callable): Comparison function (e.g., operator.lt or operator.gt).

        Returns:
            List[Dict]: AlertResult dictionaries (one per violated threshold).
        """
        logging.debug(f"🔍 DEBUG build_alerts_from_rows called:")
        logging.debug(f"  Total rows: {len(rows)}")
        logging.debug(f"  key_field: {key_field}")
        logging.debug(f"  value_field: {value_field}")
        
        thresholds = self.config.threshold_config
        common = {
            "visualization_link": self.config.visualization_link or self.get_default_visualization_link(),
            "channel": self.config.channel,
            "periodicity": self.periodicity,
            "evaluation_time": self.evaluation_time,
            "alert_category": self.config.alert_category
        }

        results = []
        for i, row in enumerate(rows):
            print(f"  🔍 Processing row {i+1}/{len(rows)}:")
            key = row.get(key_field)
            threshold = thresholds.get(key)
            
            logging.debug(f"    key: {key}")
            logging.debug(f"    threshold: {threshold}")
            
            if threshold is None:
                logging.info(f"    ⚠️ Skipping - no threshold found for key '{key}'")
                continue

            value = float(row[value_field])
            comparison_result = comparator(value, threshold)
            logging.debug(f"    value: {value}")
            logging.debug(f"    comparator({value}, {threshold}): {comparison_result}")
            
            if comparison_result:
                logging.debug(f"    ✅ Threshold violated, calling is_row_critical...")
                row_is_critical = self.is_row_critical(row)
                logging.debug(f"    is_row_critical result: {row_is_critical}")
                
                alert = AlertResult.from_row_dict(
                    row,
                    threshold=threshold,
                    key_field=key_field,
                    value_field=value_field,
                    description_template=description_template,
                    **common
                ).to_dict()

                alert["critical_alert"] = row_is_critical
                results.append(alert)
                logging.debug(f"    ✅ Alert created with critical_alert: {row_is_critical}")
            else:
                logging.info(f"    ❌ Threshold not violated, skipping")

        return results

    @property
    def periodicity(self) -> Optional[str]:
        """
        Infers the periodicity based on the cron schedule string.

        Returns:
            str: 'hourly', 'daily', 'weekly', 'monthly', or None if cannot be inferred.
        """
        if not self.schedule:
            return None
        try:
            fields = self.schedule.strip().split()
            if len(fields) != 5:
                return None
            _, hour, day, month, weekday = fields
            if day != "*" or month != "*":
                return "monthly"
            if weekday != "*":
                return "weekly"
            if hour != "*" and day == "*" and month == "*" and weekday == "*":
                return "daily"
            if hour == "*" and day == "*" and month == "*" and weekday == "*":
                return "hourly"
            return None
        except Exception:
            return None

    from datetime import datetime, timedelta

    @property
    def evaluation_time(self) -> Optional[str]:
        """
        Calculates the effective evaluation timestamp based on the query_timedelta,
        adapting the formatting to the granularity of the unit.

        Returns:
            str: Formatted datetime string representing the evaluated time.
        """
        delta_config = self.config.get_timedelta()
        if not delta_config:
            return None
        try:
            unit = delta_config["unit"]
            delta = int(delta_config["delta"])
            delta_kwargs = {unit: delta}
            ts = datetime.now() - timedelta(**delta_kwargs)

            if unit == "hours":
                return ts.strftime("%Y-%m-%d %H:00:00")
            elif unit == "days":
                return ts.strftime("%Y-%m-%d")
            elif unit == "weeks":
                return ts.strftime("Week of %Y-%m-%d")
            elif unit == "months":
                return ts.strftime("%Y-%m")
            else:
                return ts.isoformat()
        except Exception as e:
            logging.warning(f"⚠️ Failed to compute evaluation_time: {e}")
            return None
