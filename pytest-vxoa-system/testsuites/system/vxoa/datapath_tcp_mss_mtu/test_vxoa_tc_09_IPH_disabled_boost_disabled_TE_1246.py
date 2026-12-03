import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.tcp_mss_mtu_TE_1234,
    pytest.mark.test_vxoa_tc_09_IPH_disabled_boost_disabled_TE_1246,
    pytest.mark.tcp_mss_mtu_TE_1234_ipv4
]
class testVxoaTc09IPHDisabledBoostDisabledTe1246(SystemVxoaTcpMssMtuTemp, FlowsHelpers, TestCase):
    """
    TE-1234:    Tunnel coalescing/decoalescing(with TCP accelerated)
    author:     Pavan
    Topology:
                TGA[client] eth1------------------------wan0 ECVA------------eth1 wanem eth2------------ECVB wan0------------------------eth1 TGB[Server]
                  Iperf client                          ========================= tunnel =========================                          Iperf Server
                                                       |***********************    ORCH   ***********************|

    Testcase: Tunnel coalescing/decoalescing(with TCP MSS 8800)

    Test steps:
                1. The above topology will be used
                2. ECVA and ECVB will have non-default mss configured i.e 8800
                3. On Orchesterator tunnel settings the MTU value is set  for auto discover
                4. Change the MTU value 9000 on ECVA and ECVB wan0 interface
                5. Cofnigure MTU to 9000 on WANEM ETH1 and ETH2 Interface
                6. Tunnel should come up with 9000 MTU with auto discover upon interface flap / tunnel flap
                7. Send tcp traffic from TGA to TGB using iperf  with default mss value 8800
                8. Capture logs on either side of TGs  using tcpdump
                9. mss value should match with default 8800

    Supported VXOA version: NA
    Feature:                MTU, TCP MSS
    Keyword:                MTU, TCP MSS
    Category/Group:         tcp_mss_mtu_TE_1234
    """
    def init(self):
        self.client_wan0_mtu = '9000'
        self.server_wan0_mtu = '9000'
        self.expected_tunnel_mtu = [8992]
        self.expected_tcp_mss = '8800'
        self.max_tcp_mss_configured = '8800'
        self.default_tcp_mss_appliance_config = '1328'
        self.pkt_len_list = ['2364', '2365', '2366', '2367', '2368', '2369']

        # self.client_wan0_mtu = '1500'
        # self.server_wan0_mtu = '1500'
        # self.expected_tunnel_mtu = 1492
        # self.expected_tcp_mss = '1328'
        # self.max_tcp_mss_configured = '9000'
        self.ping_pkt_len_exp = '8960'
        self.ping_pkt_len_list = ['8952']
        # self.pkt_len_list = ['8800']
        self.default_wan0_mtu = '1500'
        self.default_tcp_mss = '1328'

    def test_vxoa_tc_09_IPH_disabled_boost_disabled_TE_1246(self):

        self.removeBIO()

        self.step.genStep("################### CREATE AND APPLY BIO - 1 UNDERLAY TUNNEL with MPLS2 LABEL ##########")
        BIOdetail = {'name': "Catchall",
                     'wanPorts': {"primary": ['1'], "backup": []},
                     'boostTraffic': False,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                        "localBreakout": {"primary": [], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,"
                                       "\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail)
        self.applyBIO()


        self.applianceTCPMSSConfig(self.sps[0], self.max_tcp_mss_configured)
        self.applianceTCPMSSConfig(self.sps[1], self.max_tcp_mss_configured)

        self.configIpHeaderstate(self.spsessions[0], 'false')
        self.configIpHeaderstate(self.spsessions[1], 'false')

        self.interfaceConfig(self.sps[0],'wan0',self.client_wan0_mtu,intf_bounce=True)
        self.interfaceConfig(self.sps[1],'wan0',self.server_wan0_mtu,intf_bounce=True)


        self.gmsrest.removeApplyOverlay()
        self.applyBIO()

        for remaining in range(self.total_seconds, 0, -self.interval):
            self.step.genInfo(f"Waiting... {remaining} seconds remaining for tunnel to be UP")
            time.sleep(self.interval)
        self.step.genInfo("Wait complete. Proceeding with the test.")

        self.verifyTunnelMTU(self.spsessions[0], self.ul_tunnel_name[0], self.expected_tunnel_mtu)
        self.verifyTunnelMTU(self.spsessions[1], self.ul_tunnel_name[1], self.expected_tunnel_mtu)

        #TCP
        for pkt_len_size in self.pkt_len_list:
            self.tcpdump_srv, self.tcpdump_client , self.iperf_srv, self.iperf_client = self.sendTcpIperfTraffic(server_ip=self.tgb_server_dst_ip, mss_size=pkt_len_size)
            self.analyseTCPIperfLogs(self.tcpdump_srv, self.tcpdump_client, expected_mss=pkt_len_size)

        ##UDP
        for pkt_len_size in self.pkt_len_list:
            self.tcpdump_srv, self.tcpdump_client , self.iperf_srv, self.iperf_client = self.sendUDPIperfTraffic(server_ip=self.tgb_server_dst_ip,pkt_len=pkt_len_size)
            self.analyseUDPIperfLogs(self.tcpdump_srv, self.tcpdump_client, server_ip=self.tgb_server_dst_ip, expected_udp_pkt_len=pkt_len_size)

        # ICMP
        for pkt_len_size in self.pkt_len_list:
            self.tcpdump_srv, self.tcpdump_client , self.ping_client = self.sendIcmpTraffic(server_ip=self.tgb_server_dst_ip,ping_len=pkt_len_size)
            self.analyseIcmpLogs(self.tcpdump_srv, self.tcpdump_client, ping_pkt_len_exp=(int(pkt_len_size)+8))



    def tearDown(self):
        self.step.genStep("Testcase TearDown")
        # self.applianceTCPMSSConfig(self.sps[0], self.default_tcp_mss_appliance_config)
        # self.applianceTCPMSSConfig(self.sps[1], self.default_tcp_mss_appliance_config)
        # self.removeBIO()