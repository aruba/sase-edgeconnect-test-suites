import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_regions,
    pytest.mark.networking_multi_regions,
    pytest.mark.test_multi_regions_spoke_hub_same_region
]
class TestMultiRegionsSpokeHubSameRegion(SystemVxoaMultiRegionsTemp, TestCase):
    """
    VXOA-52390: Multi-Region1: Verification of Hub and Spoke share route in the same Region

    author: yizhang
    """
    def init(self):
        self.sp_names = ['c3', 'c1']
        # ips local, static, BGP
        self.c3_spoke2_ips = [self.tb_params['ecvc3-lan0-ip'], self.static_routes[-1], self.tb_params['tgc5-eth1']]
        self.c1_hub1_ips = [self.tb_params['ecvc1-lan0-ip'], self.static_routes[3]]

    def test_multi_regions_spoke_hub_same_region(self):
        self.c3_spoke2_routes = self.formatRoutes(self.c3_spoke2_ips)
        self.c1_hub1_routes = self.formatRoutes(self.c1_hub1_ips)
        self.c3_tunnels = ['to_%s_MPLS1-MPLS1' % applianceGetByIndex(RestURL.SYSTEM_INFO, 'c1')['hostName']]
        self.c1_tunnels = ['to_%s_MPLS1-MPLS1' % applianceGetByIndex(RestURL.SYSTEM_INFO, 'c3')['hostName'],
                           'to_%s_MPLS1-MPLS1' % applianceGetByIndex(RestURL.SYSTEM_INFO, 'a1')['hostName'],
                           'to_%s_MPLS1-MPLS1' % applianceGetByIndex(RestURL.SYSTEM_INFO, 'a2')['hostName']]

        self.step.genStep("Check Region-C-Spoke2 local, static, BGP route on Region-C-Spoke2.")
        self.verifyRoutes(self.ecvc3_nepk, self.c3_spoke2_routes,
                          [[{'state': 'UP', 'automatic': True, 'local': True, 'metric': 50},
                            {'state': 'UP', 'configured': True, 'local': True, 'metric': 50},
                            {'state': 'UP', 'learned_bgp': True, 'local': False, 'routeType': 'EBGP', 'metric': 70}]])

        self.step.genStep("Check Region-C-Hub1 local, static route on Region-C-Hub1.")
        self.verifyRoutes(self.ecvc1_nepk, self.c1_hub1_routes,
                          [[{'state': 'UP', 'automatic': True, 'local': True, 'metric': 50},
                            {'state': 'UP', 'configured': True, 'local': True, 'metric': 50}]])

        self.step.genStep("Check route learned on Region-C-Spoke2 from Region-C-Hub1. Region-C-Spoke2 should learn "
                          "route from on Region-C-Hub1.")
        self.verifyRoutes(self.ecvc3_nepk, self.c1_hub1_routes,
                          [[{'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecvc1_name, 'metric': 50},
                            {'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecvc1_name, 'metric': 50}]])

        self.step.genStep("Check route learned on Region-C-Hub1from Region-C-Spoke2. Region-C-Hub1 should learn "
                          "local, static, BGP route from Region-C-Spoke2.")
        self.verifyRoutes(self.ecvc1_nepk, self.c3_spoke2_routes,
                          [[{'state': 'UP', 'learnFrom': 'LRN_SPS_SPOKE', 'peername': self.ecvc3_name, 'metric': 50,
                             'aspath': '300'},
                            {'state': 'UP', 'learnFrom': 'LRN_SPS_SPOKE', 'peername': self.ecvc3_name, 'metric': 50,
                             'aspath': '300'},
                            {'state': 'UP', 'learnFrom': 'LRN_SPS_SPOKE', 'peername': self.ecvc3_name, 'metric': 70,
                             'aspath': '300,301', 'routeType': 'EBGP', 'learned_bgp': True}]])

        self.step.genStep("Region-C-Spoke2 will form tunnel with Hub in its own region.")
        list(map(lambda x: assert_true(self.tun_cli.verifyTunnelUp(self.spsessions[0], x)), self.c3_tunnels))

        self.step.genStep("Region-C-Hub1 will form tunnel with Spokes in own region and Hub in different region")
        list(map(lambda x: assert_true(self.tun_cli.verifyTunnelUp(self.spsessions[1], x)), self.c1_tunnels))