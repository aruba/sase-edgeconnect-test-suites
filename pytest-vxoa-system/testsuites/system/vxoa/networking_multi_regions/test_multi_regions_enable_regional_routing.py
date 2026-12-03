import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_multi_regions,
    pytest.mark.networking_multi_regions,
    pytest.mark.test_multi_regions_enable_regional_routing
]
class TestMultiRegionsEnableRegionalRouting(SystemVxoaMultiRegionsTemp, TestCase):
    """
    VXOA-53013: Verify routes are redistributed to hubs in other regions when enabling Regional Routing in Orchestrator

    author: yizhang
    """

    def init(self):
        self.sp_names = ['c3', 'c1', 'a1']
        # ips local, static, BGP
        self.c3_spoke2_ips = [self.tb_params['ecvc3-lan0-ip'], self.static_routes[-1], self.tb_params['tgc5-eth1']]

    def test_multi_regions_enable_regional_routing(self):
        self.c3_spoke2_routes = self.formatRoutes(self.c3_spoke2_ips)

        self.enableRegionalRouting(enable=False)
        self.verifyRoutesOnRegionAHubs(num=0)

        self.enableRegionalRouting(enable=True)
        self.verifyRoutesOnRegionAHubs(num=1)

    def verifyRoutesOnRegionAHubs(self, num):
        self.step.genStep("Sleep 90 seconds.")
        time.sleep(90)
        self.step.genStep(
            "Region-C-Hub1 should advertise local, static, BGP route from Region-C-Spoke2 to Region-A-Hub1 , "
            "Region-A-Hub2.")
        self.verifyRoutes(self.ecva1_nepk, self.c3_spoke2_routes,
                          [[{'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecvc1_name, 'metric': 100,
                             'aspath': '300'},
                            {'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecvc1_name, 'metric': 100,
                             'aspath': '300'},
                            {'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecvc1_name, 'metric': 120,
                             'aspath': '300,301', 'routeType': 'EBGP', 'learned_bgp': True}]], num=num)
        self.verifyRoutes(self.ecva2_nepk, self.c3_spoke2_routes,
                          [[{'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecvc1_name, 'metric': 100,
                             'aspath': '300'},
                            {'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecvc1_name, 'metric': 100,
                             'aspath': '300'},
                            {'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecvc1_name, 'metric': 120,
                             'aspath': '300,301', 'routeType': 'EBGP', 'learned_bgp': True}]], num=num)
