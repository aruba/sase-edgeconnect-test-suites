import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_data_ipv6,
    pytest.mark.networking_ipv6
]
class TestIPV6DualBridgeLan1toWan1TunnelVlanSubInterfaceAndNativeVlanWithPassthroughTunnelsForVlanInterfaces(SystemVxoaDataIPv6Temp, TestCase):
    """
    vxoa-39008: Dual Brige - LAN1 to WAN1 - Tunnel- VLAN, Sub interface and Native VLAN with Pass-Through Tunnels for VLAN_Interfaces- IPv6
    author: Roxanne
    """
    def init(self):
        self.sps_name = ['vxb1']
        self.tgs_name = ['tgb5', 'tgb2']
        self.vrs_name = ['VR9', 'VR12']
        self.tg_sub = re.findall(r'.*::', self.tb_params['tgb5-eth1'])[0]
        self.nexthop = self.tb_params['VR12-G1-VLAN-IP']
        self.wan_sub = "%s11" % self.tb_params['vxb1-bvi1-ip']
        self.wan_nh = self.tb_params['VR9-G2-VLAN-IP']
        self.wan_ips = [self.tb_params['vxb1-bvi1-vlan-ip']]
        #self.def_tunnel = 'nexthop_%s_bvi1.%s' % (self.wan_nh, self.tb_params['vxb1-bvi1-vlan-id'])
        #self.def_tunnel = 'BRIDGE'
        self.cus_tunnel = genRandomChar('alphabet', 8)
        self.cus_wan_routing = self.cus_tunnel
        self.def_lan_routing = self.bridge

    def test_ipv6_dual_bridge_lan1_to_wan1_tunnel_vlan_sub_interface_and_native_vlan_with_pass_through_tunnels_for_vlan_interfaces(self):
        self.before()

        self.changeDeployment()
        self.addSubnets()

        self.createTunnel()
        self.createRoutePolicy()

        self.verifyFlowEmpty()

        self.sendTraffic()
        self.verifyFlowRouting(self.cus_tunnel, self.cus_wan_routing, self.def_lan_routing, self.priority)
        self.abortTraffic()

        self.after()

    def before(self):
        self.step.genStep("Configure %s default router." % self.vrs_name[0])
        self.confVrRoute(self.vrs[0]['vr_sess'], self.tg_sub+"/64", self.nexthop, self.tb_params['VR12-G1'])
        self.step.genStep("Configure %s default router." % self.vrs_name[1])
        self.confVrRoute(self.vrs[1]['vr_sess'], '::/0', self.wan_nh, self.tb_params['VR9-G2'])

    def changeDeployment(self):
        self.step.genStep("Create sub interface to bvi1")
        self.spsessions[0].execute(
            'interface bvi1:1 ip address %s /64 nexthop %s' % (self.wan_sub, self.tb_params['VR9-G2']))
        self.step.genStep("Add VLAN interfaces bvi1.x.(Existing interfaces are Native VLAN interfaces.)")
        self.spsessions[0].execute('interface bvi1.%s ip address %s /64 nexthop %s' % (
        self.tb_params['vxb1-bvi1-vlan-id'], self.tb_params['vxb1-bvi1-vlan-ip'], self.wan_nh))

    def restoreDeployment(self):
        self.step.genStep("Restore %s default router." % self.vrs_name[0])
        self.confVrRoute(self.vrs[0]['vr_sess'], self.tg_sub+"/64", self.tb_params['VR12-G1'], self.nexthop)
        self.step.genStep("Restore %s default router." % self.vrs_name[1])
        self.confVrRoute(self.vrs[1]['vr_sess'], '::/0', self.tb_params['VR9-G2'], self.wan_nh)

    def restore(self):
        self.step.genStep("Restore appliance deployment.")
        self.spsessions[0].execute('no interface bvi1:1')
        self.spsessions[0].execute('no interface bvi1.%s' % self.tb_params['vxb1-bvi1-vlan-id'])