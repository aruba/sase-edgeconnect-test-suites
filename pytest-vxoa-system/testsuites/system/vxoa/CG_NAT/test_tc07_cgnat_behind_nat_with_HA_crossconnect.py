import lab_credentials
import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_cgnat,
    pytest.mark.test_tc07_cgnat_behind_nat_with_HA_crossconnect
]
class TestCGNATBehindNATWithHACrossconnect(SystemVxoaCGNATTemp, TestCase):
    """
    VXOA-61589: Testcase to Verify Edge-HA deployment with behind NAT flag enabled with cross connect. Verify no duplicate IP alarm is thrown
    features: CGNAT
    author: rbaranwal
    Steps:
    1.Update wan label for HA peer appliance as MPLS2 and INET1 respectively
    2. Configure HA
    3. Enable behind NAT for appliance wan interfaces
    4. Apply BIO with crossconnect configured for labels MPLS1 and MPLS2
    5. Verify Tunnels are up
    6. Verify no duplicate ip alarm is seen
    """

    def test_tc07_cgnat_behind_nat_with_HA_crossconnect(self):
        self.update_deployment_profile(sp=self.sps[1], all_update=False, label_update=True,
                                       interfaces=[self.dep_interfaces[0]], labels=[self.drive_data['all_wan_labels'][1]], nat_update=True, nat_configs=["auto"])
        self.update_deployment_profile(sp=self.sps[2], all_update=False, label_update=True,
                                       interfaces=[self.dep_interfaces[0]],
                                       labels=[self.drive_data['all_wan_labels'][2]],
                                       nat_update=True, nat_configs=["auto"])
        self.update_deployment_profile(sp=self.sps[3], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=["auto"])

        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.nepks[1],
                           {"overlaySettings": {"ipsecUdpPort": str(int(self.ipsec_udp_port) + 10)}})

        time.sleep(60)
        self.step.genStep("Configuring HA group for appliances %s %s" % (self.HA_appliances[0], self.HA_appliances[1]))
        self.createHAgroup(appliance1=self.HA_appliances[0], appliance2=self.HA_appliances[1],
                           haint1=self.HA_interfaces[0], haint2=self.HA_interfaces[1], hasubnet=(lab_credentials.get('ip_2853') + "/24"),
                           mask=30, vlanstart=100, app1_lan_ha_ips=[], app1_wan_ha_ips=[], app1_wan_ha_nexthops=[],
                           app2_lan_ha_ips=[], app2_wan_ha_ips=[], app2_wan_ha_nexthops=[])

        time.sleep(30)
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

        assert_true(self.verifyTunnels(tunnels=self.ol_ha_cc_tunnels))
        time.sleep(60)
        assert_false(self.verifyAlarms(), "Alarm Interfaces with duplicate IP exists")


    def tearDown(self):
        self.deleteHAgroup()
        self.removeBIO()
        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO()
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.nepks[1],
                           {"overlaySettings": {"ipsecUdpPort": self.ipsec_udp_port}})
        self.update_deployment_profile(sp=self.sps[1], all_update=False, label_update=True,
                                       labels=[self.drive_data['all_wan_labels'][0]],
                                       interfaces=[self.dep_interfaces[0]], nat_update=True, nat_configs=[None])
        self.update_deployment_profile(sp=self.sps[2], all_update=False, label_update=True,
                                       labels=[self.drive_data['all_wan_labels'][0]],
                                       interfaces=[self.dep_interfaces[0]], nat_update=True, nat_configs=[None])
        self.update_deployment_profile(sp=self.sps[3], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=[None])