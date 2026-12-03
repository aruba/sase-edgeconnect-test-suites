import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_data_ipv6,
    pytest.mark.networking_ipv6,
    pytest.mark.test_ipv6_dual_inline_router_mode_lan1_to_wan1_passthrough_additional_wanside_static_route
]
class TestIPV6DualInlineLan1toWan1PassthroughAdditionalWanSideStaticRoute(SystemVxoaDataIPv6Temp,TestCase):
    """
    vxoa-39174: Dual Inline Router Mode - LAN1 to WAN1 - Pass-Through, Additional Wan Side Static route - IPv6
    author: Roxanne
    """

    def init(self):
        self.sps_name = ['vxc1', 'vxb1']
        self.tgs_name = ['tgc5', 'tgb5']
        self.wan_nh_2 = self.tb_params['VR15-G2']
        self.wan_nh_1 = self.tb_params['VR27-G2']
        self.lan_nh = self.tb_params['VR18-G1']
        self.wan_ips = [self.tb_params['vxc1-wan1-ip']]
        self.def_tunnel = 'nexthop_%s_wan1' % self.wan_nh_1
        self.cus_tunnel = genRandomChar('alphabet', 8)
        self.def_wan_routing = '%s (%s)' % (self.pass_through, self.def_tunnel)
        self.cus_wan_routing = '%s (%s)' % (self.cus_tunnel, self.def_tunnel)
        self.def_lan_routing = 'nexthop_%s_lan1' % self.lan_nh
        self.lan_sub = re.findall(r'.*::', self.tb_params['tgc5-eth1'])[0]
        self.wan_sub = re.findall(r'.*::', self.tb_params['tgb5-eth1'])[0]

    def test_ipv6_dual_inline_router_mode_lan1_to_wan1_passthrough_additional_wanside_static_route(self):
        self.systemVxoaIPv6PassthroughTemp()

    def addSubnets(self):
        self.step.genStep("Add subnets.")
        self.spsessions[0].execute("subnet %s/64 nexthop %s" % (self.lan_sub, self.lan_nh)) #LAN side route
        # next-hop wan_nh_1, metric 1;next-hop wan_nh_2, metric 2;
        self.spsessions[0].execute("subnet %s/64 nexthop %s metric 1" % (self.wan_sub, self.wan_nh_1)) #WAN side route 1
        self.spsessions[0].execute("subnet %s/64 nexthop %s metric 2" % (self.wan_sub, self.wan_nh_2)) #WAN side route 2
        time.sleep(10)