import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.FastMTUDiscovery,
    pytest.mark.test_vxoa_FastMTUDiscovery_01_Validate_Over_IPSecUDP
]
class TestFastMTUDiscoveryValidateOverIPSecUDP(SystemVxoaFastMTUDiscoveryTemp, FlowsHelpers, TestCase):
    """
    VXOA-63794 :Validate FastMTUDiscovery with One and Two IPSec UDP Tunnel.
    author: Nithya Veluswamy

    Catagory/Group:SDWAN
    Feature: Fast MTU Discovery
    Supported Version: <redacted-ip>+

    1.Set Tunnel Type as IPSec UDP for Labels MPLS1 & INET1
    2.Set Wanem ETH1 & ETH2 MTU as 1500
    3.Create Overlay with 'MPLS1' Label as Primary & Apply Overlay & Verify Tunnels are up
    4.Verify Fast MTUD in Audit Logs
    5.Verify Underlay Tunnel MTU is 1488
    6.Create Overlay with 'MPLS1' & 'INET1' Label as Primary & Apply Overlay & Verify Tunnels are up
    7.Verify Fast MTUD in Audit Logs
    8.Verify Underlay Tunnel MTU is 1488
    """
    def init(self):
        pass

    def test_vxoa_FastMTUDiscovery_Validate_Over_IPSecUDP(self):

        self.step.genStep("######### SETTING TUNNEL TYPE AS IPSEC UDP ######################")
        self.setTunnelTypeforLables(labels_list=['MPLS1', 'INET1'], tunnel_type='ipsec_udp')

        self.step.genStep("################### SETTING WANEM EGRESS MTU - 1500 ###################")
        self.modWanemMtu(self.wanem_session, mtu_list=[1500, 1500, 1500])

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

        self.step.genStep("############## VERIFY FAST MTU DISCOVERY SUCCEEDED MSG IN AUDIT LOG IN BOTH PEERS #########")

        self.verifyMTUDInAuditLogs(peer1_session=self.spsessions[0],peer2_session=self.spsessions[1],
                                    pattern="\"Auto FASTMTU discovery succeeded\"", validate=True)

        self.step.genStep("################### VERIFY MTU is 1488 FOR UNDERLAY TUNNELS ON BOTH PEERS #################")
        self.verifyTunnelMTU(self.spsessions[0],self.ul_tunnel_name[0], 1488)
        self.verifyTunnelMTU(self.spsessions[1], self.ul_tunnel_name[1], 1488)

        """######### Validate with 2 Underlay Tunnels  ###################"""

        self.step.genStep("############### CREATE AND APPLY BIO - 2 UNDERLAY TUNNELS with MPLS1 INET1 LABEL ##########")
        self.createBIO()  # By Default BIO is created with two labels MPLS1 & INET1
        self.applyBIO()
        self.verifyTunnelsUpCount(self.spsessions, 2, loops=30, interval=15, passthroughinclude=False)

        self.step.genStep("########### VERIFY FAST MTU DISCOVERY SUCCEEDED MSG IN AUDIT LOG IN BOTH PEERS ############")
        self.verifyMTUDInAuditLogs(peer1_session=self.spsessions[0],peer2_session=self.spsessions[1],
                                   pattern="\"Auto FASTMTU discovery succeeded\"", validate=True)

        self.step.genStep("################### VERIFY MTU is 1488 FOR BOTH UNDERLAY TUNNELS ON BOTH PEERS ############")
        self.verifyTunnelMTU(self.spsessions[0], self.ul_tunnel_name[0], 1488)
        self.verifyTunnelMTU(self.spsessions[1], self.ul_tunnel_name[1], 1488)
        self.verifyTunnelMTU(self.spsessions[0], self.ul_tunnel_name[2], 1488)
        self.verifyTunnelMTU(self.spsessions[1], self.ul_tunnel_name[3], 1488)

    def tearDown(self):
        self.step.genStep("Testcase TearDown")
        self.removeBIO()