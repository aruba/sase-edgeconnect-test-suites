import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_data_ipv6,
    pytest.mark.networking_ipv6,
    pytest.mark.test_ipv6_dual_inline_router_mode_lan1_to_wan0_passthrough
]
class TestIPV6DualInlineLan1toWan0Passthrough(SystemVxoaDataIPv6Temp,TestCase):
    """
    vxoa-39170: Dual Inline Router Mode - LAN1 to WAN0 - Pass-Through - IPv6
    author: Roxanne
    """

    def init(self):
        self.sps_name = ['vxc1']
        self.tgs_name = ['tgc5', 'tgc1']
        self.wan_nh = self.tb_params['VR14-G2']
        self.lan_nh = self.tb_params['VR18-G1']
        self.wan_ips = [self.tb_params['vxc1-wan0-ip']]
        self.def_tunnel = 'nexthop_%s_wan0' % self.wan_nh
        self.cus_tunnel = genRandomChar('alphabet', 8)
        self.def_wan_routing = '%s (%s)' % (self.pass_through, self.def_tunnel)
        self.cus_wan_routing = '%s (%s)' % (self.cus_tunnel, self.def_tunnel)
        self.def_lan_routing = 'nexthop_%s_lan1' % self.lan_nh
        self.lan_sub = re.findall(r'.*::', self.tb_params['tgc5-eth1'])[0]
        self.wan_sub = re.findall(r'.*::', self.tb_params['tgc1-eth1'])[0]

    def test_ipv6_dual_inline_router_mode_lan1_to_wan0_passthrough(self):
        self.systemVxoaIPv6PassthroughTemp()

    def addSubnets(self):
        self.step.genStep("Add subnets.")
        self.spsessions[0].execute("subnet %s/64 nexthop %s dir from-wan" % (self.lan_sub, self.lan_nh)) #LAN side route
        self.spsessions[0].execute("subnet %s/64 nexthop %s dir from-lan" % (self.wan_sub, self.wan_nh)) #WAN side route