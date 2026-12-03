import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr_core,
    pytest.mark.networking_userspacerouting,
    pytest.mark.test_user_space_routing_core_ilrm_harden_outbound_tunnel_allow
]
class TestUserSpaceRoutingCoreIlrmHardenOutboundTunnelAllow(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-42217: Enable WAN harden; run outbound tunnel traffic and verify it works fine (it shouldn't get dropped by wan harden).
    author: yizhang
    """

    def init(self):
        self.sps_name = ['c1', 'b1']
        self.tgs_name = ['tgc4', 'tgb4']
        self.wan_ips = [self.tb_params['vxc1-wan0-ip'], self.tb_params['vxb1-bvi0-ip']]
        self.allow_flow = True

    def test_user_space_routing_core_ilrm_harden_outbound_tunnel_allow(self):
        self.systemVxoaUserSpaceRoutingCoreHardenTemp()

    def restore(self):
        self.setWanHarden(0)

    def before(self):
        self.spsessions[0].execute("subnet %s nexthop %s" % (self.tgs[0]['datapath_ip']+'/32', self.tb_params['VR17-G1']))
        self.spsessions[1].execute("subnet %s nexthop %s" % (self.tgs[1]['datapath_ip']+'/32', self.tb_params['VR11-G1']))
