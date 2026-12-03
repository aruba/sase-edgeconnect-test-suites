import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr,
    pytest.mark.networking_userspacerouting_mini,
    pytest.mark.test_user_space_routing_dual_bridge_lan0_to_wan1_passthrough
]
class TestUserSpaceRoutingDualBridgeLan0ToWan1Passthrough(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-31720: USR-TC-81: Dual Brige Mode - LAN0 to WAN1 - Pass-through
    author: yizhang
    """

    def init(self):
        self.sps_name = ['vxb1']
        self.tgs_name = ['tgb4', 'tgb5']
        self.wan_nh = self.tb_params['VR9-G2']
        self.wan_ips = [self.tb_params['vxb1-bvi1-ip']]
        self.def_tunnel = 'nexthop_%s_bvi1' % self.wan_nh
        self.cus_tunnel = 'pt_tunnel_%s_%s' % (self.sps_name[0], self.wan_ips[0])

    def before(self):
        self.def_wan_routing = '%s (%s%s)' % (self.pass_through, self.bridge, ' wan0' if self.beyond820 else '')
        self.def_lan_routing = self.bridge+'%s' %(' lan0' if self.beyond820 else '')
        self.cus_wan_routing = '%s (%s%s)' % (self.cus_tunnel, self.bridge if self.beyond819 else self.def_tunnel, ' wan0' if self.beyond820 else '')

    def test_user_space_routing_dual_bridge_lan0_to_wan1_passthrough(self):
        self.systemVxoaUserSpaceRoutingPassthroughTemp()
