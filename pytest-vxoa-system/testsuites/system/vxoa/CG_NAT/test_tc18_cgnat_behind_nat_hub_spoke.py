import pytest
import time
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_cgnat,
    pytest.mark.test_tc18_cgnat_behind_nat_hub_spoke
]
class TestCGNATBehindNATHubSpoke(SystemVxoaCGNATTemp, TestCase):
    """
    VXOA-xxxxx: Testcase to Verify no duplicate IP alarm is thrown, with behind NAT configured for all wan interfaces.
    features: CGNAT
    author: rbaranwal
    1. Enable behind NAT for appliance wan interfaces
    2. Apply BIO with topology Hub and Spoke configured
    3. Verify Tunnels are up
    4. Verify no duplicate ip alarm is seen
    """

    def test_tc18_cgnat_behind_nat_hub_spoke(self):
        self.update_deployment_profile(sp=self.sps[1], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=["auto"])
        self.update_deployment_profile(sp=self.sps[2], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=["auto"])
        self.update_deployment_profile(sp=self.sps[3], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=["auto"])

        nepk = self.gmsrest.getAppliancesNepk(self.hub_appliance[0])
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % nepk, {"id": nepk, "networkRole": 1})
        self.createBIO()
        self.ol = {"1": {"0": {
			"name": "Catchall","id": 1,"topology": {"topologyType": 2,"hubs": [nepk],"useRegions": False,"externalHubs": []},
			"match": {"overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},
			"brownoutThresholds": {"loss": 0,"latency": 0,"jitter": 0},"wanPorts": {"primary": [self.label_ids[0]],"secondary": [],"backup": [],"multiCrossConnect": {}},
			"bondingPolicy": 1,"useBackupOnBrownout": False,"pathLoading": 3,"minFecPercentage": 100,"maxFecPercentage": 100,"disqualifyBehavior": 1,"linkReorderFrequency": 2,"minPOCWait": 0,"maxPOCWait": 100,"fecWaitTime": 2,
			"wanLabelMap": {"1": {"priority": 0,"cost": 0,"boundaryBehavior": 1}},"trafficClass": "1","tunnelUsagePolicy": {"1": {"condition": 1,"links": ["1-1"]},"2": {"condition": 2,"links": ["1-1"]}},
			"boostTraffic": True,"overlayFallbackOption": "1","lanDscp": "trust-lan","wanDscp": "trust-lan",
			"internetPolicy": {
				"policyList": ["backhaul_via_overlay"],"localBreakout": None,"pathLoad": 1,"serviceLevelObjective": 1,"brownoutLossThreshold": 0,
				"brownoutLatencyThreshold": 0,"brownoutJitterThreshold": 0,"bandwidthThreshold": 80,"excludeBrownoutLinks": False},
			"zoneId": 0,"useSecondaryOnBrownout": False}}}
        putGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG_REGION, self.ol)

        self.gmsrest.addApplyOverlays()

        time.sleep(90)
        assert_true(self.verifyTunnels())
        time.sleep(60)
        assert_false(self.verifyAlarms(), "Alarm Interfaces with duplicate IP exists")

    def tearDown(self):
        self.removeBIO()
        nepk = self.gmsrest.getAppliancesNepk(self.hub_appliance[0])
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % nepk, {"id": nepk, "networkRole": 0})
        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO()
        self.update_deployment_profile(sp=self.sps[1], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=[None])
        self.update_deployment_profile(sp=self.sps[2], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=[None])
        self.update_deployment_profile(sp=self.sps[3], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=[None])
