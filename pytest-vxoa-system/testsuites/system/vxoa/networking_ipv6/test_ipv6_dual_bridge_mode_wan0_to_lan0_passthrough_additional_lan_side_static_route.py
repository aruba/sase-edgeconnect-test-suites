import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_data_ipv6,
    pytest.mark.networking_ipv6,
    pytest.mark.test_ipv6_dual_bridge_mode_wan0_to_lan0_passthrough_additional_lan_side_static_route
]
class TestIPV6DualBridgeWan0toLan0PassthroughAdditionalLanSideStaticRoute(SystemVxoaDataIPv6Temp,TestCase):
    """
    vxoa-39019: Dual Bridge Mode - WAN0 to LAN0 - Pass-Through, Additional Lan Side Static route - IPv6
    author: Roxanne
    """
    def init(self):
        self.sps_name = ['vxb1']
        self.tgs_name = ['tgb1', 'tgb4']
        self.vrs_name = ['VR8', 'VR24']
        self.tg_sub = re.findall(r'.*::', self.tb_params['tgb4-eth1'])[0]
        self.wan_nh_1 = self.tb_params['VR8-G2']
        self.wan_nh_2 = self.tb_params['VR22-G2']
        self.lan_nh_1 = self.tb_params['VR24-G1']
        self.lan_nh_2 = self.tb_params['VR11-G1']
        self.wan_ips = [self.tb_params['vxb1-bvi0-ip']]
        self.def_tunnel = 'nexthop_%s_bvi0' % self.wan_nh_1
        self.cus_tunnel = genRandomChar('alphabet', 8)
        self.def_wan_routing = self.pass_through
        self.def_lan_routing = self.bridge
        self.cus_wan_routing = self.cus_tunnel

    def test_ipv6_dual_bridge_mode_wan0_to_lan0_passthrough_additional_lan_side_static_route(self):
        self.systemVxoaIPv6PassthroughTemp()

    def before(self):
        self.step.genStep("Configure %s default router." % self.vrs_name[0])
        self.confVrRoute(self.vrs[0]['vr_sess'], self.tg_sub+"/64", self.lan_nh_1, self.lan_nh_2)
        self.step.genStep("Configure %s default router." % self.vrs_name[1])
        self.confVrRoute(self.vrs[1]['vr_sess'], '::/0', self.wan_nh_1, self.wan_nh_2)

    def restoreDeployment(self):
        self.step.genStep("Restore %s default router." % self.vrs_name[0])
        self.confVrRoute(self.vrs[0]['vr_sess'], self.tg_sub+"/64", self.lan_nh_2, self.lan_nh_1)
        self.step.genStep("Restore %s default router." % self.vrs_name[1])
        self.confVrRoute(self.vrs[1]['vr_sess'], '::/0', self.wan_nh_2, self.wan_nh_1)