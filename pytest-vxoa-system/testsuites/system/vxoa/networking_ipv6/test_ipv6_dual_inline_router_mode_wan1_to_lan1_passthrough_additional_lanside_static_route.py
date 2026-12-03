import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_data_ipv6,
    pytest.mark.networking_ipv6,
    pytest.mark.test_ipv6_dual_inline_router_mode_wan1_to_lan1_passthrough_additional_lanside_static_route
]
class TestIPV6DualInlineWan1toLan1PassthroughAdditionalLanSideStaticRoute(SystemVxoaDataIPv6Temp,TestCase):
    """
    vxoa-39212: Dual Inline Router Mode - WAN1 to LAN1 - Pass-Through, Additional Lan Side Static route - IPv6
    author: Roxanne
    """

    def init(self):
        self.sps_name = ['vxc1', 'vxb1']
        self.tgs_name = ['tgb5', 'tgc5']
        self.wan_nh = self.tb_params['VR15-G2']
        self.lan_nh_2 = self.tb_params['VR18-G1']
        self.lan_nh_1 = self.tb_params['VR29-G1']
        self.wan_ips = [self.tb_params['vxc1-wan1-ip']]
        self.def_tunnel = 'nexthop_%s_wan1' % self.wan_nh
        self.cus_tunnel = genRandomChar('alphabet', 8)
        self.def_wan_routing = '%s (%s)' % (self.pass_through, self.def_tunnel)
        self.cus_wan_routing = '%s (%s)' % (self.cus_tunnel, self.def_tunnel)
        self.def_lan_routing = 'nexthop_%s_lan1' % self.lan_nh_1
        self.lan_sub = re.findall(r'.*::', self.tb_params['tgc5-eth1'])[0]
        self.wan_sub = re.findall(r'.*::', self.tb_params['tgb5-eth1'])[0]

    def test_ipv6_dual_inline_router_mode_wan1_to_lan1_passthrough_additional_lanside_static_route(self):
        self.systemVxoaIPv6PassthroughTemp()

    def addSubnets(self):
        self.step.genStep("Add subnets.")
        self.spsessions[0].execute("subnet %s/64 nexthop %s metric 1" % (self.lan_sub, self.lan_nh_1))  # LAN side route
        self.spsessions[0].execute("subnet %s/64 nexthop %s metric 2" % (self.lan_sub, self.lan_nh_2))  # LAN side route
        self.spsessions[0].execute("subnet %s/64 nexthop %s" % (self.wan_sub, self.wan_nh))  # WAN side route
        time.sleep(10)