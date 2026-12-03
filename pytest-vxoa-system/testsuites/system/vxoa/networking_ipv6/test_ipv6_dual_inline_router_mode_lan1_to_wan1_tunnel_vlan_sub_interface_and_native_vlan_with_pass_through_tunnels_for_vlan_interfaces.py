import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_data_ipv6,
    pytest.mark.networking_ipv6
]
class TestIPV6DualInlineRouterLan1toWan1TunnelVlanSubInterfaceAndNativeVlanWithPassthroughTunnelsForVlanInterfaces(SystemVxoaDataIPv6Temp,TestCase):
    """
    vxoa-38774: Dual Inline Router Mode - LAN1 to WAN1 - Tunnel- VLAN, Sub interface and Native VLAN with Pass-Through Tunnels for VLAN_Interfaces- IPv6
    author: Roxanne
    """

    def init(self):
        self.sps_name = ['vxc1']
        self.tgs_name = ['tgc5', 'tgc2']
        self.vrs_name = ['VR15', 'VR18']
        self.wan_nh = self.tb_params['VR15-G2-VLAN-IP']
        self.lan_nh = self.tb_params['VR18-G1-VLAN-IP']
        self.wan_sub = "%s11" % self.tb_params['vxc1-wan1-ip']
        self.lan_sub = "%s11" % self.tb_params['vxc1-lan1-ip']
        self.wan_ips = [self.tb_params['vxc1-wan1-vlan-ip']]
        self.lan_subnet = re.findall(r'.*::', self.tb_params['tgc5-eth1'])[0]
        self.wan_subnet = re.findall(r'.*::', self.tb_params['tgc2-eth1'])[0]
        self.lan_next = re.findall(r'.*::', self.tb_params['vxc1-lan1-ip'])[0]
        self.def_tunnel = 'nexthop_%s_wan1.%s' % (self.wan_nh, self.tb_params['vxc1-wan1-vlan-id'])
        self.cus_tunnel = genRandomChar('alphabet', 8)
        self.cus_wan_routing = '%s (%s)' % (self.cus_tunnel, self.def_tunnel)
        self.def_lan_routing = 'nexthop_%s_lan1.%s' % (self.lan_nh, self.tb_params['vxc1-lan1-vlan-id'])

    def test_ipv6_dual_inline_router_mode_lan1_to_wan1_tunnel_vlan_sub_interface_and_native_vlan_with_pass_through_tunnels_for_vlan_interfaces(self):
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

    def addSubnets(self):
        self.step.genStep("Add subnets.")
        self.spsessions[0].execute(
                "subnet %s/64 nexthop %s dir from-wan" % (self.lan_subnet, self.lan_nh))  # LAN side route
        self.spsessions[0].execute(
                "subnet %s/64 nexthop %s dir from-lan" % (self.wan_subnet, self.wan_nh))  # WAN side route

    def before(self):
        self.step.genStep("Configure %s default router." % self.vrs_name[0])
        self.confVrRoute(self.vrs[0]['vr_sess'], self.lan_subnet+"/64", self.tb_params['vxc1-wan1-vlan-ip'], self.tb_params['vxc1-wan1-ip'])
        self.confVrRoute(self.vrs[0]['vr_sess'], self.lan_next+"/64", self.tb_params['vxc1-wan1-vlan-ip'],
                         self.tb_params['vxc1-wan1-ip'])
        self.step.genStep("Configure %s default router." % self.vrs_name[1])
        self.confVrRoute(self.vrs[1]['vr_sess'], '::/0', self.tb_params['vxc1-lan1-vlan-ip'],
                         self.tb_params['vxc1-lan1-ip'])

    def changeDeployment(self):
        self.step.genStep("Create sub interface to lan1 and wan1")
        self.spsessions[0].execute('system router rtr2 ip %s /64 nexthop %s vlan 0' % (self.lan_sub, self.lan_nh))
        self.spsessions[0].execute('system router rtr4 ip %s /64 nexthop %s vlan 0' % (self.wan_sub, self.wan_nh))
        self.step.genStep("Add VLAN interfaces lan1.x and wan1.x.(Existing interfaces are Native VLAN interfaces.)")
        self.spsessions[0].execute('system router rtr2 ip %s /64 nexthop %s vlan %s' %
                                   (self.tb_params['vxc1-lan1-vlan-ip'], self.lan_nh,
                                    self.tb_params['vxc1-lan1-vlan-id']))
        self.spsessions[0].execute('system router rtr4 ip %s /64 nexthop %s vlan %s' %
                                   (self.tb_params['vxc1-wan1-vlan-ip'], self.wan_nh,
                                    self.tb_params['vxc1-wan1-vlan-id']))

    def restore(self):
        self.step.genStep("Restore %s default router." % self.vrs_name[0])
        self.confVrRoute(self.vrs[0]['vr_sess'], self.lan_subnet+"/64", self.tb_params['vxc1-wan1-ip'],
                         self.tb_params['vxc1-wan1-vlan-ip'])
        self.confVrRoute(self.vrs[0]['vr_sess'], self.lan_next+"/64", self.tb_params['vxc1-wan1-ip'],
                         self.tb_params['vxc1-wan1-vlan-ip'])
        self.step.genStep("Restore %s default router." % self.vrs_name[1])
        self.confVrRoute(self.vrs[1]['vr_sess'], '::/0', self.tb_params['vxc1-lan1-ip'],
                         self.tb_params['vxc1-lan1-vlan-ip'])

    def restoreDeployment(self):
        self.step.genStep("Restore appliance deployment.")
        cmds = ["no system router rtr2", "no system router rtr4"] + [x for x in self.sps[0]['init_script'].splitlines() if 'rtr2' in x or 'rtr4' in x]
        for cmd in cmds: self.spsessions[0].execute(cmd)