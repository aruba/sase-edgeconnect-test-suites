import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr_core,
    pytest.mark.networking_userspacerouting,
    pytest.mark.test_user_space_routing_core_bridge_tag_from_wan
]
class TestUserSpaceRoutingCoreBridgeTagFromWan(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-43340: Bridge, add a route using tag "FROM_WAN"; verify this route only get use for traffic ingress on WAN ports;
                it shoudn't work for traffic ingress on LAN ports. - IPv4
    author: yizhang
    """

    def init(self):
        self.sps_name = ['b1']
        self.tgs_name = ['tgb1', 'tgb4']
        self.vrs_name = ['VR8', 'VR12', 'VR11']
        self.destine_host1 = (lab_credentials.get('ip_1095'))
        self.destine_host2 = (lab_credentials.get('ip_1096'))
        self.destine_subnet = (lab_credentials.get('ip_1090') + '/24')
        self.nexthop = self.tb_params['VR12-G1']

    def test_user_space_routing_core_bridge_tag_from_wan(self):
        self.before()
        self.addSubnet(self.destine_subnet, self.nexthop)

        self.step.genStep("Test WAN to LAN traffic, verify the route is applied to the flow.")
        self.sendTraffic(self.tgs[0]['tgsess'], self.destine_host1)
        self.verifyFlowsViaTcpdump(self.vrs[1]['vr_sess'], 'eth0', self.destine_host1, True)
        self.abortTraffic()
        self.configVrRoutes(self.vrs[0]['vr_sess'], self.destine_subnet, add=False)

        self.step.genStep("Test LAN to LAN traffic, verify the route is NOT applied to the flow.")
        self.sendTraffic(self.tgs[1]['tgsess'], self.destine_host2)
        self.verifyFlowsViaTcpdump(self.vrs[1]['vr_sess'], 'eth0', self.destine_host2, False)
        self.abortTraffic()

    def before(self):
        self.configVrRoutes(self.vrs[0]['vr_sess'], self.destine_subnet, add=False)
        self.configVrRoutes(self.vrs[0]['vr_sess'], self.destine_subnet, self.tb_params['vxb1-bvi0-ip'], True)
        self.configVrRoutes(self.vrs[2]['vr_sess'], self.destine_subnet, add=False)
        self.configVrRoutes(self.vrs[2]['vr_sess'], self.destine_subnet, self.tb_params['vxb1-bvi0-ip'], True)

    def addSubnet(self, subnet, nexthop):
        self.step.genStep("Add subnet %s nexthop %s with tag 'FROM_WAN'." % (subnet, nexthop))
        self.spsessions[0].execute("subnet %s nexthop %s dir from-wan" % (subnet, nexthop))
        self.verifySubnetUP(subnet, nexthop)

    def sendTraffic(self, sess, host):
        self.step.genStep("Send traffic to %s." % host)
        sess.execute("ping %s > /dev/null &" % host)
        time.sleep(3)

    def verifyFlowsViaTcpdump(self, sess, interface, host, result):
        self.step.genStep("Verify flow is routed to appropriate route.")
        self.step.genStep("Run tcpdump: tcpdump -i %s dst %s" % (interface, host))
        sess.execute("nohup /usr/sbin/tcpdump -i %s dst %s > /tmp/tcpdump.log &" % (interface, host))

        self.step.genInfo("Sleep 60 seconds.")
        time.sleep(60)
        self.step.genInfo("Abort tcpdump.")
        sess.execute("killall -9 tcpdump")

        output = sess.execute("cat /tmp/tcpdump.log")
        self.step.genInfo("Tcpdump log: %s" % output)
        assert_equal(bool(re.findall(r'IP.*%s' % host, output)), result)

    def abortTraffic(self):
        self.step.genStep("Abort traffic.")
        list(map(lambda x: x.execute("killall -9 ping"), [self.tgs[0]['tgsess'], self.tgs[1]['tgsess']]))

    def restore(self):
        self.configVrRoutes(self.vrs[0]['vr_sess'], self.destine_subnet, add=False)
        self.configVrRoutes(self.vrs[2]['vr_sess'], self.destine_subnet, add=False)
