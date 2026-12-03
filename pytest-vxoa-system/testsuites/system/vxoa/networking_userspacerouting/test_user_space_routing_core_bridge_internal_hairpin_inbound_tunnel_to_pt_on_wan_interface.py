import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr_core,
    pytest.mark.networking_userspacerouting,
    pytest.mark.test_user_space_routing_core_bridge_internal_hairpin_inbound_tunnel_to_pt_on_wan_interface
]
class TestUserSpaceRoutingCoreBridgeInternalHairpinInboundTunnelToPtOnWanInterface(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-43803: Bridge, verify internal hairpin with INBOUND tunnel traffic (internal traffic) to PT on WAN interface.
    author: yizhang
    """

    def init(self):
        self.sps_name = ['b1', 'c1']
        self.tgs_name = ['tgc4']
        self.vrs_name = ['VR8', 'VR17']
        self.tcpdump_ip = (lab_credentials.get('ip_1095'))
        self.tcpdump_intf = 'eth1'
        self.nexthop = self.tb_params['VR8-G2']
        self.wan_ips = [self.tb_params['vxb1-bvi0-ip'], self.tb_params['vxc1-wan0-ip']]

    def test_user_space_routing_core_bridge_internal_hairpin_inbound_tunnel_to_pt_on_wan_interface(self):
        self.tcpdump_sess = self.vrs[0]['vr_sess']
        self.systemVxoaUserSpaceRoutingCoreInboundTunnelToPtOnWanInterface()

    def addSubnets(self):
        self.step.genStep("Add subnet %s nexthop %s." % (self.tcpdump_ip, self.nexthop))
        self.spsessions[0].execute("subnet %s/32 nexthop %s metric 30" % (self.tcpdump_ip, self.nexthop))
        self.verifySubnetUP(self.tcpdump_ip, self.nexthop)

    def sendTraffic(self):
        self.step.genStep("Send traffic to %s." % self.tcpdump_ip)
        self.tgs[0]['tgsess'].execute("ping %s > /dev/null &" % self.tcpdump_ip)
        time.sleep(3)

    def abortTraffic(self):
        self.step.genStep("Abort traffic.")
        pingAbort(self.tgs[0])

    def before(self):
        self.configVrRoutes(self.vrs[1]['vr_sess'], self.tcpdump_ip+"/32", add=False)
        self.configVrRoutes(self.vrs[1]['vr_sess'], self.tcpdump_ip+"/32", self.tb_params['vxc1-lan0-ip'], True)

    def restore(self):
        self.configVrRoutes(self.vrs[1]['vr_sess'], self.tcpdump_ip+"/32", add=False)
