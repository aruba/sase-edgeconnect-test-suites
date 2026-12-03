import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr,
    pytest.mark.networking_userspacerouting_common,
    pytest.mark.test_user_space_routing_dual_bridge_wan1_to_lan1_tunnel_sub_interface_with_tunnel
]
class TestUserSpaceRoutingDualBridgeWan1ToLan1TunnelSubInterfaceWithTunnel(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-31789: USR-TC-158: Dual Brige Mode - WAN1 to LAN1 Tunnel - Sub Interface with tunnel
    author: yizhang
    """

    def init(self):
        self.sps_name = ['vxb1', 'vxd1']
        self.tgs_name = ['tgd1', 'tgb5']
        self.wan_nh = self.tb_params['VR9-G2']
        self.lan_nh = self.tb_params['VR12-G1']
        self.wan_sub = "%s11" % re.findall(r'.*\.', self.tb_params['vxb1-bvi1-ip'])[0]
        self.wan_ips = [self.wan_sub, self.tb_params['vxd1-mgmt0-ip']]
        self.def_lan_routing = 'nexthop_%s_bvi1' % self.lan_nh

    def test_user_space_routing_dual_bridge_wan1_to_lan1_tunnel_sub_interface_with_tunnel(self):
        self.systemVxoaUserSpaceRoutingTunnelTemp()

    def changeDeployment(self):
        self.step.genStep("Add sub interface to bvi1.")
        interfaces = [[[self.tb_params['vxb1-bvi0-ip'], None, self.tb_params['VR8-G2']]],
                      [[self.tb_params['vxb1-bvi1-ip'], None, self.wan_nh], [self.wan_sub, None, self.wan_nh]]]
        self.step.genInfo(interfaces)
        postDeploymentByRestURL("bridge", interfaces, 24, self.sps[0])

    def restoreDeployment(self):
        self.step.genStep("Restore appliance deployment.")
        interfaces_keep = [[[self.tb_params['vxb1-bvi0-ip'], None, self.tb_params['VR8-G2']]],
                           [[self.tb_params['vxb1-bvi1-ip'], None, self.tb_params['VR9-G2']]]]
        self.step.genInfo(interfaces_keep)
        postDeploymentByRestURL("bridge", interfaces_keep, 24, self.sps[0])

    def addSubnets(self):
        self.spsessions[0].execute("subnet %s/32 nexthop %s" % (self.tgs[1]['datapath_ip'], self.lan_nh))

    def createRoutePolicy(self):
        self.step.genStep("Create a route policy and set Destination with the user added tunnel.")
        self.spsessions[0].execute("route-map map1 %s match matchstr src_ip:%s/32,dst_ip:%s/32" % (self.priority, self.tgs[1]['datapath_ip'], self.tgs[0]['datapath_ip']))
        self.spsessions[0].execute("route-map map1 %s set tunnel %s if-down pass-through" % (self.priority, self.cus_tunnel))

