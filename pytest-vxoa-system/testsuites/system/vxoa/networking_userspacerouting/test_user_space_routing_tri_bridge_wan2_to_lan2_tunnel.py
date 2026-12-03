import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr,
    pytest.mark.networking_userspacerouting_common,
    pytest.mark.test_user_space_routing_tri_bridge_wan2_to_lan2_tunnel
]
class TestUserSpaceRoutingTriBridgeWan2ToLan2Tunnel(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-39295: USR-TC-304: Tri Brige Mode - WAN2 to LAN2 - Tunnel
    author: yizhang
    """

    def init(self):
        self.sps_name = ['vxb1', 'vxd1']
        self.tgs_name = ['tgd1', 'tgb6']
        self.wan_nh = self.tb_params['VR10-G2']
        self.lan_nh = self.tb_params['VR13-G1']
        self.wan_ips = [self.tb_params['vxb1-bvi2-ip'], self.tb_params['vxd1-mgmt0-ip']]
        self.def_lan_routing = "nexthop_%s_bvi2" % self.lan_nh
        self.skip_errors = True

    def test_user_space_routing_tri_bridge_wan2_to_lan2_tunnel(self):
        self.systemVxoaUserSpaceRoutingTunnelTemp()

    def changeDeployment(self):
        self.step.genStep("Add interface bvi2.")
        self.interfaces = [[[self.tb_params['vxb1-bvi0-ip'], None, self.tb_params['VR8-G2']]],
                           [[self.tb_params['vxb1-bvi1-ip'], None, self.tb_params['VR9-G2']]],
                           [[self.tb_params['vxb1-bvi2-ip'], None, self.tb_params['VR10-G2']]]]
        postDeploymentByRestURL('bridge', self.interfaces, 24, self.sps[0])
        time.sleep(120)
        self.spsessions[0] = ApplianceSession(self.sps[0])

    def restoreDeployment(self):
        self.step.genStep("Restore appliance deployment.")
        self.interfaces = [[[self.tb_params['vxb1-bvi0-ip'], None, self.tb_params['VR8-G2']]],
                           [[self.tb_params['vxb1-bvi1-ip'], None, self.tb_params['VR9-G2']]]]
        postDeploymentByRestURL('bridge', self.interfaces, 24, self.sps[0])
        self.spsessions[0] = ApplianceSession(self.sps[0])

    def addSubnets(self):
        self.spsessions[0].execute("subnet %s/32 nexthop %s" % (self.tgs[1]['datapath_ip'], self.lan_nh))

    def createRoutePolicy(self):
        self.step.genStep("Create a route policy and set Destination with the user added tunnel.")
        self.spsessions[0].execute("route-map map1 %s match matchstr src_ip:%s/32,dst_ip:%s/32" % (self.priority, self.tgs[1]['datapath_ip'], self.tgs[0]['datapath_ip']))
        self.spsessions[0].execute("route-map map1 %s set tunnel %s if-down pass-through" % (self.priority, self.cus_tunnel))

