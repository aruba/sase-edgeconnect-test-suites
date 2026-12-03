import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_tcpmss,
    pytest.mark.networking_tcpmss_common,
    pytest.mark.test_tcpmss_verify_max_tcp_mss_value_1000_800_with_bonded_tunnel_primary_primary
]
class TestTcpVerifyTcpMssLocal1000Remote800WithBondedTunnelPrimaryPrimary(SystemVxoaMaxTCPMSSTemp, TestCase):
    """
    VXOA-31972
Verify TCP MSS Clamping with bonded tunnel (Primary - Primary), verify on both interface
    author: lyang
    """

    def init(self):
        self.sp1_max_tcp_mss = "1000"
        self.sp2_max_tcp_mss = "800"
        self.traffic_port = [self.drive_data['port'][0]]
        self.tcp_mss_should_match = True

    def before(self):
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))

        self.gmsrest.renameInterfaceLabels()
        deleteTunnel(self.spsessions)
        ol = genRandomChar("alphabet", 8)
        self.step.genStep("Add a new overlay '%s' with Boost License unselected and apply it to appliances." % ol)
        lan_labels = self.gmsrest.getLANLabels()
        wan_labels = self.gmsrest.getWANLabels()
        data = {"name": ol, "match": {"interfaceLabel": lan_labels[self.drive_data['lan_labels'][0]]},
                'boostTraffic': False,
                "wanPorts": {"primary": ['1', '2'],
                             "backup": []},
                'bondingPolicy': 3}
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

        self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=3)
        self.step.genStep("Wait for 60 secs.")
        time.sleep(60)

    def after(self):
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        resetTunnel(self.spsessions, self.sps)

    def check_tcp_dump(self, sps, sp1_max_tcp_mss, sp2_max_tcp_mss, server, client):
        if sp1_max_tcp_mss is None:
            sp1_max_tcp_mss = "9000"
        if sp2_max_tcp_mss is None:
            sp2_max_tcp_mss = "9000"
        applianceCliToShell(sps)
        for port in self.traffic_port:
            sps.execute("tcpdump -nn -i %s -c 100 port %s > /tmp/p1.pcap &" % (self.interface, port))
        self.step.genStep('Use tcpperf to send trafficthrough from %s to %s ports %s.' % (self.traffic_port, client['datapath_ip'], server['datapath_ip']))
        sendTrafficsOnPortsByTcpPerf(server, client, duration=60, ports=self.traffic_port, endByte=500000000)
        self.step.genInfo('waiting for sleep: 60s.')
        time.sleep(60)
        abortSendTrafficsByTcpPerf(server, client)
        time.sleep(10)
        sps.execute("killall tcpdump")
        time.sleep(3)
        if self.beyond8300:
            output = sps.execute("cat /tmp/p1.pcap | grep 'mss' | grep 'ack '")
        else:
            output = sps.execute("cat /tmp/p1.pcap | grep ') ack' | grep -v 'sackOK'")
        self.step.genInfo('p1.pcap output.')
        assert_false(len(output) == 0)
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

    def test_tcpmss_verify_max_tcp_mss_value_1000_800_with_bonded_tunnel_primary_primary(self):
        self.SystemVxoaMaxTCPMSSTemp()