import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import UpgradeAppliance
import appliancehelper

pytestmark = [
    pytest.mark.systemtest_vxoa_tcpmss,
    pytest.mark.networking_tcpmss_common,
    pytest.mark.test_Tcpmss_Verify_appliance_to_portal_communication_with_tcpmss_clamping,
    pytest.mark.skip()
]
class test_TcpmssVerifyApplianceToPortalCommunicationWithTcpmss(FlowsHelpers, TestCase):
    """
    VXOA-32004:Verify appliance to portal communication with TCP MSS clamping.
    author: wwei
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']

        self.spa_wan0 = self.tb_para['SP1_APPIP']
        self.spb_wan0 = self.tb_para['SP2_APPIP']
        self.tgs = createAllTgInfos()
        self.tga = self.tgs[0]  # Traffic Generator A
        self.tgb = self.tgs[1]  # Traffic Generator B
        self.set_mss1 = "1000"
        self.set_mss2 = "800"
        self.set_default="9000"
        self.beyond817 = compareApplianceVersion(self.spsessions[0], "8.1.7")
        self.beyond8200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0367')))

        if not self.beyond817:
            self.step.genInfo(
                "Appliance current version does not support TCP MSS test cases, expected 8.1.7 and higher version")
            return
        self.system_mod = getSystemInfo(self.spsessions[0])['System Mode']
        if self.system_mod == "bridge":
            if self.beyond8200:
                self.interface = "lan0"
                self.interface1 = "lan1"
            else:
                self.interface = "bvi0"
                self.interface1 = "bvi1"

        else:
            self.interface = "wan0"
            self.interface1 = "wan1"

    def test_Tcpmss_Verify_appliance_to_portal_communication_with_tcpmss_clamping(self):
        self.spsessions[0].execute("system max-tcp-mss %s" % self.set_mss1)

        self.step.genStep("set primaryIp to null")
        data={'primaryIp':"",'primaryPort':'443','helpEnabled':False}
        appliancePost('spPortal/config',data)
        applianceCliToShell(self.spsessions[0])
        self.spsessions[0].execute("tcpdump -nn -i %s > /tmp/p1.pcap &" % self.interface)

        self.step.genStep("Start traffic")
        sendTrafficsOnPortsByTcpPerf(self.tgb, self.tga, [self.drive_data['port'][0]])
        time.sleep(30)

        self.step.genStep("Set primaryIp")
        data={'primaryIp':"portal.example.com",'primaryPort':'443','helpEnabled':False}
        appliancePost('spPortal/config',data)
        time.sleep(30)

        abortSendTrafficsByTcpPerf(self.tgb, self.tga)

        output = self.spsessions[0].execute("cat /tmp/p1.pcap | grep ') ack' | grep '443:'| grep -v 'sackOK'")
        assert_false(len(output) == 0)
        self.spsessions[0].execute("killall tcpdump")
        applianceShellToCli(self.spsessions[0])
        act_mss = re.findall(r'%s.*.%s:.*\((\d+)\)' % (self.spa_wan0, '443'), output)
        self.step.genInfo("TGA IP: %s, act_mss: %s" % (self.spa_wan0, act_mss))
        assert_false(len(act_mss) == 0)
        assert_true(int(act_mss[0]) <= int(self.set_mss2))

    def tearDown(self):
        try:
            self.step.genStep("Restore changes.")

            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
