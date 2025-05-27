from .detector_total_impressions import TotalImpressionsDetector
from .detector_total_revenue import TotalRevenueDetector
from .detector_mega_impressions import MegaImpressionsDetector
from .detector_roba_impressions import RobaImpressionsDetector

DETECTOR_CLASSES = {
    "TotalImpressionsDetector": TotalImpressionsDetector,
    "TotalRevenueDetector": TotalRevenueDetector,
    "MegaImpressionsDetector": MegaImpressionsDetector,
    "RobaImpressionsDetector": RobaImpressionsDetector,
}
