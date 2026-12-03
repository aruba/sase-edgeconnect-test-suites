import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_cgnat,
    pytest.mark.test_tc09_cgnat_behind_nat_crossconnect
]
class TestCGNATBehindNATCrossconnect(SystemVxoaCGNATTemp, TestCase):
    """
    VXOA-61591: Testcase to Verify Behind NAT flag enabled and cross connect on all wan interfaces
                and no duplicate IP alarm is thrown
    features: CGNAT
    author: rbaranwal
    Steps:
    1.Update wan label for appliances as MPLS2 on 2 of the appliances
    2. Enable behind NAT for appliance wan interfaces
    3. Apply BIO with crossconnect configured for labels MPLS1 and MPLS2
    4. Verify Tunnels are up
    5. Verify no duplicate ip alarm is seen
    6. Disable behind NAT for one of the appliances
    7. Verify Tunnels are up
    8. Verify no duplicate ip alarm is seen
    """

    def test_tc09_cgnat_behind_nat_crossconnect(self):
        self.update_deployment_profile(sp=self.sps[1], all_update=False, label_update=True,
                                       interfaces=[self.dep_interfaces[0]],
                                       labels=[self.drive_data['all_wan_labels'][1]],
                                       nat_update=True, nat_configs=["auto"])
        self.update_deployment_profile(sp=self.sps[2], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=["auto"])
        self.update_deployment_profile(sp=self.sps[3], all_update=False, label_update=True,
                                       interfaces=[self.dep_interfaces[0]],
                                       labels=[self.drive_data['all_wan_labels'][1]],
                                       nat_update=True, nat_configs=["auto"])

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

        assert_true(self.verifyTunnels(tunnels=self.ol_cc_tunnels))
        time.sleep(60)
        assert_false(self.verifyAlarms(), "Alarm Interfaces with duplicate IP exists")

        self.update_deployment_profile(sp=self.sps[2], all_update=False, interfaces=['wan0'], nat_update=True,
                                       nat_configs=[None])
        time.sleep(120)
        assert_true(self.verifyTunnels(
            tunnels=self.ol_cc_tunnels))
        time.sleep(60)
        assert_false(self.verifyAlarms(), "Alarm Interfaces with duplicate IP exists")

    def tearDown(self):
        self.removeBIO()
        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO()
        self.update_deployment_profile(sp=self.sps[1], all_update=False, label_update=True,
                                       interfaces=[self.dep_interfaces[0]],
                                       labels=[self.drive_data['all_wan_labels'][0]],
                                       nat_update=True, nat_configs=[None])
        self.update_deployment_profile(sp=self.sps[2], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=[None])
        self.update_deployment_profile(sp=self.sps[3], all_update=False, label_update=True,
                                       interfaces=[self.dep_interfaces[0]],
                                       labels=[self.drive_data['all_wan_labels'][0]],
                                       nat_update=True, nat_configs=[None])
