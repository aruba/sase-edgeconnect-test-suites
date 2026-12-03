import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.tcp_mss_mtu_TE_1234,
    pytest.mark.IPH_mtu_TE_1246,
    pytest.mark.test_vxoa_tc_ipv6_09_IPH_disabled_boost_disabled_TE_1246,
    pytest.mark.tcp_mss_mtu_TE_1234_ipv6
]
class testVxoaTcIpv609IPHDisabledBoostDisabledTe1246(SystemVxoaTcpMssMtuTemp, FlowsHelpers, TestCase):
    """
    TE-1246:    Hub appliance rebooting tunneld process hung
    author:     Pavan
    Topology:
                TGA[client] eth1------------------------wan0 ECVA------------eth1 wanem eth2------------ECVB wan0------------------------eth1 TGB[Server]
                  Iperf client                          ========================= tunnel =========================                          Iperf Server
                                                       |***********************    ORCH   ***********************|

    Testcase: Verify with Boost disabled and IPH compression disabled with TCP, UDP and ICMP jumbo traffic of specific packet lengths

    Test steps:
                1. The above topology will be used
                2. ECVA and ECVB will have non-default mss configured i.e 8800
                3. On Orchesterator tunnel settings the MTU value is set  for auto discover
                4. Change the MTU value 9000 on ECVA and ECVB wan0 interface
                5. Cofnigure MTU to 9000 on WANEM ETH1 and ETH2 Interface
                6. Tunnel should come up with 9000 MTU with auto discover upon interface flap / tunnel flap
                7. DISABLE IP header compression and DISABLE boost
                7. Send IPV6 tcp traffic from TGA to TGB using iperf  with specified packet lengths (2365 to 2370)
                7. Send IPV6 UDP traffic from TGA to TGB using iperf  with specified packet lengths (2365 to 2370)
                7. Send IPV6 ICMP traffic from TGA to TGB  with specified packet lengths (2365 to 2370)
                8. Capture logs on either side of TGs  using tcpdump
                9. Verify if the correct IP packet size is received on both the LAN and WAN sides using tcpdump.
                9. Finally, monitor the system for any potential crashes.

    Supported VXOA version: NA
    Feature:                MTU, TCP MSS, IPH Compression
    Keyword:                MTU, TCP MSS, IPH Compression
    Category/Group:         tcp_mss_mtu_TE_1234, IPH_mtu_TE_1246
    """
    def init(self):

        self.client_wan0_mtu = '9000'
        self.server_wan0_mtu = '9000'
        self.expected_tunnel_mtu = [8992]
        self.expected_tcp_mss = '8800'
        self.max_tcp_mss_configured = '8800'
        self.default_tcp_mss_appliance_config = '1328'
        self.pkt_len_list = ['2364', '2365', '2366', '2367', '2368', '2369']

    def test_vxoa_tc_ipv6_09_IPH_disabled_boost_disabled_TE_1246(self):

        self.removeBIO()
        self.step.genStep("################### CREATE AND APPLY BIO - 1 UNDERLAY TUNNEL with MPLS1 LABEL ##########")
        BIOdetail = {'name': "Catchall",
                     'wanPorts': {"primary": ['7'], "backup": []},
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

        self.interfaceConfig(self.sps[0], 'wan0', self.client_wan0_mtu, intf_bounce=True)
        self.interfaceConfig(self.sps[1], 'wan0', self.server_wan0_mtu, intf_bounce=True)

        self.gmsrest.removeApplyOverlay()
        self.applyBIO()

        for remaining in range(self.total_seconds, 0, -self.interval):
            self.step.genInfo(f"Waiting... {remaining} seconds remaining for tunnel to be UP")
            time.sleep(self.interval)
        self.step.genInfo("Wait complete. Proceeding with the test.")

        self.verifyTunnelMTU(self.spsessions[0], self.ul_tunnel_name[2], self.expected_tunnel_mtu)
        self.verifyTunnelMTU(self.spsessions[1], self.ul_tunnel_name[3], self.expected_tunnel_mtu)

        # TCP
        for pkt_len_size in self.pkt_len_list:
            self.tcpdump_srv, self.tcpdump_client, self.iperf_srv, self.iperf_client = self.sendTcpIperfTraffic(
                server_ip=self.tgb_server_dst_ip_v6, mss_size=pkt_len_size, ipv6=True)
            self.analyseTCPIperfLogs(self.tcpdump_srv, self.tcpdump_client, expected_mss=pkt_len_size)

        # UDP
        for pkt_len_size in self.pkt_len_list:
            self.tcpdump_srv, self.tcpdump_client, self.iperf_srv, self.iperf_client = self.sendUDPIperfTraffic(
                server_ip=self.tgb_server_dst_ip_v6, pkt_len=pkt_len_size, ipv6=True)
            self.analyseUDPIperfLogs(self.tcpdump_srv, self.tcpdump_client, server_ip=self.tgb_server_dst_ip_v6,
                                     expected_udp_pkt_len=pkt_len_size)

        # ICMP
        for pkt_len_size in self.pkt_len_list:
            self.tcpdump_srv, self.tcpdump_client, self.ping_client = self.sendIcmpTraffic(
                server_ip=self.tgb_server_dst_ip, ping_len=pkt_len_size)
            self.analyseIcmpLogs(self.tcpdump_srv, self.tcpdump_client, ping_pkt_len_exp=(int(pkt_len_size) + 8))

    def tearDown(self):
        self.step.genStep("Testcase TearDown")
        self.applianceTCPMSSConfig(self.sps[0], self.default_tcp_mss_appliance_config)
        self.applianceTCPMSSConfig(self.sps[1], self.default_tcp_mss_appliance_config)
        self.configIpHeaderstate(self.spsessions[0], 'true')
        self.configIpHeaderstate(self.spsessions[1], 'true')
        self.removeBIO()
