import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr_core,
    pytest.mark.networking_userspacerouting,
    pytest.mark.test_user_space_routing_core_ilrm_harden_inbound_tunnel_allow
]
class TestUserSpaceRoutingCoreIlrmHardenInboundTunnelAllow(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-42218: Enable WAN harden; run inbound tunnel traffic and verify it works fine.
    author: yizhang
    """

    def init(self):
        self.sps_name = ['c1', 'b1']
        self.tgs_name = ['tgb4', 'tgc4']
        self.wan_ips = [self.tb_params['vxc1-wan0-ip'], self.tb_params['vxb1-bvi0-ip']]
        self.allow_flow = True

    def test_user_space_routing_core_ilrm_harden_inbound_tunnel_allow(self):
        self.systemVxoaUserSpaceRoutingCoreHardenTemp()

    def createRoutePolicy(self):
        self.step.genStep("Create a route policy to navigate flow into tunnel.")
        self.spsessions[0].execute("route-map map1 %s match matchstr src_ip:%s/32,dst_ip:%s/32" % (self.priority, self.tgs[1]['datapath_ip'], self.tgs[0]['datapath_ip']))
        self.spsessions[0].execute("route-map map1 %s set tunnel %s if-down pass-through" % (self.priority, self.cus_tunnel))

    def before(self):
        self.spsessions[0].execute("subnet %s nexthop %s" % (self.tgs[1]['datapath_ip']+'/32', self.tb_params['VR17-G1']))
        self.spsessions[1].execute("subnet %s nexthop %s" % (self.tgs[0]['datapath_ip']+'/32', self.tb_params['VR11-G1']))

    def restore(self):
        self.setWanHarden(0)