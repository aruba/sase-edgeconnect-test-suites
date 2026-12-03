import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr,
    pytest.mark.networking_userspacerouting_mini,
    pytest.mark.test_user_space_routing_zz_dual_inline_router_lanifs_wan0_to_wan1_passthrough_unshaped
]
class TestUserSpaceRoutingDualInlineRouterLanifsWan0ToWan1PassthroughUnshaped(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-46133: Dual Inline Router Mode - WAN0(LAN-IF) to WAN1(LAN-IF) - Pass-through Unshaped

    author: yizhang
    """

    def init(self):
        self.sps_name = ['vxc1']
        self.tgs_name = ['tgc4', 'tgc5']
        self.wan_nh = self.tb_params['VR18-G1']
        self.lan_nh = self.tb_params['VR17-G1']
        self.def_wan_routing = 'pass-through-unshaped (nexthop_%s_wan1)' % self.wan_nh
        self.def_lan_routing = 'nexthop_%s_wan0' % self.lan_nh

    def test_user_space_routing_zz_dual_inline_router_lanifs_wan0_to_wan1_passthrough_unshaped(self):
        self.systemVxoaUserSpaceRoutingLanToLanPassthroughUnshapedTemp()

    def addSubnets(self):
        self.step.genStep("Add subnets.")
        self.spsessions[0].execute("subnet %s/32 nexthop %s" % (self.tgs[0]['datapath_ip'], self.lan_nh)) #LAN side route
        self.spsessions[0].execute("subnet %s/32 nexthop %s" % (self.tgs[1]['datapath_ip'], self.wan_nh)) #WAN side route
        time.sleep(3)