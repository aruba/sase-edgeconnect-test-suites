import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr,
    pytest.mark.networking_userspacerouting_mini,
    pytest.mark.test_user_space_routing_dual_bridge_lan0_to_wan0_passthrough_unshaped
]
class TestUserSpaceRoutingDualBridgeLan0ToWan0PassthroughUnshaped(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-38472: USR-TC-83: Dual Bridge Mode - LAN0 to WAN0 Pass-through-Unshaped
    author: yizhang
    """

    def init(self):
        self.sps_name = ['vxb1']
        self.tgs_name = ['tgb4', 'tgb1']

    def before(self):
        #self.cus_wan_routing = '%s (%s%s)' % (self.pass_through, self.bridge, ' wan0' if self.beyond820 else '')
        self.cus_wan_routing = self.pass_through
        self.def_lan_routing = self.bridge + '%s' % (' lan0' if self.beyond820 else '')

    def test_user_space_routing_dual_bridge_lan0_to_wan0_passthrough_unshaped(self):
        self.systemVxoaUserSpaceRoutingPassthroughUnshapedTemp()

    def createRoutePolicy(self):
        self.step.genStep("Create a route policy and set Destination with %s." % self.pass_through_unshaped)
        self.spsessions[0].execute("route-map map1 %s match matchstr src_ip:%s/32,dst_ip:%s/32" % (self.priority, self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']))
        self.spsessions[0].execute("route-map map1 %s set pass-through unshaped" % self.priority)
