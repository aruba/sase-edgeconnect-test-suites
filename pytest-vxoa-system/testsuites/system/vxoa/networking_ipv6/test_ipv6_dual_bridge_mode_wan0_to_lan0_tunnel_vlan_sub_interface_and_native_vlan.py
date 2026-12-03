import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_data_ipv6,
    pytest.mark.networking_ipv6,
    pytest.mark.test_ipv6_dual_bridge_wan0_to_lan0_tunnel_vlan_sub_interface_and_native_vlan
]
class TestIPV6DualBridgeWan0toLan0TunnelVlanSubInterfaceAndNativeVlan(SystemVxoaDataIPv6Temp,TestCase):
    """
    vxoa-39035: Dual Brige -WAN0 to LAN0 - Tunnel- VLAN, Sub Interface and Native VLAN- IPv6
    author: Roxanne
    """
    def init(self):
        self.sps_name = ['vxb1', 'vxa1']
        self.tgs_name = ['tga1', 'tgb4']
        self.vrs_name = ['VR8', 'VR11']
        self.tg_sub = re.findall(r'.*::', self.tb_params['tgb4-eth1'])[0]
        self.nexthop = self.tb_params['VR11-G1-VLAN-IP']
        self.wan_sub = "%s11" % self.tb_params['vxb1-bvi0-ip']
        self.wan_nh = self.tb_params['VR8-G2-VLAN-IP']
        self.wan_ips = [self.tb_params['vxb1-bvi0-vlan-ip'], self.tb_params['vxa1-wan0-ip']]
        #self.def_lan_routing = 'BRIDGE'

        self.def_lan_routing = 'nexthop_%s_bvi0.%s' % (self.nexthop, self.tb_params['vxb1-bvi0-vlan-id'])
        self.wan_subnet = re.findall(r'.*::', self.tb_params['tga1-eth1'])[0]

    def test_ipv6_dual_bridge_wan0_to_lan0_tunnel_vlan_sub_interface_and_native_vlan(self):
        self.systemVxoaIPv6TunnelTemp()

    def before(self):
        self.step.genStep("Configure %s default router." % self.vrs_name[0])
        self.confVrRoute(self.vrs[0]['vr_sess'], self.tg_sub+"/64", self.nexthop, self.tb_params['VR11-G1'])
        self.step.genStep("Configure %s default router." % self.vrs_name[1])
        self.confVrRoute(self.vrs[1]['vr_sess'], '::/0', self.wan_nh, self.tb_params['VR8-G2'])

    def changeDeployment(self):
        self.step.genStep("Create sub interface to bvi0")
        self.spsessions[0].execute(
            'interface bvi0:1 ip address %s /64 nexthop %s' % (self.wan_sub, self.tb_params['VR8-G2']))
        self.step.genStep("Add VLAN interfaces bvi0.x.(Existing interfaces are Native VLAN interfaces.)")
        self.spsessions[0].execute('interface bvi0.%s ip address %s /64 nexthop %s' % (
        self.tb_params['vxb1-bvi0-vlan-id'], self.tb_params['vxb1-bvi0-vlan-ip'], self.wan_nh))

    def restoreDeployment(self):
        self.step.genStep("Restore %s default router." % self.vrs_name[0])
        self.confVrRoute(self.vrs[0]['vr_sess'], self.tg_sub+"/64", self.tb_params['VR11-G1'], self.nexthop)
        self.step.genStep("Restore %s default router." % self.vrs_name[1])
        self.confVrRoute(self.vrs[1]['vr_sess'], '::/0', self.tb_params['VR8-G2'], self.wan_nh)

    def restore(self):
        self.step.genStep("Restore appliance deployment.")
        self.spsessions[0].execute('no interface bvi0:1')
        self.spsessions[0].execute('no interface bvi0.%s' % self.tb_params['vxb1-bvi0-vlan-id'])

    def addSubnets(self):
        self.step.genStep("Add subnets.")
        self.spsessions[0].execute("subnet %s/64 nexthop %s" % (self.tg_sub, self.nexthop))  # LAN side route
        self.spsessions[1].execute("subnet %s/64 nexthop %s" % (self.wan_subnet, self.tb_params['VR1-G2']))