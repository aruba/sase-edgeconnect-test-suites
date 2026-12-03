import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr,
    pytest.mark.networking_userspacerouting_common,
    pytest.mark.test_user_space_routing_dual_bridge_wan0_to_lan0_tunnel_vlan
]
class TestUserSpaceRoutingDualBridgeWan0ToLan0TunnelVlan(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-31775: USR-TC-149: Dual Brige Mode - WAN0 to LAN0 Tunnel - VLAN
    author: yizhang
    """

    def init(self):
        self.sps_name = ['vxb1', 'vxd1']
        self.tgs_name = ['tgd1', 'tgb4']
        self.vrs_name = ['VR11']
        self.wan_nh = self.tb_params['VR8-G2-VLAN-IP']
        self.lan_nh = self.tb_params['VR11-G1-VLAN-IP']
        self.wan_ips = [self.tb_params['vxb1-bvi0-vlan-ip'], self.tb_params['vxd1-mgmt0-ip']]
        self.def_lan_routing = 'nexthop_%s_bvi0.%s' % (self.lan_nh, self.tb_params['vxb1-bvi0-vlan-id'])
        self.skip_errors = True

    def test_user_space_routing_dual_bridge_wan0_to_lan0_tunnel_vlan(self):
        self.systemVxoaUserSpaceRoutingTunnelTemp()

    def changeDeployment(self):
        self.step.genStep("Add VLAN interfaces bvi0.x.")
        interfaces = [[[self.tb_params['vxb1-bvi0-vlan-ip'], self.tb_params['vxb1-bvi0-vlan-id'], self.wan_nh]],
                      [[self.tb_params['vxb1-bvi1-ip'], None, self.tb_params['VR9-G2']]]]
        self.step.genInfo(interfaces)
        postDeploymentByRestURL("bridge", interfaces, 24, self.sps[0])
        self.spsessions[0] = ApplianceSession(self.sps[0])

        self.configVrRoutes(self.vrs[0]['vr_sess'], self.tgs[0]['datapath_ip']+'/32', self.tb_params['vxb1-bvi0-vlan-ip'])

    def restoreDeployment(self):
        self.step.genStep("Restore appliance deployment.")
        interfaces_keep = [[[self.tb_params['vxb1-bvi0-ip'], None, self.tb_params['VR8-G2']]],
                           [[self.tb_params['vxb1-bvi1-ip'], None, self.tb_params['VR9-G2']]]]
        self.step.genInfo(interfaces_keep)
        postDeploymentByRestURL("bridge", interfaces_keep, 24, self.sps[0])
        self.spsessions[0] = ApplianceSession(self.sps[0])

    def restore(self):
        self.configVrRoutes(self.vrs[0]['vr_sess'], self.tgs[0]['datapath_ip']+'/32', None, False)


    def addSubnets(self):
        self.spsessions[0].execute("subnet %s/32 nexthop %s" % (self.tgs[1]['datapath_ip'], self.lan_nh))

    def createRoutePolicy(self):
        self.step.genStep("Create a route policy and set Destination with the user added tunnel.")
        self.spsessions[0].execute("route-map map1 %s match matchstr src_ip:%s/32,dst_ip:%s/32" % (self.priority, self.tgs[1]['datapath_ip'], self.tgs[0]['datapath_ip']))
        self.spsessions[0].execute("route-map map1 %s set tunnel %s if-down pass-through" % (self.priority, self.cus_tunnel))

