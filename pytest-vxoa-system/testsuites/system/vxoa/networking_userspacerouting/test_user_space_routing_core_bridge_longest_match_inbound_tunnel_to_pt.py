import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr_core,
    pytest.mark.networking_userspacerouting,
    pytest.mark.test_user_space_routing_core_bridge_longest_match_inbound_tunnel_to_pt
]
class TestUserSpaceRoutingCoreBridgeLongestMatchInboundTunnelToPt(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-43367: Bridge, INBOUND tunnel traffic to PT on either LAN/WAN should follow the longest match.
    author: yizhang
    """

    def init(self):
        self.sps_name = ['b1', 'c1']
        self.tgs_name = ['tgc4']
        self.vrs_name = ['VR8', 'VR11', 'VR17']
        self.destine_host = (lab_credentials.get('ip_1095'))
        self.destine_subnet_24 = (lab_credentials.get('ip_1090') + '/24')
        self.destine_subnet_32 = (lab_credentials.get('ip_1095') + '/32')
        self.metric = 30
        self.wan_ips = [self.tb_params['vxb1-bvi0-ip'], self.tb_params['vxc1-wan0-ip']]

    def test_user_space_routing_core_bridge_longest_match_inbound_tunnel_to_pt(self):
        self.nexthop1 = self.tb_params['VR8-G2']
        self.nexthop2 = self.tb_params['VR11-G1']
        self.before()

        # Set route /32 with nexthop2
        # Verify Flow is forwarded to nexthop2 (WAN side)
        self.addSubnets()
        self.createTunnel()
        time.sleep(10)
        self.sendTraffic()
        self.verifyFlowsViaTcpdump([False, True])
        self.abortTraffic()

        # Set route /32 with nexthop1
        # Verify Flow is forwarded to nexthop1 (LAN side)
        self.modifySubnets()
        self.sendTraffic()
        self.verifyFlowsViaTcpdump([True, False])

    def addSubnets(self):
        self.step.genStep("Configure /32 and /24 routes using same metric but different nexthops.")
        self.spsessions[0].execute("subnet %s nexthop %s metric %s" % (self.destine_subnet_24, self.nexthop1, self.metric))
        self.spsessions[0].execute("subnet %s nexthop %s metric %s" % (self.destine_subnet_32, self.nexthop2, self.metric))

    def modifySubnets(self):
        self.deleteCfgSubnets(self.spsessions[0])
        self.step.genStep("Configure /32 and /24 routes using same metric but different nexthops.")
        self.spsessions[0].execute("subnet %s nexthop %s metric %s" % (self.destine_subnet_24, self.nexthop2, self.metric))
        self.spsessions[0].execute("subnet %s nexthop %s metric %s" % (self.destine_subnet_32, self.nexthop1, self.metric))
        time.sleep(10)

    def sendTraffic(self):
        self.step.genStep("Send ping traffic.")
        self.tgs[0]['tgsess'].execute("ping %s > /dev/null &" % self.destine_host)
        time.sleep(3)

    def verifyFlowsViaTcpdump(self, result):
        self.step.genStep("Verify flow is routed to nexthop of /32 route.")
        self.step.genStep("Run tcpdump on nexthop #1: tcpdump -i eth1 dst %s" %  self.destine_host)
        self.vrs[0]['vr_sess'].execute("nohup /usr/sbin/tcpdump -i eth1 dst %s > /tmp/tcpdump1.log &" % self.destine_host)
        self.step.genStep("Run tcpdump on nexthop #2: tcpdump -i eth1 dst %s" %  self.destine_host)
        self.vrs[1]['vr_sess'].execute("nohup /usr/sbin/tcpdump -i eth0 dst %s > /tmp/tcpdump2.log &" % self.destine_host)

        self.step.genInfo("Sleep 60 seconds.")
        time.sleep(60)
        self.step.genInfo("Abort tcpdump.")
        self.vrs[0]['vr_sess'].execute("killall -9 tcpdump")
        self.vrs[1]['vr_sess'].execute("killall -9 tcpdump")

        output1 = self.vrs[0]['vr_sess'].execute("cat /tmp/tcpdump1.log")
        output2 = self.vrs[1]['vr_sess'].execute("cat /tmp/tcpdump2.log")
        self.step.genInfo("Tcpdump log: %s" % output1)
        self.step.genInfo("Tcpdump log: %s" % output2)
        assert_equal(bool(re.findall(r'IP.*%s' % self.destine_host, output1)), result[0])
        assert_equal(bool(re.findall(r'IP.*%s' % self.destine_host, output2)), result[1])

    def before(self):
        self.configVrRoutes(self.vrs[2]['vr_sess'], self.destine_host+"/32", add=False)
        self.configVrRoutes(self.vrs[2]['vr_sess'], self.destine_host+"/32", self.tb_params['vxc1-lan0-ip'], True)

    def restore(self):
        self.configVrRoutes(self.vrs[2]['vr_sess'], self.destine_host+"/32", add=False)
