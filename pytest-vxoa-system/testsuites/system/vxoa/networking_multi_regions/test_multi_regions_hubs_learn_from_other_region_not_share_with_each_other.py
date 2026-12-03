import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_regions,
    pytest.mark.networking_multi_regions,
    pytest.mark.test_multi_regions_hubs_learn_from_other_region_not_share_with_each_other
]
class TestMultiRegionsHubsLearnFromOtherRegionNotShareWithEachOther(SystemVxoaMultiRegionsTemp, TestCase):
    """
    VXOA-52821: Multi-Region10: Verification of hub doesn't advertise routes learned from other region C Hubs with Hub in own region A

    author: yizhang
    """
    def init(self):
        self.sp_names = ['c3', 'c1', 'a1', 'a2']
        # ips local, static, BGP
        self.c3_spoke2_ips = [self.tb_params['ecvc3-lan0-ip'], self.static_routes[-1], self.tb_params['tgc5-eth1']]

    def test_multi_regions_hubs_learn_from_other_region_not_share_with_each_other(self):
        self.c3_spoke2_routes = self.formatRoutes(self.c3_spoke2_ips)

        self.step.genStep("Check Region-C-Spoke2 local, static, BGP route on Region-C-Spoke2.")
        self.verifyRoutes(self.ecvc3_nepk, self.c3_spoke2_routes,
                          [[{'state': 'UP', 'automatic': True, 'local': True, 'metric': 50},
                            {'state': 'UP', 'configured': True, 'local': True, 'metric': 50},
                            {'state': 'UP', 'learned_bgp': True, 'local': False, 'routeType': 'EBGP', 'metric': 70}]])

        self.step.genStep("Check route learned on Region-C-Hub1 from Region-C-Spoke2 are advertised to Hubs in other "
                          "regions.")
        self.verifyRoutes(self.ecvc1_nepk, self.c3_spoke2_routes,
                          [[{'state': 'UP', 'learnFrom': 'LRN_SPS_SPOKE', 'peername': self.ecvc3_name, 'metric': 50, 'aspath': '300'},
                            {'state': 'UP', 'learnFrom': 'LRN_SPS_SPOKE', 'peername': self.ecvc3_name, 'metric': 50, 'aspath': '300'},
                            {'state': 'UP', 'learnFrom': 'LRN_SPS_SPOKE', 'peername': self.ecvc3_name, 'metric': 70,
                             'aspath': '300,301', 'routeType': 'EBGP', 'learned_bgp': True}]])

        self.step.genStep("Region-C-Hub1 should advertise local, static, BGP route from Region-C-Spoke2 to "
                          "Region-A-Hub1 , Region-A-Hub2. Make sure that Region-A-Hub1, Region-A-Hub2 will not share "
                          "routes between each other again learned from other region C Hubs ")
        self.verifyRoutes(self.ecva1_nepk, self.c3_spoke2_routes,
                          [[{'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecvc1_name, 'metric': 100, 'aspath': '300'},
                            {'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecvc1_name, 'metric': 100, 'aspath': '300'},
                            {'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecvc1_name, 'metric': 120,
                             'aspath': '300,301', 'routeType': 'EBGP', 'learned_bgp': True}]])
        self.verifyRoutes(self.ecva2_nepk, self.c3_spoke2_routes,
                          [[{'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecvc1_name, 'metric': 100, 'aspath': '300'},
                            {'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecvc1_name, 'metric': 100, 'aspath': '300'},
                            {'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecvc1_name, 'metric': 120,
                             'aspath': '300,301', 'routeType': 'EBGP', 'learned_bgp': True}]])


