import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr_core,
    pytest.mark.networking_userspacerouting,
    pytest.mark.test_user_space_routing_core_ilrm_harden_pt_wan_to_lan_block
]
class TestUserSpaceRoutingCoreIlrmHardenPtWanToLanBlock(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-42215: Enable WAN harden; run PT wan-to-lan traffic and verify appliance blocks this traffic.
    author: yizhang
    """

    def init(self):
        self.sps_name = ['c1', 'b1']
        self.tgs_name = ['tgb4', 'tgc4']
        self.allow_flow = False

    def test_user_space_routing_core_ilrm_harden_pt_wan_to_lan_block(self):
        self.systemVxoaUserSpaceRoutingCoreHardenTemp()

    def createRoutePolicy(self):
        self.step.genStep("Create a route policy to navigate flow into pass-through.")
        self.spsessions[0].execute("route-map map1 %s match matchstr src_ip:%s/32,dst_ip:%s/32" % (self.priority, self.tgs[1]['datapath_ip'], self.tgs[0]['datapath_ip']))
        self.spsessions[0].execute("route-map map1 %s set pass-through shaped" % self.priority)

    def restore(self):
        self.setWanHarden(0)

    def before(self):
        self.spsessions[0].execute("subnet %s nexthop %s" % (self.tgs[1]['datapath_ip']+'/32', self.tb_params['VR17-G1']))
        self.spsessions[0].execute("subnet %s nexthop %s" % (self.tgs[0]['datapath_ip']+'/32', self.tb_params['VR14-G2']))
        self.spsessions[1].execute("subnet %s nexthop %s" % (self.tgs[0]['datapath_ip']+'/32', self.tb_params['VR11-G1']))
