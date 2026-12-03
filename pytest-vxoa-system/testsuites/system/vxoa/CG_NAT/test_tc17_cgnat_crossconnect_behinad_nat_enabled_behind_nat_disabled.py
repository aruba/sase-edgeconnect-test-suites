import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_cgnat,
    pytest.mark.test_tc17_cgnat_crossconnect_behinad_nat_enabled_behind_nat_disabled,
    pytest.mark.skip()
]
class TestCGNATCrossconnectBehindNAT(SystemVxoaCGNATTemp, TestCase):
    """
    VXOA-xxxxx: Testcase to Verify Behind NAT flag enabled and cross connect on all wan interfaces and no duplicate IP alarm is thrown
    features: CGNAT
    author: rbaranwal
    """

    def test_tc17_cgnat_crossconnect_behinad_nat_enabled_behind_nat_disabled(self):
        self.update_deployment_profile(sp=self.sps[1], all_update=False, label_update=True, interfaces=['wan0'],
                                       labels=[self.drive_data['all_wan_labels'][1]], nat_update=True,
                                       nat_configs=[None])
        self.update_deployment_profile(sp=self.sps[2], all_update=False, interfaces=['wan0'], nat_update=True, nat_configs=["auto"])
        self.update_deployment_profile(sp=self.sps[3], all_update=False, interfaces=['wan0'], nat_update=True, nat_configs=["auto"])

        self.createBIO()
        self.ol = {"1": {"0": {"name": "Catchall", "id": 1,
                     "topology": {"topologyType": 1, "hubs": [], "useRegions": False, "externalHubs": []}, "match": {
                "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},
                     "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                     "wanPorts": {"primary": [self.label_ids[0], self.label_ids[1]], "backup": [], "multiCrossConnect": {"Group1": [self.label_ids[0], self.label_ids[1]]},
                                  "secondary": []}, "bondingPolicy": 2, "useBackupOnBrownout": False, "pathLoading": 3,
                     "minFecPercentage": 2, "maxFecPercentage": 20, "disqualifyBehavior": 1, "linkReorderFrequency": 2,
                     "minPOCWait": 0, "maxPOCWait": 100, "fecWaitTime": 80, "wanLabelMap": {}, "trafficClass": "1",
                     "tunnelUsagePolicy": {}, "boostTraffic": False, "overlayFallbackOption": "3",
                     "lanDscp": "trust-lan", "wanDscp": "be",
                     "internetPolicy": {"policyList": ["backhaul_via_overlay"], "localBreakout": None, "pathLoad": 1,
                                        "serviceLevelObjective": 1, "brownoutLossThreshold": 0,
                                        "brownoutLatencyThreshold": 0, "brownoutJitterThreshold": 0,
                                        "bandwidthThreshold": 80, "excludeBrownoutLinks": False}, "zoneId": 0,
                     "useSecondaryOnBrownout": False}}}
        putGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG_REGION, self.ol)
        self.gmsrest.addApplyOverlays()

        assert_true(self.verifyTunnels(tunnels=['to_sqaeha2-ecvb1_MPLS1-MPLS2','to_sqaeha2-ecvb2_MPLS1-MPLS1','to_sqaeha2-ecvc1_MPLS1-MPLS1']))
        time.sleep(60)
        assert_false(self.verifyAlarms(), "Alarm Interfaces with duplicate IP exists")

    def tearDown(self):
        self.removeBIO()
        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO()
        self.update_deployment_profile(sp=self.sps[1], all_update=False, label_update=True, interfaces=['wan0'],
                                       labels=[self.drive_data['all_wan_labels'][0]], nat_update=True, nat_configs=[None])
        self.update_deployment_profile(sp=self.sps[2], all_update=False, interfaces=['wan0'], nat_update=True, nat_configs=[None])
        self.update_deployment_profile(sp=self.sps[3], all_update=False, interfaces=['wan0'], nat_update=True, nat_configs=[None])
