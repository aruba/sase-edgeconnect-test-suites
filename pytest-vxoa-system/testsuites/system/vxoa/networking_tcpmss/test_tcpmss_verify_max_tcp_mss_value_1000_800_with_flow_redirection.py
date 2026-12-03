import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_tcpmss,
    pytest.mark.networking_tcpmss_common,
    pytest.mark.test_tcpmss_verify_max_tcp_mss_value_1000_800_with_flow_redirection
]
class TestTcpVerifyTcpMssLocal1000Remote800WithFlowRedirection(SystemVxoaMaxTCPMSSTemp, TestCase):
    """
    VXOA-32013
Change Max TCP MSS and test with Flow rediredtion
    author: lyang
    """

    def init(self):
        self.sp1_max_tcp_mss = "1000"
        self.sp2_max_tcp_mss = "800"
        self.traffic_port = [self.drive_data['port'][0]]
        self.tcp_mss_should_match = True

    def check_tcp_dump(self, sps, sp1_max_tcp_mss, sp2_max_tcp_mss, server, client):
        if sp1_max_tcp_mss is None:
            sp1_max_tcp_mss = "9000"
        if sp2_max_tcp_mss is None:
            sp2_max_tcp_mss = "9000"
        applianceCliToShell(sps)
        for port in self.traffic_port:
            sps.execute("tcpdump -nn -i %s -c 100 port %s > /tmp/p1.pcap &" % (self.interface, port))
        time.sleep(5)
        self.step.genStep('Use tcpperf to send trafficthrough from %s to %s ports %s.' % (self.traffic_port, client['datapath_ip'], server['datapath_ip']))
        sendTrafficsOnPortsByTcpPerf(server, client, duration=60, ports=self.traffic_port, endByte=500000000)
        self.step.genInfo('waiting for sleep: 30s.')
        time.sleep(30)
        abortSendTrafficsByTcpPerf(server, client)
        time.sleep(10)
        sps.execute("killall tcpdump")
        time.sleep(3)
        if self.beyond8300:
            output = sps.execute("cat /tmp/p1.pcap | grep 'mss' | grep 'ack '")
        else:
            output = sps.execute("cat /tmp/p1.pcap | grep ack | grep -v 'sackOK'")

        applianceShellToCli(sps)
        if self.beyond8300:
            act_mss_values = re.findall(r'mss (\d+)', output)
            assert_false(len(act_mss_values) == 0)
            self.step.genInfo("Actual tcp mss value: %s" % act_mss_values)
            act_mss = random.sample(act_mss_values, len(act_mss_values))
        else:
            act_mss_values = re.findall(r'%s.*%s.*\((\d+)\)' % (client['datapath_ip'], server['datapath_ip']), output)
            assert_false(len(act_mss_values) == 0)
            self.step.genInfo("Actual tcp mss value: %s" % act_mss_values)
            act_mss = random.sample(act_mss_values, 3)

        max_tcp_mss = min(int(sp1_max_tcp_mss), int(sp2_max_tcp_mss))
        self.step.genInfo('act_mss: %s, max_tcp_mss: %s.' % (act_mss, max_tcp_mss))
        max_act_tcp_mss = max(list(map(int, act_mss)))
        assert_true(int(max_act_tcp_mss) <= int(max_tcp_mss))

    def test_tcpmss_verify_max_tcp_mss_value_1000_800_with_flow_redirection(self):
        if not self.beyond817:
            self.step.genInfo(
                "Appliance current version %s does not support TCP MSS test cases, expected 8.1.7 and higher version" % self.orig_version)
            return
        self.before()
        self.configMTU()
        self.enableLocalSubnets()
        self.step.genStep('On appliance A, config max tcp mss')
        self.configMaxTcpMss(self.spsessions[0], self.sp1_max_tcp_mss)

        self.verifyMaxTcpMss(self.spsessions[0], self.sp1_max_tcp_mss, self.tcp_mss_should_match)

        self.step.genStep('On appliance B, config max tcp mss')
        self.configMaxTcpMss(self.spsessions[1], self.sp2_max_tcp_mss)

        self.verifyMaxTcpMss(self.spsessions[1], self.sp2_max_tcp_mss, self.tcp_mss_should_match)

        self.check_tcp_dump(self.spsessions[0], self.sp1_max_tcp_mss, self.sp2_max_tcp_mss, self.tgb, self.tga)

        self.sp1_max_tcp_mss = "500"
        self.step.genStep('On appliance A, reconfig max tcp mss')
        self.configMaxTcpMss(self.spsessions[0], self.sp1_max_tcp_mss)

        self.verifyMaxTcpMss(self.spsessions[0], self.sp1_max_tcp_mss, self.tcp_mss_should_match)

        self.check_tcp_dump(self.spsessions[1], self.sp1_max_tcp_mss, self.sp2_max_tcp_mss, self.tga, self.tgb)
