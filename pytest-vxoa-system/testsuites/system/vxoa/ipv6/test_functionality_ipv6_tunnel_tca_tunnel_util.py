import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6,
    pytest.mark.functionality_ipv6_tunnel_common,
    pytest.mark.TestFunctionalityIPV6TunnelTCATunnelUtil,
    pytest.mark.skip()
]
class TestFunctionalityIPV6TunnelOptIPTCATunnelUtil(SystemVxoaIPV6Temp, FlowsHelpers, TestCase):
    """
    VXOA-30666: Functionaltiy of Threshold Crossing Alerts: IPv6 Tunnel Utilization
    author: ytan
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'

    def init(self):
        self.wanIPs = [[self.tb_para["SP1_APPIPV6"].lower(), self.tb_para["SP2_APPIPV6"].lower()]]
        self.tgdpIPs = [[self.tb_para["TG1_DPIPV6"].lower(), self.tb_para["TG2_DPIPV6"].lower()]]
        self.is_ipv4_traffic = False
        self.is_ipv6_traffic = False
        self.config_cmds = self.drive_data['tunnel_utilization']
        self.duration = 5

    def before(self):
        self.step.genInfo("Disable all alarms")
        for cmd in ["utilization", "latency", "wan-side-tx-throughput", "lan-side-rx-throughput"]:
            self.spsessions[0].execute("tca %s default disable" % cmd)
            self.spsessions[0].execute('no tca %s default rising' % cmd)

        output = self.spsessions[0].execute("show alarms")
        ids = re.findall(r"Sequence Id:(.*)", output)
        for id in ids:
            self.spsessions[0].execute("alarms acknowledge %d" % int(id))
            self.spsessions[0].execute("alarms clear %d" % int(id))

    def after(self):
        self.step.genStep('On appliance A, config TCA: %s.' % self.config_cmds)
        self.step.genInfo(self.spsessions[0].execute('tca %s default %s raise-threshold %s clear-threshold %s sample-count %s' % (
            self.config_cmds[0], self.config_cmds[1], self.config_cmds[2], self.config_cmds[3], self.config_cmds[4])))
        self.step.genInfo(self.spsessions[0].execute('tca %s default enable' % self.config_cmds[0]))
        self.step.genInfo(self.spsessions[0].execute('write memory'))

        self.step.genInfo("Configure max bandwidth to 100kbps")
        self.spsessions[0].execute("system bandwidth wan0 max 100")
        self.spsessions[0].execute("system mode bridge bvi0 outbound-max-bw 100")
        self.spsessions[0].execute("interface bvi0:1 outbound-max-bw 100")
        self.spsessions[0].execute("shaper inbound wan disable")
        self.spsessions[0].execute('tca latency default disable')
        self.spsessions[0].execute("shaper inbound wan traffic-class 1 excess-weight 100")

        self.tca_alarm = "The average tunnel utilization exceeds the threshold of %s%% for the last minute-sample" % self.config_cmds[2]
        self.__sendTraffic('clear')
        self.searchAlarm('clear')
        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])

        self.step.genStep('Send traffic from tga to tgb.')
        self.__sendTraffic('raise')

        self.step.genStep('Verify alarm "%s" is triggered.' % self.tca_alarm)
        assert_true(self.searchAlarm('raise', loops=20))

        self.step.genStep('Abort traffic.')
        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])

        self.step.genStep('Send another traffic to turn off the TCA alarm.')
        self.__sendTraffic('clear')

        self.step.genStep('Verify TCA alarm is cleared.')
        assert_true(self.searchAlarm('clear', loops=20))

        self.spsessions[0].execute('tca %s default disable' % self.config_cmds[0])
        self.spsessions[0].execute("system bandwidth wan0 max 4000")

    def tearDown_Case(self):
        self.spsessions[0].execute("system bandwidth wan0 max 4000")
        self.spsessions[0].execute("system mode bridge bvi0 outbound-max-bw 4000")
        self.spsessions[0].execute("interface bvi0:1 outbound-max-bw 4000")

    def __sendTraffic(self, action):
        if action == "raise":
            self.bw = 100000
        else:
            self.bw = 200

        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
        assert_true(self.verifyFlowsCount(expected=0, loops=35, ports=['2011']))
        self.tgs[1]['tgsess'].execute('nohup iperf -s -p %s -u &' % self.port[0])
        time.sleep(5)
        self.tgs[0]['tgsess'].execute('nohup iperf -c %s -t %d -b %fM -l 8K -u -M 1400 -p %s &' % (self.tgs[1]['datapath_ip'], self.duration * 60, self.bw / 1000.0, self.port[0]))

    def test_FunctionalityIPV6TunnelOptIPTCATunnelUtil(self):
        self.systemVxoaIPV6Temp()



