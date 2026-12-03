import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr,
    pytest.mark.networking_userspacerouting_common,
    pytest.mark.test_user_space_routing_dual_bridge_lan1_to_wan0_passthrough
]
class TestUserSpaceRoutingDualBridgeLan1ToWan0Passthrough(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-31721: USR-TC-82: Dual Brige Mode - LAN1 to WAN0 - Pass-through
    author: yizhang
    """

    def init(self):
        self.sps_name = ['vxb1']
        self.tgs_name = ['tgb5', 'tgb1']
        self.wan_nh = self.tb_params['VR8-G2']
        self.wan_ips = [self.tb_params['vxb1-bvi0-ip']]
        self.def_tunnel = 'nexthop_%s_bvi0' % self.wan_nh
        self.cus_tunnel = 'pt_tunnel_%s_%s' % (self.sps_name[0], self.wan_ips[0])

    def before(self):
        self.def_wan_routing = '%s (%s%s)' % (self.pass_through, self.bridge, ' wan1' if self.beyond820 else '')
        self.def_lan_routing = self.bridge + '%s' % (' lan1' if self.beyond820 else '')
        self.cus_wan_routing = '%s (%s%s)' % (self.cus_tunnel, self.bridge if self.beyond819 else self.def_tunnel, ' wan1' if self.beyond820 else '')

    def test_user_space_routing_dual_bridge_lan1_to_wan0_passthrough(self):
        self.systemVxoaUserSpaceRoutingPassthroughTemp()
