import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr_core,
    pytest.mark.networking_userspacerouting,
    pytest.mark.test_user_space_routing_core_bridge_upgrade_from_815_to_817_verify_pt_traffic,
    pytest.mark.skip()
]
class TestUserSpaceRoutingCoreBridgeUpgradeFrom815To817VerifyPtTraffic(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-43344: Bridge, upgrade appliance from <redacted-ip> to <redacted-ip> and ensure PT traffic from lan-to-wan, self-gen, and wan-to-lan works fine.
    author: yizhang
    """

    def init(self):
        self.sps_name = ['b1']
        self.tgs_name = ['tgb4', 'tgb1']
        self.vrs_name = ['VR9', 'VR11', 'VR12', 'VR8']
        self.orig_version = ApMgmGlobals.getApVer()
        self.destine_host1 = (lab_credentials.get('ip_1095'))
        self.destine_host2 = (lab_credentials.get('ip_1096'))
        self.destine_host3 = (lab_credentials.get('ip_1097'))
        self.nexthop1 = self.tb_params['VR9-G2']
        self.nexthop2 = self.tb_params['VR12-G1']
        self.nexthop3 = self.tb_params['VR11-G1']
        self.wanem1_sess = createWanemCliSession(0)
        self.wanem2_sess = createWanemCliSession(1)

    def test_user_space_routing_core_bridge_upgrade_from_815_to_817_verify_pt_traffic(self):
        self.before()
        self.installImage(self.spsessions[0], '8.1.5', fresh_install=True)
        self.installImage(self.spsessions[0], '8.1.7', fresh_install=False)
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.addSubnet(self.destine_host1, self.nexthop1)
        self.addSubnet(self.destine_host2, self.nexthop2)
        self.addSubnet(self.destine_host3, self.nexthop3)
        applianceCliToShell(self.spsessions[0])

        self.step.genStep("Test LAN to WAN traffic, verify flow is routing correctly.")
        self.sendTraffic(self.tgs[0]['tgsess'], self.destine_host1)
        self.verifyFlowsViaTcpdump(self.vrs[0]['vr_sess'], 'eth1', self.destine_host1, True)
        self.abortTraffic()

        self.step.genStep("Test WAN to LAN traffic, verify flow is routing correctly.")
        self.sendTraffic(self.tgs[1]['tgsess'], self.destine_host2)
        self.verifyFlowsViaTcpdump(self.vrs[2]['vr_sess'], 'eth0', self.destine_host2, True)
        self.abortTraffic()

        self.step.genStep("Test self-gen traffic, verify flow is not affected by the route, and goes out via mgmt0.")
        self.sendTraffic(self.spsessions[0], self.destine_host3)
        self.verifyFlowsViaTcpdump(self.spsessions[0], 'mgmt0', self.destine_host3, True)
        self.abortTraffic()

    def before(self):
        self.configVrRoutes(self.vrs[1]['vr_sess'], self.destine_host1+"/32", add=False)
        self.configVrRoutes(self.vrs[1]['vr_sess'], self.destine_host1+"/32", self.tb_params['vxb1-bvi0-ip'], True)
        self.configVrRoutes(self.vrs[3]['vr_sess'], self.destine_host2+"/32", add=False)
        self.configVrRoutes(self.vrs[3]['vr_sess'], self.destine_host2+"/32", self.tb_params['vxb1-bvi0-ip'], True)

    def addSubnet(self, subnet, nexthop):
        self.step.genStep("Add subnet %s nexthop %s." % (subnet, nexthop))
        self.spsessions[0].execute("subnet %s/32 nexthop %s metric 30" % (subnet, nexthop))
        self.verifySubnetUP(subnet, nexthop)

    def sendTraffic(self, sess, host):
        self.step.genStep("Send traffic to %s." % host)
        sess.execute("ping %s > /dev/null &" % host)
        time.sleep(3)

    def abortTraffic(self):
        self.step.genStep("Abort traffic.")
        list(map(lambda x: x.execute("killall -9 ping"), [self.tgs[0]['tgsess'], self.tgs[1]['tgsess'], self.spsessions[0]]))

    def restore(self):
        self.configVrRoutes(self.vrs[1]['vr_sess'], self.destine_host1+"/32", add=False)
        self.configVrRoutes(self.vrs[3]['vr_sess'], self.destine_host2+"/32", add=False)

        if "root]#" in self.spsessions[0].after:
            applianceShellToCli(self.spsessions[0])
        current_version = re.findall(r'[0-9._]+', self.spsessions[0].execute("show version concise"))[0]
        if current_version != self.orig_version:
            self.installImage(self.spsessions[0], self.orig_version, fresh_install=True)
            self.spsessions = [ApplianceSession(x) for x in self.sps]