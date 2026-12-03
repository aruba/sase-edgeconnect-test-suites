import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import UpgradeAppliance
import appliancehelper

pytestmark = [
    pytest.mark.systemtest_vxoa_tcpmss,
    pytest.mark.networking_tcpmss_mini,
    pytest.mark.test_Tcpmss_Verify_appliance_to_orchestrator_communication_with_tcpmss_clamping
]
class TestTcpmssVerifyApplianceToOrchestratorWithTcpmssClamping(FlowsHelpers, TestCase):
    """
    VXOA-32001:Verify appliance to orchestrator communication with TCP MSS clamping
    author: wwei
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.beyond817 = compareApplianceVersion(self.spsessions[0], "8.1.7")
        self.beyond8200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0367')))
        self.beyond8300 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0369')))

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
        self.tgs = createAllTgInfos()
        self.tga = self.tgs[0]  # Traffic Generator A
        self.tgb = self.tgs[1]  # Traffic Generator B
        self.set_mss1 = "1000"
        self.set_mss2 = "800"
        self.set_default = "9000"

    def test_Tcpmss_Verify_appliance_to_orchestrator_communication_with_tcpmss_clamping(self):
        if not self.beyond817:
            self.step.genInfo(
                "Appliance current version does not support TCP MSS test cases, expected 8.1.7 and higher version")
            return
        self.spsessions[0].execute("system max-tcp-mss %s" % self.set_mss1)
        data={}
        applianceData=getGmsRestSession('appliance')
        spa_hostname=applianceData[0]['hostName']
        spb_hostname=applianceData[1]['hostName']
        if re.findall(r'.+A',spb_hostname):
            data={"nePks":[applianceData[1]["id"]]}
        else:
            data = {"nePks":[applianceData[0]["id"]]}
        postGmsRestSession('applianceResync',data)
        applianceCliToShell(self.spsessions[0])
        self.spsessions[0].execute("killall tcpdump")
        self.spsessions[0].execute("tcpdump -nn -i %s -c 100 port %s > /tmp/p1.pcap &" % (self.interface, self.drive_data['port'][0]))

        self.step.genStep("Start traffic")
        sendTrafficsOnPortsByTcpPerf(self.tgb, self.tga, duration=60, ports=[self.drive_data['port'][0]], endByte=500000000)
        self.step.genInfo('waiting for sleep: 60s.')
        time.sleep(60)
        self.spsessions[0].execute("killall tcpdump")
        abortSendTrafficsByTcpPerf(self.tgb, self.tga)

        if self.beyond8300:
            output = self.spsessions[0].execute("cat /tmp/p1.pcap | grep mss | grep 'ack '")
        else:
            output = self.spsessions[0].execute("cat /tmp/p1.pcap | grep ') ack' | grep -v 'sackOK'")

        applianceShellToCli(self.spsessions[0])
        if self.beyond8300:
            act_mss_values = re.findall(r'%s.*%s.*mss (\d+)' % (self.tgb['datapath_ip'], self.tga['datapath_ip']), output)
            assert_false(len(act_mss_values) == 0)
            self.step.genInfo("Actual tcp mss value: %s" % act_mss_values)
            act_mss = random.sample(act_mss_values, len(act_mss_values))
        else:
            act_mss_values = re.findall(r'%s.*%s.*\((\d+)\)' % (self.tga['datapath_ip'], self.tgb['datapath_ip']), output)
            assert_false(len(act_mss_values) == 0)
            self.step.genInfo("Actual tcp mss value: %s" % act_mss_values)
            act_mss = random.sample(act_mss_values, 3)

        self.step.genInfo('act_mss: %s, max_tcp_mss: %s.' % (act_mss, self.set_mss1))
        max_act_tcp_mss = max(list(map(int, act_mss)))
        assert_true(int(max_act_tcp_mss) <= int(self.set_mss1))


    def tearDown(self):
        if not self.beyond817:
            self.step.genInfo(
                "Appliance current version does not support TCP MSS test cases, expected 8.1.7 and higher version")
            return
        try:
            self.step.genStep("Restore changes.")
            self.spsessions[0].execute("system max-tcp-mss %s" % self.set_default)
            applianceCliToShell(self.spsessions[0])
            self.spsessions[0].execute("killall tcpdump")
            applianceShellToCli(self.spsessions[0])
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
