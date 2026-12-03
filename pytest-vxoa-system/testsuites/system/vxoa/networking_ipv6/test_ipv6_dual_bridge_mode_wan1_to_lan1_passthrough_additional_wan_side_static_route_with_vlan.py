import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_data_ipv6,
    pytest.mark.networking_ipv6,
    pytest.mark.test_ipv6_dual_bridge_mode_wan1_to_lan1_passthrough_additional_wan_side_static_route_with_vlan
]
class TestIPV6DualBridgeWan1toLan1PassthroughAdditionalWanSideStaticRouteWithVlan(SystemVxoaDataIPv6Temp, TestCase):
    """
    vxoa-39018: Dual Bridge Mode - WAN1 to LAN1 - Pass-Through, Additional Wan Side Static route with VLAN- IPv6
    author: Roxanne
    """
    def init(self):
        self.sps_name = ['vxb1']
        self.tgs_name = ['tgc2', 'tgb5']
        self.vrs_name = ['VR23', 'VR25']
        self.tg_sub = re.findall(r'.*::', self.tb_params['tgb5-eth1'])[0]
        self.wan_nh_1 = self.tb_params['VR23-G2-VLAN-IP']
        self.wan_nh_2 = self.tb_params['VR23-G2']
        self.lan_nh_1 = self.tb_params['VR25-G1-VLAN-IP']
        self.lan_nh_2 = self.tb_params['VR25-G1']
        self.wan_ips = [self.tb_params['vxb1-bvi1-vlan-ip']]
        self.cus_tunnel = genRandomChar('alphabet', 8)
        self.def_tunnel = 'nexthop_%s_bvi1.%s' % (self.wan_nh_1, self.tb_params['vxb1-bvi1-vlan-id-add'])
        self.def_wan_routing = self.pass_through
        self.def_lan_routing = self.bridge
        self.cus_wan_routing = self.cus_tunnel
        self.skip_errors = True

    def test_ipv6_dual_bridge_mode_wan1_to_lan1_passthrough_additional_wan_side_static_route_with_vlan(self):
        self.systemVxoaIPv6PassthroughTemp()

    def before(self):
        self.step.genStep("Configure %s default router." % self.vrs_name[0])
        self.confVrRoute(self.vrs[0]['vr_sess'], self.tg_sub+"/64", self.lan_nh_1, self.lan_nh_2)
        self.step.genStep("Configure %s default router." % self.vrs_name[1])
        self.confVrRoute(self.vrs[1]['vr_sess'], '::/0', self.wan_nh_1, self.wan_nh_2)

    def changeDeployment(self):
        self.step.genStep("Create VLAN interfaces bvi0.x.")
        interfaces = [[[self.tb_params['vxb1-bvi0-ip'], None, self.tb_params['VR8-G2']]],
                     [[self.tb_params['vxb1-bvi1-vlan-ip'], self.tb_params['vxb1-bvi1-vlan-id-add'], self.wan_nh_1]]]
        self.step.genInfo(interfaces)
        postDeploymentByRestURL("bridge", interfaces, 64, self.sps[0])
        self.spsessions[0] = ApplianceSession(self.sps[0])

    def restoreDeployment(self):
        self.step.genStep("Restore %s default router." % self.vrs_name[0])
        self.confVrRoute(self.vrs[0]['vr_sess'], self.tg_sub+"/64", self.lan_nh_2, self.lan_nh_1)
        self.step.genStep("Restore %s default router." % self.vrs_name[1])
        self.confVrRoute(self.vrs[1]['vr_sess'], '::/0', self.wan_nh_2, self.wan_nh_1)

    def restore(self):
        self.step.genStep("Restore appliance deployment.")
        interfaces_keep = [[[self.tb_params['vxb1-bvi0-ip'], None, self.tb_params['VR8-G2']]],
                           [[self.tb_params['vxb1-bvi1-ip'], None, self.tb_params['VR9-G2']]]]
        self.step.genInfo(interfaces_keep)
        postDeploymentByRestURL("bridge", interfaces_keep, 64, self.sps[0])
        self.spsessions[0] = ApplianceSession(self.sps[0])