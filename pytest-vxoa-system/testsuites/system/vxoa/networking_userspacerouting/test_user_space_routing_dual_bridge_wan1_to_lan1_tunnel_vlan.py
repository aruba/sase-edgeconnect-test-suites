import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr,
    pytest.mark.networking_userspacerouting_mini,
    pytest.mark.test_user_space_routing_dual_bridge_wan1_to_lan1_tunnel_vlan
]
class TestUserSpaceRoutingDualBridgeWan1ToLan1TunnelVlan(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-31784: USR-TC-150: Dual Brige Mode - WAN1 to LAN1 Tunnel - VLAN
    author: yizhang
    """

    def init(self):
        self.sps_name = ['vxb1', 'vxd1']
        self.tgs_name = ['tgd1', 'tgb5']
        self.wan_nh = self.tb_params['VR9-G2-VLAN-IP']
        self.lan_nh = self.tb_params['VR12-G1-VLAN-IP']
        self.wan_ips = [self.tb_params['vxb1-bvi1-vlan-ip'], self.tb_params['vxd1-mgmt0-ip']]
        self.def_lan_routing = 'nexthop_%s_bvi1.%s' % (self.lan_nh, self.tb_params['vxb1-bvi1-vlan-id'])
        self.skip_errors = True
        self.dest_tgd1 = (lab_credentials.get('ip_1061') + "/24")
        self.route_dev = "eth1.72"

    def test_user_space_routing_dual_bridge_wan1_to_lan1_tunnel_vlan(self):
        self.systemVxoaUserSpaceRoutingTunnelTemp()

    def before(self):
        self.step.genStep('Configure tg source ip with the vlan ip.')
        self.tgs[1]['datapath_ip'] = self.tb_params['tgb5-eth1-vlan-ip']
        self.confTgDefRoute(self.tb_params['VR12-G3-VLAN-IP'], 1)
        self.tgs[1]['tgsess'].execute("ip route add %s via %s dev %s" % (self.dest_tgd1,self.tb_params['VR12-G3-VLAN-IP'], self.route_dev))

    def changeDeployment(self):
        self.step.genStep("Add VLAN interfaces bvi1.x.")
        interfaces = [[[self.tb_params['vxb1-bvi0-ip'], None, self.tb_params['VR8-G2']]],
                      [[self.tb_params['vxb1-bvi1-vlan-ip'], self.tb_params['vxb1-bvi1-vlan-id'], self.wan_nh]]]
        self.step.genInfo(interfaces)
        postDeploymentByRestURL("bridge", interfaces, 24, self.sps[0])
        self.spsessions[0] = ApplianceSession(self.sps[0])

    def restore(self):
        self.step.genStep("Restore tg default route.")
        self.confTgDefRoute(self.tb_params['VR12-G3'], 1)
        self.tgs[1]['tgsess'].execute("ip route del %s via %s dev %s" % (self.dest_tgd1,self.tb_params['VR12-G3-VLAN-IP'], self.route_dev))

    def restoreDeployment(self):
        self.step.genStep("Restore appliance deployment.")
        interfaces_keep = [[[self.tb_params['vxb1-bvi0-ip'], None, self.tb_params['VR8-G2']]],
                           [[self.tb_params['vxb1-bvi1-ip'], None, self.tb_params['VR9-G2']]]]
        self.step.genInfo(interfaces_keep)
        postDeploymentByRestURL("bridge", interfaces_keep, 24, self.sps[0])
        self.spsessions[0] = ApplianceSession(self.sps[0])

    def addSubnets(self):
        self.spsessions[0].execute("subnet %s/32 nexthop %s" % (self.tgs[1]['datapath_ip'], self.lan_nh))

    def createRoutePolicy(self):
        self.step.genStep("Create a route policy and set Destination with the user added tunnel.")
        self.spsessions[0].execute("route-map map1 %s match matchstr src_ip:%s/32,dst_ip:%s/32" % (self.priority, self.tgs[1]['datapath_ip'], self.tgs[0]['datapath_ip']))
        self.spsessions[0].execute("route-map map1 %s set tunnel %s if-down pass-through" % (self.priority, self.cus_tunnel))

