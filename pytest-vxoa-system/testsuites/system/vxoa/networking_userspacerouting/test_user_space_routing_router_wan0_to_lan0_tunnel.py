import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr,
    pytest.mark.networking_userspacerouting_mini,
    pytest.mark.test_user_space_routing_router_wan0_to_lan0_tunnel
]
class TestUserSpaceRoutingRouterWan0ToLan0Tunnel(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-31251: USR-TC-666: Router Mode - WAN0, Tunnel LAN0 to WAN0
    author: yizhang
    """

    def init(self):
        self.sps_name = ['vxa1', 'vxd1']
        self.tgs_name = ['tgd1', 'tga1']
        self.wan_nh = self.tb_params['VR1-G2']
        self.lan_nh = None
        self.wan_ips = [self.tb_params['vxa1-wan0-ip'], self.tb_params['vxd1-mgmt0-ip']]
        self.def_lan_routing = 'nexthop_%s_wan0' % self.wan_nh

    def test_user_space_routing_router_wan0_to_lan0_tunnel(self):
        self.systemVxoaUserSpaceRoutingTunnelTemp()

    def changeDeployment(self):
        self.step.genStep("Change to single router mode.")
        self.spsessions[0].execute('no system router rtr2')
        self.spsessions[0].execute('no system router rtr3')
        self.spsessions[0].execute('no system router rtr4')
        output = self.spsessions[0].execute('show system')
        assert_true('lan0' not in output)
        assert_true('lan1' not in output)
        assert_true('wan1' not in output)

    def restoreDeployment(self):
        self.step.genStep("Restore appliance deployment.")
        cmds = [x for x in self.sps[0]['init_script'].splitlines() if 'rtr2' in x or 'rtr3' in x or 'rtr4' in x]
        for cmd in cmds: self.spsessions[0].execute(cmd)

    def createRoutePolicy(self):
        self.step.genStep("Create a route policy and set Destination with the user added tunnel.")
        self.spsessions[0].execute("route-map map1 %s match matchstr src_ip:%s/32,dst_ip:%s/32" % (self.priority, self.tgs[1]['datapath_ip'], self.tgs[0]['datapath_ip']))
        self.spsessions[0].execute("route-map map1 %s set tunnel %s if-down pass-through" % (self.priority, self.cus_tunnel))

