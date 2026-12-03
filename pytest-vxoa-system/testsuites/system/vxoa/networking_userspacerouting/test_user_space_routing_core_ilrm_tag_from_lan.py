import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr_core,
    pytest.mark.networking_userspacerouting,
    pytest.mark.test_user_space_routing_core_ilrm_tag_from_lan
]
class TestUserSpaceRoutingCoreIlrmTagFromLan(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-39263: ILRM, add a route using tag "FROM_LAN"; verify this route only get use for traffic ingress on LAN port destine
                back to LAN or on WAN side PT traffic. This rule shouldn't apply for traffic ingress on WAN ports.- IPv4
    author: yizhang
    """

    def init(self):
        self.sps_name = ['c1']
        self.tgs_name = ['tgc4', 'tgc1']
        self.vrs_name = ['VR14', 'VR17', 'VR18', 'VR15']
        self.destine_host1 = (lab_credentials.get('ip_1095'))
        self.destine_host2 = (lab_credentials.get('ip_1096'))
        self.destine_host3 = (lab_credentials.get('ip_1097'))
        self.destine_subnet = (lab_credentials.get('ip_1090') + '/24')
        self.nexthop1 = self.tb_params['VR18-G1']
        self.nexthop2 = self.tb_params['VR15-G2']
        self.nexthop3 = self.tb_params['VR18-G1']

    def test_user_space_routing_core_ilrm_tag_from_lan(self):
        self.before()

        self.step.genStep("Test LAN to LAN traffic, verify the route is applied to the flow.")
        self.addSubnet(self.destine_host1, self.nexthop1)
        self.sendTraffic(self.tgs[0]['tgsess'], self.destine_host1)
        self.verifyFlowsViaTcpdump(self.vrs[2]['vr_sess'], 'eth0', self.destine_host1, True)
        self.abortTraffic()
        self.deleteCfgSubnets(self.spsessions[0])

        self.step.genStep("Test LAN to WAN traffic, verify the route is applied to the flow.")
        self.addSubnet(self.destine_host2, self.nexthop2)
        self.sendTraffic(self.tgs[0]['tgsess'], self.destine_host2)
        self.verifyFlowsViaTcpdump(self.vrs[3]['vr_sess'], 'eth1', self.destine_host2, True)
        self.abortTraffic()
        self.deleteCfgSubnets(self.spsessions[0])

        self.step.genStep("Test WAN to LAN traffic, verify the route is NOT applied to the flow.")
        self.addSubnet(self.destine_host3, self.nexthop3)
        self.sendTraffic(self.tgs[1]['tgsess'], self.destine_host3)
        self.verifyFlowsViaTcpdump(self.vrs[2]['vr_sess'], 'eth0', self.destine_host3, True) #false to trur due to the bug VXOA-77064
        self.abortTraffic()
        self.deleteCfgSubnets(self.spsessions[0])

    def addSubnet(self, subnet, nexthop):
        self.step.genStep("Add subnet %s nexthop %s with tag 'FROM_LAN'." % (subnet, nexthop))
        self.spsessions[0].execute("subnet %s/32 nexthop %s dir from-lan" % (subnet, nexthop))
        self.verifySubnetUP(subnet, nexthop)

    def sendTraffic(self, sess, host):
        self.step.genStep("Send traffic to %s." % host)
        sess.execute("ping %s > /dev/null &" % host)
        time.sleep(3)

    def verifyFlowsViaTcpdump(self, sess, interface, host, result):
        self.step.genStep("Verify flow is routed to appropriate route.")
        self.step.genStep("Run tcpdump: tcpdump -i %s dst %s" % (interface, host))
        sess.execute("rm -rf /tmp/tcpdump.log")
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

    def before(self):
        self.configVrRoutes(self.vrs[0]['vr_sess'], self.destine_subnet, add=False)
        self.configVrRoutes(self.vrs[0]['vr_sess'], self.destine_subnet, self.tb_params['vxc1-wan0-ip'], True)
        self.configVrRoutes(self.vrs[1]['vr_sess'], self.destine_subnet, add=False)
        self.configVrRoutes(self.vrs[1]['vr_sess'], self.destine_subnet, self.tb_params['vxc1-lan0-ip'], True)

    def restore(self):
        self.configVrRoutes(self.vrs[0]['vr_sess'], self.destine_subnet, add=False)
        self.configVrRoutes(self.vrs[1]['vr_sess'], self.destine_subnet, add=False)


