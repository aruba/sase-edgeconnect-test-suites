import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_tcpmss,
    pytest.mark.networking_tcpmss_common,
    pytest.mark.test_tcpmss_verify_existing_and_new_flow_with_max_tcp_mss_value_800
]
class TestTcpVerifyExistingAndNewFlowsWithTcpMss800(SystemVxoaMaxTCPMSSTemp, TestCase):
    """
    VXOA-31977
    Verify Max TCP clamping with existing flows and new flows
    author: lyang
    """

    def init(self):
        self.sp1_max_tcp_mss = "1000"
        self.sp2_max_tcp_mss = "800"
        self.traffic_port = [self.drive_data['port'][0]]
        self.tcp_mss_should_match = True

    def test_tcpmss_verify_existing_and_new_flow_with_max_tcp_mss_value_800(self):
        self.SystemVxoaMaxTCPMSSTemp()

    def check_tcp_dump2(self, sps, sp1_max_tcp_mss, sp2_max_tcp_mss, server, client):
        if sp1_max_tcp_mss is None:
            sp1_max_tcp_mss = "9000"
        if sp2_max_tcp_mss is None:
            sp2_max_tcp_mss = "9000"
        applianceCliToShell(sps)
        sps.execute("killall tcpdump")
        time.sleep(2)
        for port in self.traffic_port:
            sps.execute("tcpdump -nn -i %s -c 100 port %s > /tmp/p1.pcap &" % (self.interface, port))
        self.step.genStep('Use tcpperf to send trafficthrough from %s to %s ports %s.' % (self.traffic_port, client['datapath_ip'], server['datapath_ip']))
        sendTrafficsOnPortsByTcpPerf(server, client, duration=60, ports=self.traffic_port, endByte=500000000)
        self.step.genInfo('waiting for sleep: 60s.')
        time.sleep(60)
        sps.execute("killall tcpdump")
        abortSendTrafficsByTcpPerf(server, client)
        time.sleep(5)

        output = sps.execute("cat /tmp/p1.pcap | grep ') ack' | grep -v 'sackOK'")
        applianceShellToCli(sps)

        act_mss_values = re.findall(r'%s.*%s.*\((\d+)\)' % (client['datapath_ip'], server['datapath_ip']), output)
        assert_false(len(act_mss_values) == 0)

        act_mss = random.sample(act_mss_values, 3)

        max_tcp_mss = min(int(sp1_max_tcp_mss), int(sp2_max_tcp_mss))
        self.step.genInfo('act_mss: %s, max_tcp_mss: %s.' % (act_mss, max_tcp_mss))
        max_act_tcp_mss = max(list(map(int, act_mss)))
        assert_true(int(max_act_tcp_mss) <= int(max_tcp_mss))

    def check_tcp_dump1(self, sps, sp1_max_tcp_mss, sp2_max_tcp_mss, server, client):
        if sp1_max_tcp_mss is None:
            sp1_max_tcp_mss = "9000"
        if sp2_max_tcp_mss is None:
            sp2_max_tcp_mss = "9000"
        applianceCliToShell(sps)
        sps.execute("killall tcpdump")
        time.sleep(2)
        sps.execute("tcpdump -nn -i %s -c 100 port %s > /tmp/p1.pcap &" % ("lan0", self.traffic_port))

        self.step.genStep('Use tcpperf to send trafficthrough from %s to %s ports %s.' % (self.traffic_port, client['datapath_ip'], server['datapath_ip']))
        sendTrafficsOnPortsByTcpPerf(server, client, duration=60, ports=self.traffic_port, endByte=500000000)
        self.step.genInfo('waiting for sleep: 10s.')
        time.sleep(10)
        abortSendTrafficsByTcpPerf(server, client)
        time.sleep(5)
        output = sps.execute("cat /tmp/p1.pcap | grep ack | grep -v 'sackOK'")

        sps.execute("killall tcpdump")
        applianceShellToCli(sps)
        act_mss_values = re.findall(r'%s.*%s.*\((\d+)\)' % (client['datapath_ip'], server['datapath_ip']), output)
        assert_false(len(act_mss_values) == 0)

        act_mss = random.sample(act_mss_values, 3)

        max_tcp_mss = min(int(sp1_max_tcp_mss), int(sp2_max_tcp_mss))
        self.step.genInfo('act_mss: %s, max_tcp_mss: %s.' % (act_mss, max_tcp_mss))
        max_act_tcp_mss = max(list(map(int, act_mss)))
        assert_true(int(max_act_tcp_mss) <= int(max_tcp_mss))

        # send new flow, and verify tcp mss
        applianceCliToShell(sps)
        sps.execute("tcpdump -nn -i %s -c 100 port %s > /tmp/p1.pcap &" % (self.interface, self.traffic_port))

        self.step.genStep('Use tcpperf to send trafficthrough from %s to %s ports %s.' % (
        self.traffic_port, client['datapath_ip'], server['datapath_ip']))
        sendTrafficsOnPortsByTcpPerf(server, client, duration=60, ports=self.traffic_port, endByte=500000000)
        self.step.genInfo('waiting for sleep: 10s.')
        time.sleep(10)
        abortSendTrafficsByTcpPerf(server, client)
        time.sleep(5)
        output = sps.execute("cat /tmp/p1.pcap | grep ack | grep -v 'sackOK'")
        sps.execute("killall tcpdump")
        applianceShellToCli(sps)
        act_mss_values = re.findall(r'%s.*%s.*\((\d+)\)' % (client['datapath_ip'], server['datapath_ip']), output)
        assert_false(len(act_mss_values) == 0)

        act_mss = random.sample(act_mss_values, 3)

        max_tcp_mss = min(int(sp1_max_tcp_mss), int(sp2_max_tcp_mss))
        self.step.genInfo('act_mss: %s, max_tcp_mss: %s.' % (act_mss, max_tcp_mss))
        max_act_tcp_mss = max(list(map(int, act_mss)))
        assert_true(int(max_act_tcp_mss) <= int(max_tcp_mss))

