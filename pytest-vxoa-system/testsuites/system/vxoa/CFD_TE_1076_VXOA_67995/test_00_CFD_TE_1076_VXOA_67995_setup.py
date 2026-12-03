import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

from templates.vxoa.system_vxoa_TE_1076_VXOA_67995 import *


pytestmark = [
    pytest.mark.systemtest_cfd_te_1076,
    pytest.mark.test_00_CFD_TE_1076_VXOA_67995_setup
]
class Test00CFDTE1076VXOA67995Setup(SystemVxoaTE1076VXOA67995CFDTemp, TestCase):
    """
    VXOA-68931: TE-1076 Incorrect route peer selection (VXOA-67995)
                VXOA-67995 Incorrect route peer selection
                Setup file for testcases automation scripts.
    author: rbaranwal
    Test steps:
        1. Configure appliance ecvb as hub.
        2. Remove and Delete overlays from all the appliances.
        3. Apply labels to all the appliances.
        4. Add overlays Catchall1-7.
        5. Configure overlays Catchall1-7.
    Supported VXOA version: 9.1.7+
    Feature:
    Category/Group: systemtest_cfd_te_1076
    """
    def test_00_CFD_TE_1076_VXOA_67995_setup(self):

        # Configure appliance ecvb as hub
        self.configureNetworkRoleAndSite([self.sp_hub], role=1)
        # Remove and delete all the existing overlays
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        for sp in self.sps:
            # This is called to set labels on interfaces
            self.update_deployment_profile(sp=sp, all_update=False, label_update=True)
        # Create 7 BIOs
        for i in range(1, 8):
            BIOdetail = {
                "name": "Catchall" + str(i), "topology": {"topologyType": 1}, "match": {"acl": ""},
                "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                "wanPorts": {"primary": [], "backup": [], "multiCrossConnect": {}}, "bondingPolicy": 2,
                "useBackupOnBrownout": False, "trafficClass": "1", "boostTraffic": False, "overlayFallbackOption": 3,
                "internetPolicy": {"policyList": ["backhaul_via_overlay"], "pathLoad": 1, "serviceLevelObjective": 1,
                                   "brownoutLossThreshold": 0, "brownoutLatencyThreshold": 0,
                                   "brownoutJitterThreshold": 0, "excludeBrownoutLinks": False,
                                   "bandwidthThreshold": 80}, "lanDscp": "trust-lan", "wanDscp": "be", "zoneId": 0
            }
            self.gmsrest.addOverlay(BIOdetail)
        # Configure all 7 BIOs
        BIOdetail = {
            "1": {"0": {"name": "Catchall1", "id": 1,
                        "topology": {"topologyType": 2, "hubs": [], "useRegions": False, "externalHubs": []}, "match": {
                        "overlayAcl": "{\"data\":{\"Overlay_Catchall1\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},
                        "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                        "wanPorts": {"primary": ["1"], "backup": [], "multiCrossConnect": {}, "secondary": []},
                        "bondingPolicy": 2, "useBackupOnBrownout": False, "pathLoading": 3, "minFecPercentage": 2,
                        "maxFecPercentage": 20, "disqualifyBehavior": 1, "linkReorderFrequency": 2, "minPOCWait": 0,
                        "maxPOCWait": 100, "fecWaitTime": 80, "wanLabelMap": {}, "trafficClass": "1",
                        "tunnelUsagePolicy": {}, "boostTraffic": False, "overlayFallbackOption": "3",
                        "lanDscp": "trust-lan", "wanDscp": "be",
                        "internetPolicy": {"policyList": ["backhaul_via_overlay"], "pathLoad": 1,
                                           "serviceLevelObjective": 1, "brownoutLossThreshold": 0,
                                           "brownoutLatencyThreshold": 0, "brownoutJitterThreshold": 0,
                                           "bandwidthThreshold": 80, "excludeBrownoutLinks": False}, "zoneId": 0,
                        "useSecondaryOnBrownout": False}},
            "2": {"0": {"name": "Catchall2", "id": 2,
                        "topology": {"topologyType": 2, "hubs": [], "useRegions": False, "externalHubs": []}, "match": {
                        "overlayAcl": "{\"data\":{\"Overlay_Catchall2\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},
                        "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                        "wanPorts": {"primary": ["1"], "backup": [], "multiCrossConnect": {}, "secondary": []},
                        "bondingPolicy": 2, "useBackupOnBrownout": False, "pathLoading": 3, "minFecPercentage": 2,
                        "maxFecPercentage": 20, "disqualifyBehavior": 1, "linkReorderFrequency": 2, "minPOCWait": 0,
                        "maxPOCWait": 100, "fecWaitTime": 80, "wanLabelMap": {}, "trafficClass": "1",
                        "tunnelUsagePolicy": {}, "boostTraffic": False, "overlayFallbackOption": "3",
                        "lanDscp": "trust-lan", "wanDscp": "be",
                        "internetPolicy": {"policyList": ["backhaul_via_overlay"], "pathLoad": 1,
                                           "serviceLevelObjective": 1, "brownoutLossThreshold": 0,
                                           "brownoutLatencyThreshold": 0, "brownoutJitterThreshold": 0,
                                           "bandwidthThreshold": 80, "excludeBrownoutLinks": False}, "zoneId": 0,
                        "useSecondaryOnBrownout": False}},
            "3": {"0": {"name": "Catchall3", "id": 3,
                        "topology": {"topologyType": 2, "hubs": [], "useRegions": False, "externalHubs": []}, "match": {
                        "overlayAcl": "{\"data\":{\"Overlay_Catchall3\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},
                        "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                        "wanPorts": {"primary": ["1"], "backup": [], "multiCrossConnect": {}, "secondary": []},
                        "bondingPolicy": 2, "useBackupOnBrownout": False, "pathLoading": 3, "minFecPercentage": 2,
                        "maxFecPercentage": 20, "disqualifyBehavior": 1, "linkReorderFrequency": 2, "minPOCWait": 0,
                        "maxPOCWait": 100, "fecWaitTime": 80, "wanLabelMap": {}, "trafficClass": "1",
                        "tunnelUsagePolicy": {}, "boostTraffic": False, "overlayFallbackOption": "3",
                        "lanDscp": "trust-lan", "wanDscp": "be",
                        "internetPolicy": {"policyList": ["backhaul_via_overlay"], "pathLoad": 1,
                                           "serviceLevelObjective": 1, "brownoutLossThreshold": 0,
                                           "brownoutLatencyThreshold": 0, "brownoutJitterThreshold": 0,
                                           "bandwidthThreshold": 80, "excludeBrownoutLinks": False}, "zoneId": 0,
                        "useSecondaryOnBrownout": False}},
            "4": {"0": {"name": "Catchall4", "id": 4,
                        "topology": {"topologyType": 2, "hubs": [], "useRegions": False, "externalHubs": []}, "match": {
                        "overlayAcl": "{\"data\":{\"Overlay_Catchall4\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},
                        "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                        "wanPorts": {"primary": ["1"], "backup": [], "multiCrossConnect": {}, "secondary": []},
                        "bondingPolicy": 2, "useBackupOnBrownout": False, "pathLoading": 3, "minFecPercentage": 2,
                        "maxFecPercentage": 20, "disqualifyBehavior": 1, "linkReorderFrequency": 2, "minPOCWait": 0,
                        "maxPOCWait": 100, "fecWaitTime": 80, "wanLabelMap": {}, "trafficClass": "1",
                        "tunnelUsagePolicy": {}, "boostTraffic": False, "overlayFallbackOption": "3",
                        "lanDscp": "trust-lan", "wanDscp": "be",
                        "internetPolicy": {"policyList": ["backhaul_via_overlay"], "pathLoad": 1,
                                           "serviceLevelObjective": 1, "brownoutLossThreshold": 0,
                                           "brownoutLatencyThreshold": 0, "brownoutJitterThreshold": 0,
                                           "bandwidthThreshold": 80, "excludeBrownoutLinks": False}, "zoneId": 0,
                        "useSecondaryOnBrownout": False}},
            "5": {"0": {"name": "Catchall5", "id": 5,
                        "topology": {"topologyType": 2, "hubs": [], "useRegions": False, "externalHubs": []}, "match": {
                        "overlayAcl": "{\"data\":{\"Overlay_Catchall5\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},
                        "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                        "wanPorts": {"primary": ["1"], "backup": [], "multiCrossConnect": {}, "secondary": []},
                        "bondingPolicy": 2, "useBackupOnBrownout": False, "pathLoading": 3, "minFecPercentage": 2,
                        "maxFecPercentage": 20, "disqualifyBehavior": 1, "linkReorderFrequency": 2, "minPOCWait": 0,
                        "maxPOCWait": 100, "fecWaitTime": 80, "wanLabelMap": {}, "trafficClass": "1",
                        "tunnelUsagePolicy": {}, "boostTraffic": False, "overlayFallbackOption": "3",
                        "lanDscp": "trust-lan", "wanDscp": "be",
                        "internetPolicy": {"policyList": ["backhaul_via_overlay"], "pathLoad": 1,
                                           "serviceLevelObjective": 1, "brownoutLossThreshold": 0,
                                           "brownoutLatencyThreshold": 0, "brownoutJitterThreshold": 0,
                                           "bandwidthThreshold": 80, "excludeBrownoutLinks": False}, "zoneId": 0,
                        "useSecondaryOnBrownout": False}},
            "6": {"0": {"name": "Catchall6", "id": 6,
                        "topology": {"topologyType": 2, "hubs": [], "useRegions": False, "externalHubs": []}, "match": {
                        "overlayAcl": "{\"data\":{\"Overlay_Catchall6\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},
                        "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                        "wanPorts": {"primary": ["1"], "backup": [], "multiCrossConnect": {}, "secondary": []},
                        "bondingPolicy": 2, "useBackupOnBrownout": False, "pathLoading": 3, "minFecPercentage": 2,
                        "maxFecPercentage": 20, "disqualifyBehavior": 1, "linkReorderFrequency": 2, "minPOCWait": 0,
                        "maxPOCWait": 100, "fecWaitTime": 80, "wanLabelMap": {}, "trafficClass": "1",
                        "tunnelUsagePolicy": {}, "boostTraffic": False, "overlayFallbackOption": "3",
                        "lanDscp": "trust-lan", "wanDscp": "be",
                        "internetPolicy": {"policyList": ["backhaul_via_overlay"], "pathLoad": 1,
                                           "serviceLevelObjective": 1, "brownoutLossThreshold": 0,
                                           "brownoutLatencyThreshold": 0, "brownoutJitterThreshold": 0,
                                           "bandwidthThreshold": 80, "excludeBrownoutLinks": False}, "zoneId": 0,
                        "useSecondaryOnBrownout": False}},
            "7": {"0": {"name": "Catchall7", "id": 7,
                        "topology": {"topologyType": 2, "hubs": [], "useRegions": False, "externalHubs": []}, "match": {
                        "overlayAcl": "{\"data\":{\"Overlay_Catchall7\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},
                        "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                        "wanPorts": {"primary": ["1"], "backup": [], "multiCrossConnect": {}, "secondary": []},
                        "bondingPolicy": 2, "useBackupOnBrownout": False, "pathLoading": 3, "minFecPercentage": 2,
                        "maxFecPercentage": 20, "disqualifyBehavior": 1, "linkReorderFrequency": 2, "minPOCWait": 0,
                        "maxPOCWait": 100, "fecWaitTime": 80, "wanLabelMap": {}, "trafficClass": "1",
                        "tunnelUsagePolicy": {}, "boostTraffic": False, "overlayFallbackOption": "3",
                        "lanDscp": "trust-lan", "wanDscp": "be",
                        "internetPolicy": {"policyList": ["backhaul_via_overlay"], "pathLoad": 1,
                                           "serviceLevelObjective": 1, "brownoutLossThreshold": 0,
                                           "brownoutLatencyThreshold": 0, "brownoutJitterThreshold": 0,
                                           "bandwidthThreshold": 80, "excludeBrownoutLinks": False}, "zoneId": 0,
                        "useSecondaryOnBrownout": False}}
            }
        putGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG_REGION, BIOdetail)
