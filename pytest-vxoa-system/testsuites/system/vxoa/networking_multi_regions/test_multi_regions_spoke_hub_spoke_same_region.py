import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_regions,
    pytest.mark.networking_multi_regions,
    pytest.mark.test_multi_regions_spoke_hub_spoke_same_region
]
class TestMultiRegionsSpokeHubSpokeSameRegion(SystemVxoaMultiRegionsTemp, TestCase):
    """
    VXOA-52394: Multi-Region2: Verification of Hub can share Spoke learned routes to other Spokes in the same region

    author: yizhang
    """
    def init(self):
        self.sp_names = ['c3', 'c1', 'c2']
        # ips local, static, BGP
        self.c3_spoke2_ips = [self.tb_params['ecvc3-lan0-ip'], self.static_routes[-1], self.tb_params['tgc5-eth1']]

    def test_multi_regions_spoke_hub_spoke_same_region(self):
        self.c3_spoke2_routes = self.formatRoutes(self.c3_spoke2_ips)

        self.step.genStep("Check Region-C-Spoke2 local, static, BGP route on Region-C-Spoke2.")
        self.verifyRoutes(self.ecvc3_nepk, self.c3_spoke2_routes,
                          [[{'state': 'UP', 'automatic': True, 'local': True, 'metric': 50},
                            {'state': 'UP', 'configured': True, 'local': True, 'metric': 50},
                            {'state': 'UP', 'learned_bgp': True, 'local': False, 'routeType': 'EBGP', 'metric': 70}]])

        self.step.genStep("Check route learned on Region-C-Hub1 from Region-C-Spoke2. Region-C-Hub1 should learn "
                          "local, static, BGP route from Region-C-Spoke2")
        self.verifyRoutes(self.ecvc1_nepk, self.c3_spoke2_routes,
                          [[{'state': 'UP', 'learnFrom': 'LRN_SPS_SPOKE', 'peername': self.ecvc3_name, 'metric': 50,
                             'aspath': '300'},
                            {'state': 'UP', 'learnFrom': 'LRN_SPS_SPOKE', 'peername': self.ecvc3_name, 'metric': 50,
                             'aspath': '300'},
                            {'state': 'UP', 'learnFrom': 'LRN_SPS_SPOKE', 'peername': self.ecvc3_name, 'metric': 70,
                             'aspath': '300,301', 'routeType': 'EBGP', 'learned_bgp': True}]])

        self.step.genStep("Check route learned on Region-C-Spoke1 from Region-C-Hub1. Region-C-Hub1 should "
                          "advertise those routes to Region-C-Spoke1. Region-C-Spoke1 should see those route ("
                          "metric+50)")
        self.verifyRoutes(self.ecvc2_nepk, self.c3_spoke2_routes,
                          [[{'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecvc1_name, 'metric': 100,
                             'aspath': '300'},
                            {'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecvc1_name, 'metric': 100,
                             'aspath': '300'},
                            {'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecvc1_name, 'metric': 120,
                             'aspath': '300,301', 'routeType': 'EBGP', 'learned_bgp': True}]])
