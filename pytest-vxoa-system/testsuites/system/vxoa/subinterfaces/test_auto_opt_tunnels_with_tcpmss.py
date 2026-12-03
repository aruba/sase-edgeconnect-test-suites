import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.systemtest_vxoa_dual_bridge,
    pytest.mark.subinterfaces,
    pytest.mark.test_auto_opt_tunnels_with_tcpmss
]
class TestAutoOptTunnelsWithTcpmss(FlowsHelpers, TestCase):
    """
    VXOA-32012:Verify TCP MSS clamping with Dual home Router Mode
    author: lyang
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.beyond817 = compareApplianceVersion(self.spsessions[0], "8.1.7")
        self.beyond8300 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0369')))
        if not self.beyond817:
            self.step.genInfo(
                "Expected 8.1.7 or higher version")
            return
        self.tgs = createAllTgInfos()
        self.tnames = [['auto_tun_%s_to_%s' % (self.tgs[0]['app_ip'], self.tgs[2]['app_ip']),
                        'auto_tun_%s_to_%s' % (self.tgs[1]['app_ip'], self.tgs[3]['app_ip'])],
                       ['auto_tun_%s_to_%s' % (self.tgs[2]['app_ip'], self.tgs[0]['app_ip']),
                        'auto_tun_%s_to_%s' % (self.tgs[3]['app_ip'], self.tgs[1]['app_ip'])]]
        self.port = self.drive_data['port']
        self.app = self.drive_data['app'][0]
        self.init()

    def init(self):
        self.sp1_max_tcp_mss = "1000"
        self.sp2_max_tcp_mss = "1200"
        self.sp1_default_max_tcp_mss = '9000'
        self.sp2_default_max_tcp_mss = '9000'
        self.sps_max_tcp_mss = [self.sp1_max_tcp_mss, self.sp2_max_tcp_mss]
        self.interface = "wan0"
        self.tcp_mss_should_match = True

    def test_auto_opt_tunnels_with_tcpmss(self):
        if not self.beyond817:
            self.step.genInfo(
                "Expected 8.1.7 or higher version")
            return
        self.step.genStep(
            "Configure appliances to use default route policy. Enable 'Automatically establish tunnels' and 'Use shared subnet information'.")
        for spsession in self.spsessions:
            deleteRoutePolicies(spsession)
            printCliError(spsession.execute("system auto-tunnel enable"))
            printCliError(spsession.execute("system auto-subnet enable"))

        self.step.genStep('config max tcp mss')
        for i, sps in enumerate(self.spsessions):
            self.configMaxTcpMss(sps, self.sps_max_tcp_mss[i])
            self.verifyMaxTcpMss(sps, self.sps_max_tcp_mss[i], self.tcp_mss_should_match)

        applianceCliToShell(self.spsessions[0])
        self.spsessions[0].execute("killall tcpdump")
        time.sleep(2)
        self.spsessions[0].execute("tcpdump -nn -i %s > /tmp/p1.pcap &" % self.interface)
        self.step.genStep('Use tcpperf to send traffic through from %s to %s ports %s.' % (
            self.port, self.tgs[0]['datapath_ip'], self.tgs[2]['datapath_ip']))

        self.step.genStep('Send tcp flows from TG1 to TG3.')
        sendTrafficsOnPortsByTcpPerf(self.tgs[2], self.tgs[0], duration=60, ports=self.port, endByte=500000000)
        self.step.genInfo('waiting for sleep: 20s.')
        time.sleep(20)
        abortSendTrafficsByTcpPerf(self.tgs[2], self.tgs[0])
        time.sleep(5)
        if self.beyond8300:
            output = self.spsessions[0].execute("cat /tmp/p1.pcap |grep mss | grep 'ack '")
        else:
            output = self.spsessions[0].execute("cat /tmp/p1.pcap | grep ') ack' | grep -v 'sackOK'")
        assert_false(len(output) == 0)
        self.spsessions[0].execute("killall tcpdump")
        applianceShellToCli(self.spsessions[0])
        if self.beyond8300:
            regex = re.compile('mss ([0-9]*)')
            mss_str = regex.findall(output)
            mss_int = []
            for i in mss_str:
                if i.isdigit():
                    mss_int.append(int(i))

            act_mss = min(mss_int)
        else:
            act_mss_values = re.findall(r'%s.*%s.*\((\d+)\)' % (self.tgs[0]['datapath_ip'], self.tgs[2]['datapath_ip']), output)
            assert_false(len(act_mss_values) == 0)
            max_act_tcp_mss = random.sample(act_mss_values, 3)
            self.step.genInfo("%s" % max_act_tcp_mss)
            act_mss = max(list(map(int, max_act_tcp_mss)))

        max_tcp_mss = min(int(self.sp1_max_tcp_mss), int(self.sp2_max_tcp_mss))
        self.step.genInfo('act_mss: %s, max_tcp_mss: %s.' % (act_mss, max_tcp_mss))
        assert_true(int(act_mss) <= int(max_tcp_mss))

    def configMaxTcpMss(self, sps, max_tcp_mss):
        self.step.genStep('Config max-tcp-mss on appliance: %s.' % max_tcp_mss)
        if max_tcp_mss is None:
            max_tcp_mss = "9000"
        sps.execute("system max-tcp-mss %s" % max_tcp_mss)

    def verifyMaxTcpMss(self, sps, max_tcp_mss, tcp_mss_should_match=True):
        self.step.genStep('Verify max-tcp-mss on appliance.')
        if max_tcp_mss is None:
            max_tcp_mss = "9000"
        max_tcp_mss_value = getSystemInfo(sps)['Maximum TCP MSS option value']
        self.step.genInfo('max_tcp_mss_value: %s, max_tcp_mss: %s.' % (max_tcp_mss_value, max_tcp_mss))
        if len(max_tcp_mss_value) > 0:
            if tcp_mss_should_match:
                self.step.genInfo(
                    'max_tcp_mss_value: %s should match to max_tcp_mss: %s.' % (max_tcp_mss_value, max_tcp_mss))
                assert_true(max_tcp_mss_value == max_tcp_mss)
            else:
                self.step.genInfo(
                    'max_tcp_mss_value: %s should not match to max_tcp_mss: %s.' % (max_tcp_mss_value, max_tcp_mss))
                assert_false(max_tcp_mss_value == max_tcp_mss)
        else:
            assert_false(len(max_tcp_mss_value) == 0)

    def tearDown(self):
        if not self.beyond817:
            self.step.genInfo(
                "Expected 8.1.7 or higher version")
            return
        try:
            self.abortFlows()
            for sess in self.spsessions:
                self.configMaxTcpMss(sess, 9000)
            clearAllTgInfos(self.tgs)
            deleteTunnel(self.spsessions)
            for spsession in self.spsessions:
                spsession.execute("system auto-tunnel disable")
                deleteRoutePolicies(spsession)
                spsession.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass
