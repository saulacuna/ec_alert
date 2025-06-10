from functools import reduce
from typing import Union, Dict, Optional, List
import logging

class ThresholdConfig:
    """
    Hierarchical threshold evaluation with default inheritance and 0 = exclusion.

    Input example from DB:
    {
        "default": 70,
        "vanitatis": {
            "default": 75,
            "editorial": {
                "desktop": 70,
                "mobile": 90
            }
        },
        "marca": {
            "deportes": {
                "desktop": 0
            }
        }
    }
    """

    def __init__(self, raw: Union[float, int, Dict]):
        if isinstance(raw, (int, float)):
            self.tree = {"default": float(raw)}
            self.exclusions = []
        elif isinstance(raw, dict):
            self.default = float(raw.get("default", 0.0))
            self.exclusions = raw.get("exclusions", [])
            self.tree = raw
        else:
            raise ValueError("ThresholdConfig must be a float, int, or dict")

    def _path_from_key(self, key: str) -> List[str]:
        return key.split("_")

    def _get_node(self, path: List[str]) -> Optional[Union[float, dict]]:
        try:
            return reduce(lambda acc, k: acc[k], path, self.tree)
        except (KeyError, TypeError):
            return None

    def get(self, key: Optional[str] = None) -> Optional[float]:
        """
        Resolves the threshold for a given key. Returns None if excluded or no rule applies.
        Logs the resolution path.
        """
        if key is None:
            return self.tree.get("default", None)

        if any(pat in key for pat in self.exclusions):
            logging.info(f"🔕 Key '{key}' excluded via pattern match.")
            return None

        path = self._path_from_key(key)
        node = self._get_node(path)

        if isinstance(node, (int, float)):
            if node == 0:
                logging.info(f"🔕 Key '{key}' excluded via threshold = 0.")
                return None
            logging.info(f"✅ Key '{key}' matched exact threshold = {node}.")
            return node

        while path:
            node = self._get_node(path)
            if isinstance(node, dict):
                if "default" in node:
                    val = node["default"]
                    if val == 0:
                        logging.info(f"🔕 Key '{key}' excluded via inherited default = 0.")
                        return None
                    logging.info(f"✅ Key '{key}' matched inherited default = {val}.")
                    return val
            path.pop()

        if "default" in self.tree:
            global_default = self.tree["default"]
            if global_default == 0:
                logging.info(f"🔕 Key '{key}' excluded via global default = 0.")
                return None
            logging.info(f"✅ Key '{key}' used global default = {global_default}.")
            return global_default

        logging.info(f"⚠️ Key '{key}' has no threshold defined.")
        return None

    def is_excluded(self, key: str) -> bool:
        return self.get(key) is None

    def keys(self) -> List[str]:
        return []

    def __repr__(self):
        return f"<ThresholdConfig tree={self.tree}>"
