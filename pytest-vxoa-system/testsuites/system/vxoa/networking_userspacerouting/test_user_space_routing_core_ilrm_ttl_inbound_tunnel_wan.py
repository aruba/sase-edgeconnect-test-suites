import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr_core,
    pytest.mark.networking_userspacerouting,
    pytest.mark.test_user_space_routing_core_ilrm_ttl_inbound_tunnel_wan
]
class TestUserSpaceRoutingCoreIlrmTtlInboundTunnelWan(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-39259: ILRM, route INBOUND tunnel traffic on WAN side & verify TTL decrement by 1.
    author: yizhang
    """

    def init(self):
        self.sps_name = ['c1', 'b1']
        self.tgs_name = ['tgb4', 'tgc4']
        self.ttl = random.randint(5, 100)
        self.ttl_decrement = 3
        self.wan_ips = [self.tb_params['vxc1-wan0-ip'], self.tb_params['vxb1-bvi0-ip']]

    def test_user_space_routing_core_ilrm_ttl_inbound_tunnel_wan(self):
        self.systemVxoaUserSpaceRoutingCoreTtlTemp()

    def createRoutePolicy(self):
        self.step.genStep("Create a route policy and set Destination with the user added tunnel.")
        self.spsessions[0].execute("route-map map1 %s match matchstr src_ip:%s/32,dst_ip:%s/32" % (self.priority, self.tgs[1]['datapath_ip'], self.tgs[0]['datapath_ip']))
        self.spsessions[0].execute("route-map map1 %s set tunnel %s if-down pass-through" % (self.priority, self.cus_tunnel))

    def setParamsForTcpdump(self):
        self.tcpdump_ip = self.tgs[1]['datapath_ip']
        applianceCliToShell(self.spsessions[0])
        self.tcpdump_sess = self.spsessions[0]
        self.tcpdump_intf = 'wan0'
        self.tcpdump_result = False

    def after(self):
        applianceShellToCli(self.spsessions[0])

    def before(self):
        self.step.genStep("Add subnet %s nexthop %s." % (self.tgs[1]['datapath_ip'], self.tb_params['VR17-G1']))
        self.spsessions[0].execute("subnet %s/32 nexthop %s" % (self.tgs[1]['datapath_ip'], self.tb_params['VR17-G1']))
        self.verifySubnetUP(self.tgs[1]['datapath_ip'], self.tb_params['VR17-G1'])