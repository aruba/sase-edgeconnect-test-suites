import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.tcp_mss_mtu_TE_1234,
    pytest.mark.IPH_mtu_TE_1246,
    pytest.mark.test_vxoa_tc_00_tcp_mss_mtu_setup_TE_1234,
    pytest.mark.tcp_mss_mtu_TE_1234_ipv4

]
class testVxoaTc00TcpMssMtuSetupTe1234(SystemVxoaTcpMssMtuTemp, FlowsHelpers, TestCase):
    """
    TE-1234:    Different Combination test of TCP MSS and MTU // POC of NPCI

    author:     Pavan
    Topology:
                TGA[client] eth1------------------------wan0 ECVA------------eth1 wanem eth2------------ECVB wan0------------------------eth1 TGB[Server]
                  Iperf client                          ========================= tunnel =========================                          Iperf Server
                                                       |***********************    ORCH   ***********************|

    Testcase: Auto MTU Discovery

    Test steps:
                1. The above topology will be used
                2. Configure wan0 label as MPLS1 and wan1 label as INET1 both ECVA and ECVB
                3. Create and Apply BIO
                4. Change the MTU value to 9000 on WANEM ETH1 an ETH2 interfaces
                5. Change the MTU value to 9000 on TGA and TGB  ETH1 interface
                6. Verify tunnel up with MTU 1488

    Supported VXOA version: NA
    Feature:                MTU, TCP MSS
    Keyword:                MTU, TCP MSS
    Category/Group:         tcp_mss_mtu_TE_1234
    """
    def init(self):
        self.client_wan0_mtu = '1500'
        self.server_wan0_mtu = '1500'
        self.expected_tunnel_mtu = [1488]
        self.expected_tcp_mss = '1328'
        self.max_tcp_mss_configured = '1328'
        self.mtu_lan0_tg_wanem_eth1 = 9000
        self.mtu_lan0_tg_wanem_eth2 = 9000
        self.interface_list = ['lan0', 'wan0']



    def test_vxoa_tc_00_tcp_mss_mtu_setup_TE_1234(self):

        self.configureTG()

        self.modifyWanemMtu(self.wanem_session, mtu_list=[self.mtu_lan0_tg_wanem_eth1, self.mtu_lan0_tg_wanem_eth2], interface_list=['eth1', 'eth2'])
        self.modifyTGsMtu(mtu=self.mtu_lan0_tg_wanem_eth1)

        self.interfaceConfig(self.sps[0], self.interface_list[1], self.client_wan0_mtu)
        self.interfaceConfig(self.sps[1], self.interface_list[1], self.server_wan0_mtu, intf_bounce=True)
        self.interfaceConfig(self.sps[0], self.interface_list[0], self.mtu_lan0_tg_wanem_eth1, intf_bounce=True)
        self.interfaceConfig(self.sps[1], self.interface_list[0], self.mtu_lan0_tg_wanem_eth1, intf_bounce=True)

        rest = GmsRest()
        self.step.genStep("############ GET WAN LABELS ###########")
        wanLables = rest.getWANLabels()

        self.step.genStep("############ Check & Create MPLS1 & INET1 Labels on GMS")
        if 'MPLS1' in wanLables:
            self.create_label(type="wan", name="MPLS1")
        elif 'INET1' in wanLables:
            self.create_label(type="wan", name='INET1', active=True, topology=0)

        self.step.genStep("############# SET LABELS MPLS1 to Wan0 & INET1 to Wan1 #############")
        self._add_Lan_WAN_label(interface="wan0", sp=self.sps[0], lable="MPLS1", type="wan")
        # self._add_Lan_WAN_label(interface="wan1", sp=self.sps[0], lable="INET1", type="wan")

        self._add_Lan_WAN_label(interface="wan0", sp=self.sps[1], lable="MPLS1", type="wan")
        # self._add_Lan_WAN_label(interface="wan1", sp=self.sps[1], lable="INET1", type="wan")


        self.step.genStep("################### CREATE AND APPLY BIO - 1 UNDERLAY TUNNEL with MPLS1 LABEL ##########")
        BIOdetail = {'name': "Catchall",
                     'wanPorts': {"primary": ['1'], "backup": []},
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                        "localBreakout": {"primary": [], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,"
                                       "\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail)
        self.applyBIO()
        self.verifyTunnelsUpCount(self.spsessions, 2, loops=30, interval=15, passthroughinclude=False)

        #enable boost and reboot insert code here

        self.step.genStep("################### VERIFY MTU is %s FOR UNDERLAY TUNNELS ON BOTH PEERS ################# " %self.expected_tunnel_mtu)
        self.verifyTunnelMTU(self.spsessions[0],self.ul_tunnel_name[0], self.expected_tunnel_mtu)
        self.verifyTunnelMTU(self.spsessions[1], self.ul_tunnel_name[1], self.expected_tunnel_mtu)

    def tearDown(self):
        self.step.genStep("Testcase TearDown")
        #self.removeBIO()
