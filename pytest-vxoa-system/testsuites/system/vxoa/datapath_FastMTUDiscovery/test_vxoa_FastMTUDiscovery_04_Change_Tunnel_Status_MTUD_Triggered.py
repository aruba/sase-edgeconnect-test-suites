import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.FastMTUDiscovery,
    pytest.mark.test_vxoa_FastMTUDiscovery_04_Changing_Tunnel_Status_MTUD_Triggered
]
class TestFastMTUDiscoveryChangeTunnelStatusMTUDTriggered(SystemVxoaFastMTUDiscoveryTemp, FlowsHelpers, TestCase):
    """
    VXOA-63797: Validate if MTUD is triggered on changing the tunnel status
    author: Nithya Veluswamy

    Catagory/Group:SDWAN
    Feature: Fast MTU Discovery
    Supported Version: <redacted-ip>+

    1.Set Tunnel Type as IPSec for Labels MPLS1 & INET1
    2.Set Wanem ETH1 & ETH2 MTU as 1500
    3.Create Overlay & Apply Overlay & Verify Tunnels are up
    4.Verify Fast MTUD in Audit Logs
    5.Verify Underlay Tunnel MTU is 1488
    6.Change Wanem Eth1 & Eth2 MTU as 900 & 900
    7.Flap the Under tunnels
    8.Validate Auto MTUD in Audit Logs
    9.Verify Underlay Tunnel MTU is 896 & 896
    """
    def init(self):
        pass

    def test_vxoa_FastMTUDiscover_Change_Tunnel_Status_MTUD_Triggered(self):

        self.step.genStep("######### SETTING TUNNEL TYPE AS IPSEC UDP ######################")
        self.setTunnelTypeforLables(labels_list=['MPLS1', 'INET1'], tunnel_type='ipsec_udp')

        self.step.genStep("################### SETTING WANEM EGRESS MTU -1500 ###################")
        self.modWanemMtu(self.wanem_session)

        self.step.genStep("################### CREATE AND APPLY BIO - 1 UNDERLAY TUNNEL #############################")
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

        self.step.genStep("########### CHANGING WANEM INTERFACE MTU VALUES - NO FLAP##################")
        self.modWanemMtu(self.wanem_session,mtu_list=[900, 1500, 900],flap=False)

        self.step.genStep("####################### FLAP UNDERLAY TUNNEL ######################")
        self.change_tunnel_state(sp=self.sps[0], tunnel_alias=self.ul_tunnel_name[0], state="down")
        self.change_tunnel_state(sp=self.sps[2], tunnel_alias=self.ul_tunnel_name[1], state="down")
        time.sleep(60)
        self.change_tunnel_state(sp=self.sps[0], tunnel_alias=self.ul_tunnel_name[0], state="up")
        self.change_tunnel_state(sp=self.sps[2], tunnel_alias=self.ul_tunnel_name[1], state="up")
        time.sleep(60)

        self.step.genStep(
            "################### VERIFY FAST MTU DISCOVERY SUCCEEDED MSG IN AUDIT LOG #############################")
        self.verifyMTUDInAuditLogs(peer1_session=self.spsessions[0], peer2_session=self.spsessions[1],
                                   pattern="\"FASTMTUD failed\"", validate=True)
        self.verifyMTUDInAuditLogs(peer1_session=self.spsessions[0], peer2_session=self.spsessions[1],
                                   pattern="\"Auto MTU discovery succeeded\"", validate=True)

        self.step.genStep("################### VERIFY MTU  #############################")
        self.verifyTunnelMTU(self.spsessions[0], self.ul_tunnel_name[0], 896)
        self.verifyTunnelMTU(self.spsessions[1], self.ul_tunnel_name[1], 896)

    def tearDown(self):
        self.step.genStep("Testcase TearDown")
        self.step.genStep("################### SETTING WANEM EGRESS MTU -1500 ###################")
        self.modWanemMtu(self.wanem_session, mtu_list=[1500, 1500, 1500], interface_list=self.wanem_interfaces)
        self.removeBIO()

