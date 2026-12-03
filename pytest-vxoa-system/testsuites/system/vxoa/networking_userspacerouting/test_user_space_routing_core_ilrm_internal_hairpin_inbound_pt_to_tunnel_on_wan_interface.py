import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr_core,
    pytest.mark.networking_userspacerouting,
    pytest.mark.test_user_space_routing_core_ilrm_internal_hairpin_inbound_pt_to_tunnel_on_wan_interface
]
class TestUserSpaceRoutingCoreIlrmInternalHairpinInboundPtToTunnelOnWanInterface(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-43424: ILRM, verify internal hairpin with INBOUND PT traffic on WAN side to tunnel on WAN side.
    author: yizhang
    """

    def init(self):
        self.sps_name = ['b1', 'c1']
        self.tgs_name = ['tgb4', 'tgc1']
        self.vrs_name = ['VR14', 'VR8']
        self.tcpdump_ip = (lab_credentials.get('ip_1095'))
        self.tcpdump_intf = 'eth1'
        self.nexthop = self.tb_params['VR8-G2']
        self.wan_ips = [self.tb_params['vxb1-bvi1-ip'], self.tb_params['vxc1-wan1-ip']]

    def test_user_space_routing_core_ilrm_internal_hairpin_inbound_pt_to_tunnel_on_wan_interface(self):
        self.tcpdump_sess = self.vrs[1]['vr_sess']
        self.systemVxoaUserSpaceRoutingCoreInboundTunnelToPtOnWanInterface()

    def addSubnets(self):
        self.step.genStep("Add subnet %s nexthop %s." % (self.tcpdump_ip, self.nexthop))
        self.spsessions[0].execute("subnet %s/32 nexthop %s metric 30" % (self.tcpdump_ip, self.nexthop))
        self.verifySubnetUP(self.tcpdump_ip, self.nexthop)

    def sendTraffic(self):
        self.step.genStep("Send traffic to %s." % self.tcpdump_ip)
        self.tgs[1]['tgsess'].execute("ping %s > /dev/null &" % self.tcpdump_ip)
        time.sleep(3)

    def abortTraffic(self):
        self.step.genStep("Abort traffic.")
        self.tgs[1]['tgsess'].execute("killall -9 ping")

    def before(self):
        self.configVrRoutes(self.vrs[0]['vr_sess'], self.tcpdump_ip+'/32', add=False)
        self.configVrRoutes(self.vrs[0]['vr_sess'], self.tcpdump_ip+'/32', self.tb_params['vxc1-wan0-ip'], True)

    def restore(self):
        self.configVrRoutes(self.vrs[0]['vr_sess'], self.tcpdump_ip+'/32', add=False)
