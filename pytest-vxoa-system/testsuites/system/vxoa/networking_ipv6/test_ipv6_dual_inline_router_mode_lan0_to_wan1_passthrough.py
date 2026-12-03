import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_data_ipv6,
    pytest.mark.networking_ipv6,
    pytest.mark.test_ipv6_dual_inline_router_mode_lan0_to_wan1_passthrough
]
class TestIPV6DualInlineLan0toWan1Passthrough(SystemVxoaDataIPv6Temp,TestCase):
    """
    vxoa-39169: Dual Inline Router Mode - LAN0 to WAN1 - Pass-Through - IPv6
    author: Roxanne
    """

    def init(self):
        self.sps_name = ['vxc1']
        self.tgs_name = ['tgc4', 'tgc2']
        self.wan_nh = self.tb_params['VR15-G2']
        self.lan_nh = self.tb_params['VR17-G1']
        self.wan_ips = [self.tb_params['vxc1-wan1-ip']]
        self.def_tunnel = 'nexthop_%s_wan1' % self.wan_nh
        self.cus_tunnel = genRandomChar('alphabet', 8)
        self.def_wan_routing = '%s (%s)' % (self.pass_through, self.def_tunnel)
        self.cus_wan_routing = '%s (%s)' % (self.cus_tunnel, self.def_tunnel)
        self.def_lan_routing = 'nexthop_%s_lan0' % self.lan_nh
        self.lan_sub = re.findall(r'.*::', self.tb_params['tgc4-eth1'])[0]
        self.wan_sub = re.findall(r'.*::', self.tb_params['tgc2-eth1'])[0]

    def test_ipv6_dual_inline_router_mode_lan0_to_wan1_passthrough(self):
        self.systemVxoaIPv6PassthroughTemp()

    def addSubnets(self):
        self.step.genStep("Add subnets.")
        self.spsessions[0].execute("subnet %s/64 nexthop %s dir from-wan" % (self.lan_sub, self.lan_nh)) #LAN side route
        self.spsessions[0].execute("subnet %s/64 nexthop %s dir from-lan" % (self.wan_sub, self.wan_nh)) #WAN side route