import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_data_ipv6,
    pytest.mark.networking_ipv6,
    pytest.mark.test_ipv6_dual_bridge_mode_lan1_to_wan1_passthrough_additional_lan_side_static_route
]
class TestIPV6DualBridgeLan0toWan0PassthroughAdditionalLanSideStaticRoute(SystemVxoaDataIPv6Temp,TestCase):
    """
    vxoa-38990: Dual Bridge Mode - LAN1 to WAN1 - Pass-Through, Additional Lan Side Static route - IPv6
    author: Roxanne
    """
    def init(self):
        self.sps_name = ['vxb1']
        self.tgs_name = ['tgb5', 'tgb2']
        self.vrs_name = ['VR9', 'VR25']
        self.wan_nh = self.tb_params['VR9-G2']
        self.wan_ips = [self.tb_params['vxb1-bvi1-ip']]
        self.def_tunnel = 'nexthop_%s_bvi1' % self.wan_nh
        self.cus_tunnel = genRandomChar('alphabet', 8)
        self.def_wan_routing = self.pass_through
        self.def_lan_routing = self.bridge
        self.tg_sub = re.findall(r'.*::', self.tb_params['tgb5-eth1'])[0]
        self.cus_wan_routing = self.cus_tunnel

    def test_ipv6_dual_brige_mode_lan1_to_wan1_passthrough_additional_lanside_static_route(self):
        self.systemVxoaIPv6PassthroughTemp()

    def before(self):
        self.step.genStep("Configure %s default router." % self.vrs_name[0])
        self.confVrRoute(self.vrs[0]['vr_sess'], self.tg_sub+"/64", self.tb_params['VR25-G1'], self.tb_params['VR12-G1'])
        self.step.genStep("Configure %s default router." % self.vrs_name[1])
        self.confVrRoute(self.vrs[1]['vr_sess'], '::/0', self.tb_params['VR9-G2'], self.tb_params['VR23-G2'])

    def changeDeployment(self):
        self.deleteDfTgRoute()
        self.addDfTgRoute(self.tb_params['VR25-G3'])

    def restore(self):
        self.deleteDfTgRoute()
        self.addDfTgRoute(self.tb_params['VR12-G3'])

    def restoreDeployment(self):
        self.step.genStep("Restore %s default router." % self.vrs_name[0])
        self.confVrRoute(self.vrs[0]['vr_sess'], self.tg_sub+"/64", self.tb_params['VR12-G1'], self.tb_params['VR25-G1'])
        self.step.genStep("Restore %s default router." % self.vrs_name[1])
        self.confVrRoute(self.vrs[1]['vr_sess'], '::/0', self.tb_params['VR23-G2'], self.tb_params['VR9-G2'])