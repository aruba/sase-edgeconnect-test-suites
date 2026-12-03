import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr,
    pytest.mark.networking_userspacerouting_common,
    pytest.mark.test_user_space_routing_dual_bridge_lan1_to_wan1_tunnel_sub_interface_with_tunnel
]
class TestUserSpaceRoutingDualBridgeLan1ToWan1TunnelSubInterfaceWithTunnel(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-31773: USR-TC-108: Dual Brige Mode - LAN1 to WAN1 Tunnel - Sub Interface with tunnel
    author: yizhang
    """

    def init(self):
        self.sps_name = ['vxb1', 'vxa1']
        self.tgs_name = ['tgb5', 'tga1']
        self.wan_nh = self.tb_params['VR9-G2']
        self.lan_nh = self.tb_params['VR12-G1']
        self.wan_sub = "%s11" % re.findall(r'.*\.', self.tb_params['vxb1-bvi1-ip'])[0]
        self.wan_ips = [self.wan_sub, self.tb_params['vxa1-wan0-ip']]
        self.def_lan_routing = 'nexthop_%s_bvi1' % self.lan_nh

    def test_user_space_routing_dual_bridge_lan1_to_wan1_tunnel_sub_interface_with_tunnel(self):
        self.systemVxoaUserSpaceRoutingTunnelTemp()

    def changeDeployment(self):
        self.step.genStep("Create sub interface to bvi1")
        self.interfaces = [[[self.tb_params['vxb1-bvi0-ip'], None, self.tb_params['VR8-G2']]],
                           [[self.tb_params['vxb1-bvi1-ip'], None, self.tb_params['VR9-G2']], [self.wan_sub, None, self.tb_params['VR9-G2']]]]
        postDeploymentByRestURL('bridge', self.interfaces, 24, self.sps[0])

    def restoreDeployment(self):
        self.step.genStep("Restore appliance deployment.")
        self.interfaces = [[[self.tb_params['vxb1-bvi0-ip'], None, self.tb_params['VR8-G2']]],
                           [[self.tb_params['vxb1-bvi1-ip'], None, self.tb_params['VR9-G2']]]]
        postDeploymentByRestURL('bridge', self.interfaces, 24, self.sps[0])

    def addSubnets(self):
        self.spsessions[0].execute("subnet %s/32 nexthop %s" % (self.tgs[0]['datapath_ip'], self.lan_nh))