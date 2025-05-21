from .detector_total_impressions import TotalImpressionsDetector
from .detector_total_revenue import TotalRevenueDetector

DETECTOR_CLASSES = {
    "TotalImpressionsDetector": TotalImpressionsDetector,
    "TotalRevenueDetector": TotalRevenueDetector
}
