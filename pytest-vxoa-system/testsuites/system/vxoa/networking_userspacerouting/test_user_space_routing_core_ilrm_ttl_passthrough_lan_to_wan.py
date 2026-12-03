import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr_core,
    pytest.mark.networking_userspacerouting,
    pytest.mark.test_user_space_routing_core_ilrm_ttl_passthrough_lan_to_wan
]
class TestUserSpaceRoutingCoreIlrmTtlPassthroughLanToWan(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-39255: ILRM, route PT traffic from LAN to WAN and verify TTL decrement by 1.
    author: yizhang
    """

    def init(self):
        self.sps_name = ['c1']
        self.tgs_name = ['tgc4', 'tgc1']
        self.vrs_name = ['VR14', 'VR17']
        self.ttl = random.randint(5, 100)
        self.ttl_decrement = 2

    def test_user_space_routing_core_ilrm_ttl_passthrough_lan_to_wan(self):
        self.systemVxoaUserSpaceRoutingCoreTtlTemp()

    def setParamsForTcpdump(self):
        self.tcpdump_ip = self.tgs[1]['datapath_ip']
        self.tcpdump_sess = self.vrs[0]['vr_sess']
        self.tcpdump_intf = 'eth1'

    def createRoutePolicy(self):
        self.step.genStep("Create a route policy to navigate flow into pass-through.")
        self.spsessions[0].execute("route-map map1 %s match matchstr src_ip:%s/32,dst_ip:%s/32" % (self.priority, self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']))
        self.spsessions[0].execute("route-map map1 %s set pass-through shaped" % self.priority)

    def before(self):
        self.configVrRoutes(self.vrs[0]['vr_sess'], self.tgs[0]['datapath_ip']+'/32', add=False)
        self.configVrRoutes(self.vrs[0]['vr_sess'], self.tgs[0]['datapath_ip']+'/32', self.tb_params['vxc1-wan0-ip'], True)
        self.configVrRoutes(self.vrs[1]['vr_sess'], self.tgs[1]['datapath_ip']+'/32', add=False)
        self.configVrRoutes(self.vrs[1]['vr_sess'], self.tgs[1]['datapath_ip']+'/32', self.tb_params['vxc1-lan0-ip'], True)

    def restore(self):
        self.configVrRoutes(self.vrs[0]['vr_sess'], self.tgs[0]['datapath_ip']+'/32', add=False)
        self.configVrRoutes(self.vrs[1]['vr_sess'], self.tgs[1]['datapath_ip']+'/32', add=False)