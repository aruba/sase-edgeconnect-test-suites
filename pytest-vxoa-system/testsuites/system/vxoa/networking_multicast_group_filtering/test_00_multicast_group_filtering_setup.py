import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *


pytestmark = [
    pytest.mark.test_multicast_group_filtering,
    pytest.mark.test_00_multicast_group_filtering_setup
]
class Test00MulticastGroupFilteringSetup(SystemVxoaVrfMulticast2Temp, TestCase):
    """
    VXOA-61736: Testcase to setup base config for multicast group filtering testcases
    Setup base config for multicast group filtering testcases.
    1. Configure tunnel settings, Create BIO
    2. Apply BIO and verify the tunnels
    3. Enable multicast
    Features covered: Multicast group filtering, PIM, IGMP, Multicast, Address group
    author: bharath.g-m
    """

    def init(self):
        self.tCli = TunnelsCli()

    def test_00_multicast_group_filtering_setup(self):
        self.step.genStep("Disable segmentation")
        self.disable_vrf()
        # Update deployment profile
        for sp in self.sps:
            # This is called to set labels, vrfs, fwmodes and zones on interfaces
            self.update_deployment_profile(sp, interfaces=self.interfaces[sp['name']], label_update=True,
                                               labels=self.labels[sp['name']], zone_update=True, zones=self.zones,
                                               fwmode_update=True, fwmodes=self.fwmodes)
        self.enableSubnetSharing(sps=self.sps)

        rest_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        rest_data["overwriteExistingTunnels"] = True
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, rest_data)
        time.sleep(10)

        self.step.genStep("Change Overlay Manager Settings tunnel to ipsec udp")
        data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        for i, info in enumerate(data["settings"]):
            data["settings"][info]["mode"] = "ipsec_udp"
        res = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, data)
        self.step.genInfo("Overlay Manager Settings tunnel to ipsec udp: %s" % res)

        self.bio_detail = {
                            "name": self.BIO1,
                            "topology": {
                              "topologyType": 1,
                              "hubs": [],
                              "useRegions": False,
                              "externalHubs": []
                            },
                            "match": {
                              "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"
                            },
                            "brownoutThresholds": {
                              "loss": 0,
                              "latency": 0,
                              "jitter": 0
                            },
                            "wanPorts": {
                              "primary": [
                                "1",
                                "2",
                                "7",
                                "6"
                              ],
                              "secondary": [],
                              "backup": [],
                              "multiCrossConnect": {}
                            },
                            "bondingPolicy": 1,
                            "useBackupOnBrownout": False,
                            "pathLoading": 3,
                            "minFecPercentage": 100,
                            "maxFecPercentage": 100,
                            "disqualifyBehavior": 1,
                            "linkReorderFrequency": 2,
                            "minPOCWait": 0,
                            "maxPOCWait": 100,
                            "fecWaitTime": 2,
                            "useSecondaryOnBrownout": False,
                            "wanLabelMap": {
                              "1": {
                                "priority": 0,
                                "cost": 0,
                                "boundaryBehavior": 1
                              },
                              "2": {
                                "priority": 0,
                                "cost": 0,
                                "boundaryBehavior": 1
                              },
                              "6": {
                                "priority": 0,
                                "cost": 0,
                                "boundaryBehavior": 1
                              },
                              "7": {
                                "priority": 0,
                                "cost": 0,
                                "boundaryBehavior": 1
                              }
                            },
                            "trafficClass": "1",
                            "tunnelUsagePolicy": {
                              "1": {
                                "condition": 1,
                                "links": [
                                  "1-1",
                                  "2-2",
                                  "7-7",
                                  "6-6"
                                ]
                              },
                              "2": {
                                "condition": 2,
                                "links": [
                                  "1-1",
                                  "2-2",
                                  "7-7",
                                  "6-6"
                                ]
                              }
                            },
                            "boostTraffic": True,
                            "overlayFallbackOption": "1",
                            "lanDscp": "trust-lan",
                            "wanDscp": "trust-lan",
                            "internetPolicy": {
                              "policyList": [
                                "backhaul_via_overlay",
                                "local_breakout"
                              ],
                              "localBreakout": {
                                "primary": [
                                  "2"
                                ],
                                "backup": []
                              },
                              "pathLoad": 1,
                              "serviceLevelObjective": 1,
                              "brownoutLossThreshold": 0,
                              "brownoutLatencyThreshold": 0,
                              "brownoutJitterThreshold": 0,
                              "bandwidthThreshold": 80,
                              "excludeBrownoutLinks": False
                            },
                            "zoneId": 0
                          }
        self.createBIO(BIOdetail=self.bio_detail)
        self.applyBIO(BIO=self.BIO1, sps=self.sps)

        self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=self.exp_tunnel_count, loops=30, interval=10,
                                       passthroughinclude=False)
        self.enable_multicast(sps=self.sps, enable=True)
        # Enable multicast debugs
        for spsession in self.spsessions:
            spsession.execute("logging local info")
            spsession.execute("logging feature pim info")
            spsession.execute("logging feature multicast info")
