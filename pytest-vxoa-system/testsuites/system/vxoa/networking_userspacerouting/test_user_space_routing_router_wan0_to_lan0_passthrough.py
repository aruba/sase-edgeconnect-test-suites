import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr,
    pytest.mark.networking_userspacerouting_mini,
    pytest.mark.test_user_space_routing_router_wan0_to_lan0_passthrough
]
class TestUserSpaceRoutingRouterWan0ToLan0Passthrough(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-31250: USR-TC-663: Router Mode - WAN0, Passthrough WAN0 to LAN0
    author: yizhang
    """

    def init(self):
        self.sps_name = ['vxa1']
        self.tgs_name = ['tgd1', 'tga1']
        self.wan_nh = self.tb_params['VR1-G2']
        self.lan_nh = None
        self.wan_ips = [self.tb_params['vxa1-wan0-ip']]
        self.def_tunnel = 'nexthop_%s_wan0' % self.wan_nh
        self.cus_tunnel = 'pt_tunnel_%s_%s' % (self.sps_name[0], self.wan_ips[0])
        self.def_wan_routing = '%s (%s)' % (self.pass_through, self.def_tunnel)
        self.cus_wan_routing = '%s (%s)' % (self.cus_tunnel, self.def_tunnel)
        self.def_lan_routing = ''

    def test_user_space_routing_router_wan0_to_lan0_passthrough(self):
        self.systemVxoaUserSpaceRoutingPassthroughTemp()

    def changeDeployment(self):
        self.step.genStep("Change appliance to single router mode.")
        self.spsessions[0].execute('no system router rtr2')
        self.spsessions[0].execute('no system router rtr3')
        self.spsessions[0].execute('no system router rtr4')
        output = self.spsessions[0].execute('show system')
        assert_true('lan0' not in output)
        assert_true('wan1' not in output)
        assert_true('lan1' not in output)

    def restoreDeployment(self):
        self.step.genStep("Restore appliance deployment.")
        cmds = [x for x in self.sps[0]['init_script'].splitlines() if 'rtr2' in x or 'rtr3' in x or 'rtr4' in x]
        for cmd in cmds: self.spsessions[0].execute(cmd)
        self.spsessions[0].execute('wr mem')
        self.spsessions[0].execute('reboot')
        time.sleep(180)
        self.spsessions[0] = ApplianceSession(self.sps[0])

    def createRoutePolicy(self):
        self.step.genStep("Create a route policy and set Destination with the user added tunnel.")
        self.spsessions[0].execute("route-map map1 %s match matchstr src_ip:%s/32,dst_ip:%s/32" % (self.priority, self.tgs[1]['datapath_ip'], self.tgs[0]['datapath_ip']))
        self.spsessions[0].execute("route-map map1 %s set tunnel %s if-down pass-through" % (self.priority, self.cus_tunnel))
