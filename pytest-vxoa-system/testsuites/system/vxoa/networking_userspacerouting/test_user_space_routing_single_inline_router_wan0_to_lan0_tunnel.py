import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr,
    pytest.mark.networking_userspacerouting_common,
    pytest.mark.test_user_space_routing_single_inline_router_wan0_to_lan0_tunnel
]
class TestUserSpaceRoutingSingleInlineRouterWan0ToLan0Tunnel(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-31822: USR-TC-1983: Single Inline Router Mode - WAN0 to LAN0 - Tunnel
    author: yizhang
    """

    def init(self):
        self.sps_name = ['vxc1', 'vxa1']
        self.tgs_name = ['tga2', 'tgc4']
        self.wan_nh = self.tb_params['VR14-G2']
        self.lan_nh = self.tb_params['VR17-G1']
        self.wan_ips = [self.tb_params['vxc1-wan0-ip'], self.tb_params['vxa1-lan0-ip']]
        self.def_lan_routing = 'nexthop_%s_lan0' % self.lan_nh

    def test_UserSpaceRoutingSingleInlineRouterWan0ToLan0Tunnel(self):
        self.systemVxoaUserSpaceRoutingTunnelTemp()

    def changeDeployment(self):
        self.step.genStep("Change appliance to single inline router mode.")
        self.spsessions[0].execute('no system router rtr2')
        self.spsessions[0].execute('no system router rtr4')
        output = self.spsessions[0].execute('show system')
        assert_true('lan1' not in output)
        assert_true('wan1' not in output)

    def addSubnets(self):
        self.step.genStep("Add subnets.")
        self.spsessions[0].execute("subnet %s/32 nexthop %s dir from-wan" % (self.tgs[1]['datapath_ip'], self.lan_nh)) #LAN side route
        self.spsessions[0].execute("subnet %s/32 nexthop %s dir from-lan" % (self.tgs[0]['datapath_ip'], self.wan_nh)) #WAN side route

    def createRoutePolicy(self):
        self.step.genStep("Create a route policy and set Destination with the user added tunnel.")
        self.spsessions[0].execute("route-map map1 %s match matchstr src_ip:%s/32,dst_ip:%s/32" % (self.priority, self.tgs[1]['datapath_ip'], self.tgs[0]['datapath_ip']))
        self.spsessions[0].execute("route-map map1 %s set tunnel %s if-down pass-through" % (self.priority, self.cus_tunnel))

    def restoreDeployment(self):
        self.step.genStep("Restore appliance deployment.")
        cmds = [x for x in self.sps[0]['init_script'].splitlines() if 'rtr2' in x or 'rtr4' in x]
        for cmd in cmds: self.spsessions[0].execute(cmd)
