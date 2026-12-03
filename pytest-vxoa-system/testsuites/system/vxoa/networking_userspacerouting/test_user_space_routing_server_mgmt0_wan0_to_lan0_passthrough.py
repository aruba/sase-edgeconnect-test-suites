import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr,
    pytest.mark.networking_userspacerouting_mini,
    pytest.mark.test_user_space_routing_server_mgmt0_wan0_to_lan0_passthrough
]
class TestUserSpaceRoutingServerMgmt0Wan0ToLan0Passthrough(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-31247: USR-TC-643: Server Mode - Mgmt0, Passthrough WAN0 to LAN0
    author: yizhang
    """

    def init(self):
        self.sps_name = ['vxd1']
        self.tgs_name = ['tga2', 'tgd1']
        self.wan_nh = self.tb_params['VR7-eth1']
        self.lan_nh = None
        self.wan_ips = [self.tb_params['vxd1-mgmt0-ip']]
        self.def_tunnel = 'nexthop_%s_mgmt0' % self.wan_nh
        self.cus_tunnel = 'pt_tunnel_%s_%s' % (self.sps_name[0], self.wan_ips[0])
        self.def_wan_routing = '%s (%s)' % (self.pass_through, self.def_tunnel)
        self.cus_wan_routing = '%s (%s)' % (self.cus_tunnel, self.def_tunnel)
        self.def_lan_routing = ''

    def test_user_space_routing_server_mgmt0_wan0_to_lan0_passthrough(self):
        self.systemVxoaUserSpaceRoutingPassthroughTemp()

    def createRoutePolicy(self):
        self.step.genStep("Create a route policy and set Destination with the user added tunnel.")
        self.spsessions[0].execute("route-map map1 %s match matchstr src_ip:%s/32,dst_ip:%s/32" % (self.priority, self.tgs[1]['datapath_ip'], self.tgs[0]['datapath_ip']))
        self.spsessions[0].execute("route-map map1 %s set tunnel %s if-down pass-through" % (self.priority, self.cus_tunnel))
