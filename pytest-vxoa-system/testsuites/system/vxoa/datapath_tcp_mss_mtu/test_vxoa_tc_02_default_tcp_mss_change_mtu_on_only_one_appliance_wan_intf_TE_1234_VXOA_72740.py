import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.tcp_mss_mtu_TE_1234,
    pytest.mark.test_vxoa_tc_02_default_tcp_mss_change_mtu_on_server_wan_intf_TE_1234_VXOA_72740,
    pytest.mark.tcp_mss_mtu_TE_1234_ipv4
]
class testVxoaTc02DefaultTcpMssChangeMtuOnServerWanIntfTe1234Vxoa72740(SystemVxoaTcpMssMtuTemp, FlowsHelpers, TestCase):
    """
    TE-1234:    Different Combination test of TCP MSS and MTU // POC of NPCI

    author:     Pavan
    Topology:
                TGA[client] eth1------------------------wan0 ECVA------------eth1 wanem eth2------------ECVB wan0------------------------eth1 TGB[Server]
                  Iperf client                          ========================= tunnel =========================                          Iperf Server
                                                       |***********************    ORCH   ***********************|

    Testcase: Verify if Tunnels are build min-MTU(Auto Discovery)

    Test steps:
                1. The above topology will be used
                2. ECVA and ECVB will have default mss configured i.e 1328
                3. On Orchesterator tunnel settings the MTU value is set  for auto discover
                4. Change the MTU value to 3000 on ECVA aWANEM ETH1 but change mtu to 5000 on ECVB wan0  and ETH2 interfaces
                5. Tunnel should come up with 2992 MTU with auto discover upon interface flap / tunnel flap with min-mtu logic
                6. Send tcp traffic from TGA to TGB using iperf  with default mss value 1328
                7. Capture logs on either side of TGs  using tcpdump
                8. mss value should match with default 1328

    Supported VXOA version: NA
    Feature:                MTU, TCP MSS
    Keyword:                MTU, TCP MSS
    Category/Group:         tcp_mss_mtu_TE_1234
    """
    def init(self):
        self.client_wan0_mtu = '3000'
        self.server_wan0_mtu = '5000'
        self.expected_tunnel_mtu = [2992,3008]
        self.expected_tunnel_mtu_2 = 3008
        self.expected_tcp_mss = '1328'
        self.max_tcp_mss_configured = '1328'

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


    def test_vxoa_tc_02_default_tcp_mss_change_mtu_on_server_wan_intf_TE_1234_VXOA_72740(self):

        self.interfaceConfig(self.sps[0],'wan0',self.client_wan0_mtu)
        self.interfaceConfig(self.sps[1],'wan0',self.server_wan0_mtu,intf_bounce=True)

        for remaining in range(self.total_seconds, 0, -self.interval):
            self.step.genInfo(f"Waiting... {remaining} seconds remaining for tunnel to be UP")
            time.sleep(self.interval)
        self.step.genInfo("Wait complete. Proceeding with the test.")


        self.verifyTunnelMTUAssymetric(self.spsessions[0], self.ul_tunnel_name[0], self.expected_tunnel_mtu)
        self.verifyTunnelMTUAssymetric(self.spsessions[1], self.ul_tunnel_name[1], self.expected_tunnel_mtu)

        self.server_log , self.client_log , self.iperf_srv_log, self.iperf_cli_log, self.ping_client_log = self.sendIperfTrafficAndCaptureTCPDUMP()
        self.analyse_logs(self.server_log , self.client_log , expected_mss=self.expected_tcp_mss)



    def tearDown(self):
        self.step.genStep("Testcase TearDown")
        # self.removeBIO()