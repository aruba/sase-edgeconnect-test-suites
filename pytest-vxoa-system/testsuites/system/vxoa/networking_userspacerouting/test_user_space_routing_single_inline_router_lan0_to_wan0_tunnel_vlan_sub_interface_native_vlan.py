import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr,
    pytest.mark.networking_userspacerouting_common,
    pytest.mark.test_user_space_routing_single_inline_router_lan0_to_wan0_tunnel_vlan_sub_interface_native_vlan
]
class TestUserSpaceRoutingSingleInlineRouterLan0ToWan0TunnelVlanSubInterfaceNativeVlan(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-31917: USR-TC-1965 Single Inline Router Mode - LAN0 to WAN0 Tunnel - VLAN, Sub Interface and Native VLAN
    author: yizhang
    """

    def init(self):
        self.sps_name = ['vxc1', 'vxa1']
        self.tgs_name = ['tgc4', 'tga1']
        self.wan_nh = self.tb_params['VR14-G2']
        self.lan_nh = self.tb_params['VR17-G1']
        self.wan_sub = "%s11" % re.findall(r'.*\.', self.tb_params['vxc1-wan0-ip'])[0]
        self.lan_sub = "%s11" % re.findall(r'.*\.', self.tb_params['vxc1-lan0-ip'])[0]
        self.wan_ips = [self.tb_params['vxc1-wan0-ip'], self.tb_params['vxa1-wan0-ip']]
        self.def_lan_routing = 'nexthop_%s_lan0' % self.lan_nh

    def test_UserSpaceRoutingSingleInlineRouterLan0ToWan0TunnelVlanSubInterfaceNativeVlan(self):
        self.systemVxoaUserSpaceRoutingTunnelTemp()

    def changeDeployment(self):
        self.step.genStep("Change appliance to single inline router mode. Create sub interfaces, vlans to lan0 and wan0")
        self.spsessions[0].execute('no system router rtr2')
        self.spsessions[0].execute('no system router rtr4')
        self.spsessions[0].execute('system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan 0' % self.lan_sub)
        self.spsessions[0].execute('system router rtr3 ip %s /24 nexthop %s vlan 0' % (self.wan_sub, self.wan_nh))
        self.spsessions[0].execute('system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan %s' % (self.tb_params['vxc1-lan0-vlan-ip'], self.tb_params['vxc1-lan0-vlan-id']))
        self.spsessions[0].execute('system router rtr3 ip %s /24 nexthop %s vlan %s' % (self.tb_params['vxc1-wan0-vlan-ip'], self.tb_params['VR14-G2-VLAN-IP'], self.tb_params['vxc1-wan0-vlan-id']))
        output = self.spsessions[0].execute('show system')
        assert_true('lan1' not in output)
        assert_true('wan1' not in output)

    def addSubnets(self):
        self.step.genStep("Add subnets.")
        self.spsessions[0].execute("subnet %s/32 nexthop %s dir from-wan" % (self.tgs[0]['datapath_ip'], self.lan_nh)) #LAN side route
        self.spsessions[0].execute("subnet %s/32 nexthop %s dir from-lan" % (self.tgs[1]['datapath_ip'], self.wan_nh)) #WAN side route

    def restoreDeployment(self):
        self.step.genStep("Restore appliance deployment.")
        cmds = ["no system router rtr1", "no system router rtr3"] + [x for x in self.sps[0]['init_script'].splitlines() if 'rtr' in x]
        for cmd in cmds: self.spsessions[0].execute(cmd)
