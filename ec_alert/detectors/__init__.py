from .detector_loading_time_by_device import LoadingTimeByDeviceDetector
from .detector_total_impressions import TotalImpressionsDetector
from .detector_total_revenue import TotalRevenueDetector
from .detector_mega_impressions import MegaImpressionsDetector
from .detector_roba_impressions import RobaImpressionsDetector
from .detector_ad_unit_load_time import AdUnitLoadTimeDetector

DETECTOR_CLASSES = {
    "TotalImpressionsDetector": TotalImpressionsDetector,
    "TotalRevenueDetector": TotalRevenueDetector,
    "MegaImpressionsDetector": MegaImpressionsDetector,
    "RobaImpressionsDetector": RobaImpressionsDetector,
    "AdUnitLoadTimeDetector": AdUnitLoadTimeDetector,
    "LoadingTimeByDeviceDetector": LoadingTimeByDeviceDetector,
}
