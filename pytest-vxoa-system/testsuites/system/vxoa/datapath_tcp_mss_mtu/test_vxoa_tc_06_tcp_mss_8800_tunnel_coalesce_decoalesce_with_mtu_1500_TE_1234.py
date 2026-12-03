import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.tcp_mss_mtu_TE_1234,
    pytest.mark.test_vxoa_tc_06_tcp_mss_8800_tunnel_coalesce_decoalesce_with_mtu_1500_TE_1234,
    pytest.mark.tcp_mss_mtu_TE_1234_ipv4
]
class testVxoaTc06TcpMss8800TunnelCoalesceDecoalesceWithMtu1500Te1234(SystemVxoaTcpMssMtuTemp, FlowsHelpers, TestCase):
    """
    TE-1234:    Tunnel coalescing/decoalescing(with TCP accelerated)
    author:     Pavan
    Topology:
                TGA[client] eth1------------------------wan0 ECVA------------eth1 wanem eth2------------ECVB wan0------------------------eth1 TGB[Server]
                  Iperf client                          ========================= tunnel =========================                          Iperf Server
                                                       |***********************    ORCH   ***********************|

    Testcase: Tunnel coalescing/decoalescing(with TCP MSS 8800 and interface MTU 1500)

    Test steps:
                1. The above topology will be used
                2. ECVA and ECVB will have non-default mss configured i.e 8800
                3. On Orchesterator tunnel settings the MTU value is set  for auto discover
                4. Change the MTU value 1500 on ECVA and ECVB wan0 interface
                5. Cofnigure MTU to 1500 on WANEM ETH1 and ETH2 Interface
                6. Tunnel should come up with 1500 MTU with auto discover upon interface flap / tunnel flap
                7. Send tcp traffic from TGA to TGB using iperf  with default mss value 8800
                8. Capture logs on either side of TGs  using tcpdump
                9. mss value should match with default 1322

    Supported VXOA version: NA
    Feature:                MTU, TCP MSS
    Keyword:                MTU, TCP MSS
    Category/Group:         tcp_mss_mtu_TE_1234
    """
    def init(self):
        self.client_wan0_mtu = '1500'
        self.server_wan0_mtu = '1500'
        self.expected_tunnel_mtu = [1488, 1492]
        # self.expected_tcp_mss = '1322'
        self.expected_tcp_mss = '1342'
        self.max_tcp_mss_configured = '8800'
        self.ping_pkt_len_exp = '8960'

        # self.client_wan0_mtu = '1500'
        # self.server_wan0_mtu = '1500'
        # self.expected_tunnel_mtu = 1492
        # self.expected_tcp_mss = '1328'
        # self.max_tcp_mss_configured = '9000'
        self.ping_pkt_len_exp = '8960'
        self.ping_pkt_len_list = ['8952']
        self.pkt_len_list = ['8800']
        self.default_wan0_mtu = '1500'
        self.default_tcp_mss = '1328'

    def test_vxoa_tc_06_tcp_mss_8800_tunnel_coalesce_decoalesce_with_mtu_1500_TE_1234(self):
        
        self.applianceTCPMSSConfig(self.sps[0], self.max_tcp_mss_configured)
        self.applianceTCPMSSConfig(self.sps[1], self.max_tcp_mss_configured)

        for remaining in range(self.total_seconds, 0, -self.interval):
            self.step.genInfo(f"Waiting... {remaining} seconds remaining for tunnel to be UP")
            time.sleep(self.interval)
        self.step.genInfo("Wait complete. Proceeding with the test.")

        self.interfaceConfig(self.sps[0], 'wan0', self.client_wan0_mtu)
        self.interfaceConfig(self.sps[1], 'wan0', self.server_wan0_mtu, intf_bounce=True)

        self.verifyTunnelMTU(self.spsessions[0], self.ul_tunnel_name[0], self.expected_tunnel_mtu)
        self.verifyTunnelMTU(self.spsessions[1], self.ul_tunnel_name[1], self.expected_tunnel_mtu)

        self.server_log, self.client_log, self.iperf_srv_log, self.iperf_cli_log, self.ping_client_log = self.sendIperfTrafficAndCaptureTCPDUMP()
        self.analyse_logs(self.server_log, self.client_log, self.expected_tcp_mss, self.ping_pkt_len_exp)

    def tearDown(self):
        self.step.genStep("Testcase TearDown")
        # self.removeBIO()