import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_data_ipv6,
    pytest.mark.networking_ipv6,
    pytest.mark.test_ipv6_dual_inline_router_mode_wan1_to_lan1_passthroughunshaped
]
class TestIPV6DualInlineRouterWan1toLan1PassthroughUnshaped(SystemVxoaDataIPv6Temp,TestCase):
    """
    vxoa-39206: Dual Inline Router Mode - WAN0 to LAN0  Pass-Through-Unshaped - IPv6
    author: Roxanne
    """

    def init(self):
        self.sps_name = ['vxc1']
        self.tgs_name = ['tgc2', 'tgc5']
        self.wan_nh = self.tb_params['VR15-G2']
        self.lan_nh = self.tb_params['VR18-G1']
        self.wan_ips = [self.tb_params['vxc1-wan1-ip']]
        self.def_tunnel = 'nexthop_%s_wan1' % self.wan_nh
        self.def_wan_routing = '%s (%s)' % (self.pass_through_unshaped, self.def_tunnel)
        self.def_lan_routing = 'nexthop_%s_lan1' % self.lan_nh
        self.lan_sub = re.findall((r'.*::'), self.tb_params['tgc5-eth1'])[0]
        self.wan_sub = re.findall((r'.*::'), self.tb_params['tgc2-eth1'])[0]

    def test_ipv6_dual_inline_router_mode_wan1_to_lan1_passthroughunshaped(self):
        self.systemVxoaIPv6PassthroughUnshapedTemp()

    def addSubnets(self):
        # Format: subnet <redacted-ip>/64 nexthop <redacted-ip>
        self.step.genStep("Add subnets.")
        self.spsessions[0].execute(
            "subnet %s/64 nexthop %s dir from-wan" % (self.lan_sub, self.lan_nh))  # LAN side route
        self.spsessions[0].execute(
            "subnet %s/64 nexthop %s dir from-lan" % (self.wan_sub, self.wan_nh))  # WAN side route