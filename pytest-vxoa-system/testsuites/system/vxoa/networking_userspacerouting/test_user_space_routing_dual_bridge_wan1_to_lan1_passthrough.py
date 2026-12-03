import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr,
    pytest.mark.networking_userspacerouting_common,
    pytest.mark.test_user_space_routing_dual_bridge_wan1_to_lan1_passthrough
]
class TestUserSpaceRoutingDualBridgeWan1ToLan1Passthrough(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-31723: USR-TC-134: Dual Brige Mode - WAN1 to LAN1 Pass-through
    author: yizhang
    """

    def init(self):
        self.sps_name = ['vxb1']
        self.tgs_name = ['tgb2', 'tgb5']
        self.wan_nh = self.tb_params['VR9-G2']
        self.lan_nh = self.tb_params['VR12-G1']
        self.wan_ips = [self.tb_params['vxb1-bvi1-ip']]
        self.def_tunnel = 'nexthop_%s_bvi1' % self.wan_nh
        self.cus_tunnel = 'pt_tunnel_%s_%s' % (self.sps_name[0], self.wan_ips[0])

    def before(self):
        self.def_wan_routing = '%s (%s%s)' % (self.pass_through, self.bridge, ' wan1' if self.beyond820 else '')
        self.def_lan_routing = self.bridge + '%s' % (' lan1' if self.beyond820 else '')
        self.cus_wan_routing = '%s (%s%s)' % (self.cus_tunnel, self.bridge if self.beyond819 else self.def_tunnel, ' wan1' if self.beyond820 else '')

    def test_user_space_routing_dual_bridge_wan1_to_lan1_passthrough(self):
        self.systemVxoaUserSpaceRoutingPassthroughTemp()

    def createRoutePolicy(self):
        self.step.genStep("Create a route policy and set Destination with the user added tunnel.")
        self.spsessions[0].execute("route-map map1 %s match matchstr src_ip:%s/32,dst_ip:%s/32" % (self.priority, self.tgs[1]['datapath_ip'], self.tgs[0]['datapath_ip']))
        self.spsessions[0].execute("route-map map1 %s set tunnel %s if-down pass-through" % (self.priority, self.cus_tunnel))

    def addSubnets(self):
        self.spsessions[0].execute("subnet %s/32 nexthop %s" % (self.tgs[0]['datapath_ip'], self.wan_nh))
