import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr,
    pytest.mark.networking_userspacerouting_common,
    pytest.mark.test_user_space_routing_dual_bridge_lan1_to_wan1_tunnel_vlan
]
class TestUserSpaceRoutingDualBridgeLan1ToWan1TunnelVlan(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-31785: USR-TC-100: Dual Brige Mode - LAN1 to WAN1 Tunnel - VLAN
    author: yizhang
    """

    def init(self):
        self.sps_name = ['vxb1', 'vxa1']
        self.tgs_name = ['tgb5', 'tga1']
        self.wan_nh = self.tb_params['VR9-G2-VLAN-IP']
        self.wan_ips = [self.tb_params['vxb1-bvi1-vlan-ip'], self.tb_params['vxa1-wan0-ip']]
        self.skip_errors = True

    def test_user_space_routing_dual_bridge_lan1_to_wan1_tunnel_vlan(self):
        self.systemVxoaUserSpaceRoutingTunnelTemp()

    def before(self):
        self.def_lan_routing = self.bridge + '%s' % (' lan1.73' if self.beyond820 else '')
        self.step.genStep('Configure tg source ip with the vlan ip.')
        self.tgs[0]['datapath_ip'] = self.tb_params['tgb5-eth1-vlan-ip']
        self.confTgDefRoute(self.tb_params['VR12-G3-VLAN-IP'])

    def changeDeployment(self):
        self.step.genStep("Add VLAN interfaces bvi1.x.")
        interfaces = [[[self.tb_params['vxb1-bvi0-ip'], None, self.tb_params['VR8-G2']]],
                      [[self.tb_params['vxb1-bvi1-vlan-ip'], self.tb_params['vxb1-bvi1-vlan-id'], self.wan_nh]]]
        self.step.genInfo(interfaces)
        postDeploymentByRestURL("bridge", interfaces, 24, self.sps[0])
        self.spsessions[0] = ApplianceSession(self.sps[0])

    def restore(self):
        self.step.genStep("Restore tg default route.")
        self.confTgDefRoute(self.tb_params['VR12-G3'])

    def restoreDeployment(self):
        self.step.genStep("Restore appliance deployment.")
        interfaces_keep = [[[self.tb_params['vxb1-bvi0-ip'], None, self.tb_params['VR8-G2']]],
                           [[self.tb_params['vxb1-bvi1-ip'], None, self.tb_params['VR9-G2']]]]
        self.step.genInfo(interfaces_keep)
        postDeploymentByRestURL("bridge", interfaces_keep, 24, self.sps[0])
        self.spsessions[0] = ApplianceSession(self.sps[0])

    def sendTraffic(self, params=''):
        """
        Send icmp traffic.
        :param parameters
        :return:
        """
        self.step.genStep("Send ping traffic.")
        params="-I eth1.72"
        pinging(self.tgs[0], self.tgs[1], params)
        time.sleep(3)
