import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_multi_regions,
    pytest.mark.networking_multi_regions,
    pytest.mark.test_multi_regions_topology_global_regional_mesh_regiona_mesh_regionc_hub_spoke
]
class TestMultiRegionsTopologyGlobalRegionalMeshRegionaMeshRegioncHubSpoke(SystemVxoaMultiRegionsTemp, TestCase):
    """
    VXOA-53076: Test Multi Regions Subnet Sharing with topology Global - Regional Mesh , Region A - Mesh and Region C - Hub-Spoke

    author: yizhang
    """

    def init(self):
        self.sp_names = ['a1', 'a2', 'a3', 'c1', 'c2']
        self.c3_spoke2_ips = [self.static_routes[-1]]
        self.exp_routing_peers = [[self.ecva2_name, self.ecva3_name, self.ecvc1_name],
                                  [self.ecva1_name, self.ecva3_name, self.ecvc1_name],
                                  [self.ecva1_name, self.ecva2_name],
                                  [self.ecva1_name, self.ecva2_name, self.ecvc2_name, self.ecvc3_name],
                                  [self.ecvc1_name],
                                  [self.ecvc1_name]]

    def test_multi_regions_topology_global_regional_mesh_regiona_mesh_regionc_hub_spoke(self):
        self.c3_spoke2_routes = self.formatRoutes(self.c3_spoke2_ips)
        self.step.genStep("Apply overlay with global topology Global - Regional Mesh , Region A - Mesh and Region C - "
                          "Hub-Spoke.")
        self.gms_rest.removeApplyOverlay()
        self.gms_rest.delOverlays()
        self.applyRegionalOverlay()
        self.step.genStep("Sleep 120 seconds.")
        time.sleep(120)
        self.verifyRoutingPeers()

        self.verifyRoutes(self.ecva1_nepk, self.c3_spoke2_routes,
                          [[{'metric': 100, 'peername': self.ecvc1_name}]])
        self.verifyRoutes(self.ecva2_nepk, self.c3_spoke2_routes,
                          [[{'metric': 100, 'peername': self.ecvc1_name}]])
        self.verifyRoutes(self.ecva3_nepk, self.c3_spoke2_routes,
                          [[{'metric': 150, 'peername': self.ecva1_name}],
                           [{'metric': 150, 'peername': self.ecva2_name}]], num=2)
        self.verifyRoutes(self.ecvc1_nepk, self.c3_spoke2_routes, [[{'metric': 50, 'peername': self.ecvc3_name}]])
        self.verifyRoutes(self.ecvc2_nepk, self.c3_spoke2_routes, [[{'metric': 100, 'peername': self.ecvc1_name}]])

    def restore(self):
        self.ol = None
        self.gms_rest.removeApplyOverlay()
        self.gms_rest.delOverlays()
        self.applyOverlay()

    def applyRegionalOverlay(self):
        self.ol = [{"0": {"name": "test_mrss", "id": 1,
                          "topology": {"topologyType": 1, "hubs": ["1.NE", "0.NE", "6.NE"], "useRegions": True,
                                       "externalHubs": []}, "match": {"interfaceLabel": "4"},
                          "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                          "wanPorts": {"primary": ["1"], "backup": [], "multiCrossConnect": {}},
                          "bondingPolicy": 1, "useBackupOnBrownout": False, "trafficClass": "1",
                          "tunnelUsagePolicy": {"1": {"condition": 1, "links": ["1-1"]},
                                                "2": {"condition": 2, "links": ["1-1"]}}, "boostTraffic": False,
                          "overlayFallbackOption": "3", "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                                                           "localBreakout": {"primary": [],
                                                                                             "backup": []}},
                          "zoneId": 0, "lanDscp": "trust-lan", "wanDscp": "trust-lan"},
                    "1": {"name": "test_mrss", "id": 1,
                          "topology": {"topologyType": 1, "hubs": ["1.NE", "0.NE", "6.NE"], "useRegions": True,
                                       "externalHubs": []}, "match": {"interfaceLabel": "4"},
                          "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                          "wanPorts": {"primary": ["1"], "backup": [], "multiCrossConnect": {}},
                          "bondingPolicy": 1, "useBackupOnBrownout": False, "trafficClass": "1",
                          "tunnelUsagePolicy": {"1": {"condition": 1, "links": ["1-1"]},
                                                "2": {"condition": 2, "links": ["1-1"]}}, "boostTraffic": False,
                          "overlayFallbackOption": "3", "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                                                           "localBreakout": {"primary": [],
                                                                                             "backup": []}},
                          "zoneId": 0, "lanDscp": "trust-lan", "wanDscp": "trust-lan"},
                    "2": {"name": "test_mrss", "id": 1,
                          "topology": {"topologyType": 2, "hubs": ["1.NE", "0.NE", "6.NE"], "useRegions": True,
                                       "externalHubs": []}, "match": {"interfaceLabel": "4"},
                          "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                          "wanPorts": {"primary": ["1"], "backup": [], "multiCrossConnect": {}},
                          "bondingPolicy": 1, "useBackupOnBrownout": False, "trafficClass": "1",
                          "tunnelUsagePolicy": {"1": {"condition": 1, "links": ["1-1"]},
                                                "2": {"condition": 2, "links": ["1-1"]}}, "boostTraffic": False,
                          "overlayFallbackOption": "3", "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                                                           "localBreakout": {"primary": [],
                                                                                             "backup": []}},
                          "zoneId": 0, "lanDscp": "trust-lan", "wanDscp": "trust-lan"}}]
        self.step.genStep("Add overlay and apply it to the appliance.")
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG_REGION, self.ol)
        self.gms_rest.addApplyOverlays(nepk=[self.ecva1_nepk, self.ecva2_nepk, self.ecva3_nepk,
                                             self.ecvc1_nepk, self.ecvc2_nepk, self.ecvc3_nepk])
