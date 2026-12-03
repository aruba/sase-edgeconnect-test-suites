import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.FastMTUDiscovery,
    pytest.mark.test_vxoa_FastMTUDiscovery_05_Changing_MTU_Post_MTUD_IPSecUDP
]
class TestFastMTUDiscoveryChangeMTUPosttMTUDIPSecUDP(SystemVxoaFastMTUDiscoveryTemp, FlowsHelpers, TestCase):
    """
    VXOA-63798: Validate Change MTU after IPSec UDP Tunnel MTU Discovery
    author: Nithya Veluswamy

    Catagory/Group:SDWAN
    Feature: Fast MTU Discovery
    Supported Version: <redacted-ip>+

    1.Set Tunnel Type as IPSec for Labels MPLS1 & INET1
    2.Set Wanem ETH1 & ETH2 MTU as 1500
    3.Create Overlay & Apply Overlay & Verify Tunnels are up
    4.Verify Fast MTUD in Audit Logs
    5.Verify Underlay Tunnel MTU is 1488
    6.Change Wanem Eth1 & Eth2 MTU as 1300 & 1300
    8.Validate Auto MTUD in Audit Logs
    7.Verify Underlay Tunnel MTU is 1296 & 1296
    """
    def init(self):
        pass

    def test_vxoa_FastMTUDiscover_changing_MTU_post_MTUD_IPSecUDP(self):

        self.step.genStep("######### SETTING TUNNEL TYPE AS IPSEC UDP ######################")
        self.setTunnelTypeforLables(labels_list=['MPLS1', 'INET1'], tunnel_type='ipsec_udp')

        self.step.genStep("################### SETTING WANEM EGRESS MTU -1500 ###################")
        self.modWanemMtu(self.wanem_session)

        self.step.genStep("################### CREATE AND APPLY BIO - 2 UNDERLAY TUNNEL #############################")
        self.createBIO()
        self.applyBIO()
        self.verifyTunnelsUpCount(self.spsessions, 2, loops=30, interval=15, passthroughinclude=False)

        self.step.genStep(
            "################### VERIFY FAST MTU DISCOVERY SUCCEEDED MSG IN AUDIT LOG #############################")

        self.verifyMTUDInAuditLogs(peer1_session=self.spsessions[0], peer2_session=self.spsessions[1],
                                   pattern="\"Auto FASTMTU discovery succeeded\"", validate=True)

        self.step.genStep("################### VERIFY MTU is 1488 #############################")
        self.verifyTunnelMTU(self.spsessions[0], self.ul_tunnel_name[0], 1488)
        self.verifyTunnelMTU(self.spsessions[1], self.ul_tunnel_name[1], 1488)
        self.verifyTunnelMTU(self.spsessions[0], self.ul_tunnel_name[2], 1488)
        self.verifyTunnelMTU(self.spsessions[1], self.ul_tunnel_name[3], 1488)

        self.step.genStep("################## CHANGING WANEM EGRESS MTU to 1300 ####################")
        self.modWanemMtu(self.wanem_session, mtu_list=[1300, 1500, 1300])

        self.step.genStep("#################### FLAP SP INTERFACE ###################")
        self.flap_sp_interface(spsession=self.spsessions[0], interface='wan0')

        self.step.genStep(
            "################### VERIFY FAST MTU DISCOVERY FAILED & AUTO MTUD SUCCEEDED MSG IN AUDIT LOG ############")
        self.verifyMTUDInAuditLogs(peer1_session=self.spsessions[0], peer2_session=self.spsessions[1],
                                   pattern="\"FASTMTUD failed\"", validate=True)
        self.verifyMTUDInAuditLogs(peer1_session=self.spsessions[0], peer2_session=self.spsessions[1],
                                   pattern="\"Auto MTU discovery succeeded\"", validate=True)

        self.step.genStep("################### VERIFY MTU is 1296 #############################")
        self.verifyTunnelMTU(self.spsessions[0], self.ul_tunnel_name[0], 1296)
        self.verifyTunnelMTU(self.spsessions[1], self.ul_tunnel_name[1], 1296)


    def tearDown(self):
        self.step.genStep("Testcase TearDown")
        self.step.genStep("################### SETTING WANEM EGRESS MTU -1500 ###################")
        self.modWanemMtu(self.wanem_session, mtu_list=[1500, 1500, 1500], interface_list=self.wanem_interfaces)
        self.removeBIO()

