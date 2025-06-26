from .detector_ad_unit_tag_to_req_load_time import AdUnitTagToReqLoadTimeDetector
from .detector_ad_unit_nav_to_req_load_time import AdUnitNavToReqLoadTimeDetector
from .detector_creative_load_time import CreativeLoadTimeDetector
from .detector_ad_unit_nav_to_tag_load_time import AdUnitNavToTagLoadTimeDetector
from .detector_paywall_dynamic_subscriber import PaywallDynamicSubscriberDetector
from .detector_paywall_hard_subscriber import PaywallHardSubscriberDetector
from .detector_total_impressions import TotalImpressionsDetector
from .detector_total_revenue import TotalRevenueDetector
from .detector_mega_impressions import MegaImpressionsDetector
from .detector_roba_impressions import RobaImpressionsDetector
from .detector_ad_unit_creative_load_time import AdUnitCreativeLoadTimeDetector

DETECTOR_CLASSES = {
    "TotalImpressionsDetector": TotalImpressionsDetector,
    "TotalRevenueDetector": TotalRevenueDetector,
    "MegaImpressionsDetector": MegaImpressionsDetector,
    "RobaImpressionsDetector": RobaImpressionsDetector,
    "AdUnitCreativeLoadTimeDetector": AdUnitCreativeLoadTimeDetector,
    "CreativeLoadTimeDetector": CreativeLoadTimeDetector,
    "AdUnitNavToTagLoadTimeDetector": AdUnitNavToTagLoadTimeDetector,
    "AdUnitTagToReqLoadTimeDetector": AdUnitTagToReqLoadTimeDetector,
    "AdUnitNavToReqLoadTimeDetector": AdUnitNavToReqLoadTimeDetector,
    "PaywallHardSubscriberDetector": PaywallHardSubscriberDetector,
    "PaywallDynamicSubscriberDetector": PaywallDynamicSubscriberDetector,
}
