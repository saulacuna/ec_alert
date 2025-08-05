from .detector_ad_unit_tag_to_req_load_time import AdUnitTagToReqLoadTimeDetector
from .detector_ad_unit_nav_to_req_load_time import AdUnitNavToReqLoadTimeDetector
from .detector_checkout_subscribed_success_native_app import CheckoutSubscribedSuccessNativeAppDetector
from .detector_checkout_subscribed_success_web import CheckoutSubscribedSuccessWebDetector
from .detector_creative_load_time import CreativeLoadTimeDetector
from .detector_ad_unit_nav_to_tag_load_time import AdUnitNavToTagLoadTimeDetector
from .detector_nav_to_req_load_time import NavToReqTimeDetector
from .detector_paywall_views_dynamic_subscriber import PaywallViewsDynamicSubscriberDetector
from .detector_paywall_views_dynamic_total import PaywallViewsDynamicTotalDetector
from .detector_paywall_views_hard_subscriber import PaywallViewsHardSubscriberDetector
from .detector_paywall_views_hard_total import PaywallViewsHardTotalDetector
from .detector_tag_to_req_load_time import TagToReqTimeDetector
from .detector_total_impressions import TotalImpressionsDetector
from .detector_total_revenue import TotalRevenueDetector
from .detector_mega_impressions import MegaImpressionsDetector
from .detector_roba_impressions import RobaImpressionsDetector
from .detector_ad_unit_creative_load_time import AdUnitCreativeLoadTimeDetector
from .detector_fixed_button import FixedButtonDetector
from .detector_payment_method import PaymentMethodDetector
from .detector_modal_option_closed_page_views_ratio import ModalOptionsClosedPageviewsRatioDetector
from .detector_total_impressions_amp import TotalImpressionsAmpDetector
from .detector_total_impressions_interior import TotalImpressionsInteriorDetector
from .detector_total_impressions_portada import TotalImpressionsPortadaDetector
from .detector_total_revenue_amp import TotalRevenueAmpDetector
from .detector_total_revenue_interior import TotalRevenueInteriorDetector
from .detector_total_revenue_portada import TotalRevenuePortadaDetector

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
    "PaywallViewsHardSubscriberDetector": PaywallViewsHardSubscriberDetector,
    "PaywallViewsDynamicSubscriberDetector": PaywallViewsDynamicSubscriberDetector,
    "PaywallViewsDynamicTotalDetector": PaywallViewsDynamicTotalDetector,
    "PaywallViewsHardTotalDetector": PaywallViewsHardTotalDetector,
    "FixedButtonDetector": FixedButtonDetector,
    "PaymentMethodDetector": PaymentMethodDetector,
    "CheckoutSubscribedSuccessNativeAppDetector": CheckoutSubscribedSuccessNativeAppDetector,
    "CheckoutSubscribedSuccessWebDetector": CheckoutSubscribedSuccessWebDetector,
    "ModalOptionsClosedPageviewsRatioDetector": ModalOptionsClosedPageviewsRatioDetector,
    "TotalImpressionsAmpDetector": TotalImpressionsAmpDetector,
    "TotalImpressionsInteriorDetector": TotalImpressionsInteriorDetector,
    "TotalImpressionsPortadaDetector": TotalImpressionsPortadaDetector,
    "TotalRevenueAmpDetector": TotalRevenueAmpDetector,
    "TotalRevenueInteriorDetector": TotalRevenueInteriorDetector,
    "TotalRevenuePortadaDetector": TotalRevenuePortadaDetector,
    "TagToReqTimeDetector": TagToReqTimeDetector,
    "NavToReqTimeDetector": NavToReqTimeDetector,
}
