import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_regions,
    pytest.mark.networking_multi_regions,
    pytest.mark.test_multi_regions_spoke_learn_from_hubs_with_different_peer_priority
]
class TestMultiRegionsSpokeLearnFromHubsWithDifferentPeerPriority(SystemVxoaMultiRegionsTemp, TestCase):
    """
    VXOA-52822: Multi-Region8: Verification of peer priority when Spoke learn route from two Hubs in same region

    author: yizhang
    """
    def init(self):
        self.sp_names = ['c3', 'c1', 'a1', 'a2', 'a3']
        # ips local, static, BGP
        self.c3_spoke2_ips = [self.tb_params['ecvc3-lan0-ip'], self.static_routes[-1], self.tb_params['tgc5-eth1']]
        self.ecva1_hub1_peer_priority = random.randint(1,100)
        self.ecva2_hub2_peer_priority = random.randint(101, 200)

    def test_multi_regions_spoke_learn_from_hubs_with_different_peer_priority(self):
        self.c3_spoke2_routes = self.formatRoutes(self.c3_spoke2_ips)
        self.step.genStep("Configure peer priority on Region-A-Spoke2 for Region-A-Hub1, Region-A-Hub2.")
        appliancePostByIndex(RestURL.PEER_PRIORITY, {self.ecva1_name: self.ecva1_hub1_peer_priority,
                                                     self.ecva2_name: self.ecva2_hub2_peer_priority}, 'a3')

        self.step.genStep("Check Region-C-Spoke2 local, static, BGP route on Region-C-Spoke2.")
        self.verifyRoutes(self.ecvc3_nepk, self.c3_spoke2_routes,
                          [[{'state': 'UP', 'automatic': True, 'local': True, 'metric': 50},
                            {'state': 'UP', 'configured': True, 'local': True, 'metric': 50},
                            {'state': 'UP', 'learned_bgp': True, 'local': False, 'routeType': 'EBGP', 'metric': 70}]])

        self.step.genStep("Check route learned on Region-C-Hub1 from Region-C-Spoke2 are advertised to Hubs in other "
                          "regions.")
        self.verifyRoutes(self.ecvc1_nepk, self.c3_spoke2_routes,
                          [[{'state': 'UP', 'learnFrom': 'LRN_SPS_SPOKE', 'peername': self.ecvc3_name, 'metric': 50,
                             'aspath': '300'},
                            {'state': 'UP', 'learnFrom': 'LRN_SPS_SPOKE', 'peername': self.ecvc3_name, 'metric': 50,
                             'aspath': '300'},
                            {'state': 'UP', 'learnFrom': 'LRN_SPS_SPOKE', 'peername': self.ecvc3_name, 'metric': 70,
                             'aspath': '300,301', 'routeType': 'EBGP', 'learned_bgp': True}]])

        self.step.genStep("Region-C-Hub1 should advertise local, static, BGP route from Region-C-Spoke2 to "
                          "Region-A-Hub1 , Region-A-Hub2.")
        self.verifyRoutes(self.ecva1_nepk, self.c3_spoke2_routes,
                          [[{'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecvc1_name, 'metric': 100,
                             'aspath': '300'},
                            {'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecvc1_name, 'metric': 100,
                             'aspath': '300'},
                            {'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecvc1_name, 'metric': 120,
                             'aspath': '300,301', 'routeType': 'EBGP', 'learned_bgp': True}]])
        self.verifyRoutes(self.ecva2_nepk, self.c3_spoke2_routes,
                          [[{'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecvc1_name, 'metric': 100,
                             'aspath': '300'},
                            {'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecvc1_name, 'metric': 100,
                             'aspath': '300'},
                            {'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecvc1_name, 'metric': 120,
                             'aspath': '300,301', 'routeType': 'EBGP', 'learned_bgp': True}]])

        self.step.genStep("Check route learned on Region-A-Spoke2. Region-A-Spoke2 should have routes with metric ("
                          "50+50+50=150) ")
        self.verifyRoutes(self.ecva3_nepk, self.c3_spoke2_routes,
                          [[{'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecva1_name, 'metric': 150,
                             'aspath': '300', 'peerPriority': self.ecva1_hub1_peer_priority},
                            {'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecva1_name, 'metric': 150,
                             'aspath': '300', 'peerPriority': self.ecva1_hub1_peer_priority},
                            {'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecva1_name, 'metric': 170,
                             'aspath': '300,301', 'routeType': 'EBGP', 'learned_bgp': True,
                             'peerPriority': self.ecva1_hub1_peer_priority}],
                           [{'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecva2_name, 'metric': 150,
                             'aspath': '300', 'peerPriority': self.ecva2_hub2_peer_priority},
                            {'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecva2_name, 'metric': 150,
                             'aspath': '300', 'peerPriority': self.ecva2_hub2_peer_priority},
                            {'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecva2_name, 'metric': 170,
                             'aspath': '300,301', 'routeType': 'EBGP', 'learned_bgp': True,
                             'peerPriority': self.ecva2_hub2_peer_priority}]], num=2)

    def restore(self):
        self.step.genStep("Restore peer priority.")
        appliancePostByIndex(RestURL.PEER_PRIORITY, {}, 'a3')
