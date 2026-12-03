import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr_core,
    pytest.mark.networking_userspacerouting,
    pytest.mark.test_user_space_routing_core_bridge_tunnel_keepalive_not_routing
]
class TestUserSpaceRoutingCoreBridgeTunnelKeepaliveNotRouting(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-43385: Tunnel keepalive packets shouldn't go out using routing rules.
    author: yizhang
    """

    def init(self):
        self.sps_name = ['b1', 'c1']
        self.wan_ips = [self.tb_params['vxb1-bvi0-ip'], self.tb_params['vxc1-wan0-ip']]
        self.vrs_name = ['VR8', 'VR9']
        self.metric = 30
        self.destine_host = self.tb_params['vxc1-wan0-ip']

    def test_user_space_routing_core_bridge_tunnel_keepalive_not_routing(self):
        self.createTunnel()
        self.addSubnets(self.destine_host, self.tb_params['VR9-G2'])
        self.verifyFlowsViaTcpdump([True, False])

    def addSubnets(self, subnet, nexthop):
        self.step.genStep("Add subnet %s nexthop %s." % (subnet, nexthop))
        self.spsessions[0].execute("subnet %s/32 nexthop %s metric %s" % (subnet, nexthop, self.metric))
        self.verifySubnetUP(subnet, nexthop)

    def verifyFlowsViaTcpdump(self, result):
        self.step.genStep("Run tcpdump on nexthop #1: tcpdump -i eth1 dst %s" %  self.destine_host)
        self.vrs[0]['vr_sess'].execute("nohup /usr/sbin/tcpdump -i eth1 dst %s > /tmp/tcpdump1.log &" % self.destine_host)
        self.step.genStep("Run tcpdump on nexthop #2: tcpdump -i eth1 dst %s" %  self.destine_host)
        self.vrs[1]['vr_sess'].execute("nohup /usr/sbin/tcpdump -i eth1 dst %s > /tmp/tcpdump2.log &" % self.destine_host)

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


