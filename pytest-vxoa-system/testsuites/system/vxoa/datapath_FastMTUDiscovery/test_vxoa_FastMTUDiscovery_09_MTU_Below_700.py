import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.FastMTUDiscovery,
    pytest.mark.test_vxoa_FastMTUDiscovery_09_MTUD_Below_700
]
class TestFastMTUDiscoveryMTUDBelow700(SystemVxoaFastMTUDiscoveryTemp, FlowsHelpers, TestCase):
    """
    VXOA-63802: Validate IPSEC UDP Tunnel MTUD not triggered for MTU below 700
    author: Nithya Veluswamy

    Catagory/Group:SDWAN
    Feature: Fast MTU Discovery
    Supported Version: <redacted-ip>+

    1.Set Tunnel Type as IPSec UDP for Labels MPLS1 & INET1
    2.Set Wanem ETH1 & ETH2 MTU as 699
    3.Create Overlay with 'MPLS1' Label as Primary & Apply Overlay & Verify Tunnels are up
    4.Verify No MTUD in Audit Logs
    5.Verify Underlay Tunnel MTU is 1400
    """
    def init(self):
        pass

    def test_vxoa_FastMTUDiscovery_MTUD_Below_700(self):

        self.step.genStep("######### SETTING TUNNEL TYPE AS IPSEC UDP ######################")
        self.setTunnelTypeforLables(labels_list=['MPLS1', 'INET1'], tunnel_type='ipsec_udp')

        self.step.genStep("################### SETTING WANEM EGRESS MTU - 699 ###################")
        self.modWanemMtu(self.wanem_session,mtu_list=[699, 1500, 699])

        self.step.genStep("################### CREATE AND APPLY BIO - 1 UNDERLAY TUNNEL #############################")
        self.createBIO()
        self.applyBIO()
        self.verifyTunnelsUpCount(self.spsessions, 2, loops=30, interval=15, passthroughinclude=False)

        # self.step.genStep(
        #     "################### VERIFY no MTU messages triggered IN AUDIT LOG #############################")
        #
        # self.verifyMTUDInAuditLogs(peer1_session=self.spsessions[0], peer2_session=self.spsessions[1],
        #                            pattern="MTU", validate=False)

        self.step.genStep("################### VERIFY MTU #############################")
        self.verifyTunnelMTU(self.spsessions[0], self.ul_tunnel_name[0], 1400)
        self.verifyTunnelMTU(self.spsessions[1], self.ul_tunnel_name[1], 1400)

    def tearDown(self):
        self.step.genStep("Testcase TearDown")
        self.step.genStep("################### SETTING WANEM EGRESS MTU -1500 ###################")
        self.modWanemMtu(self.wanem_session, mtu_list=[1500, 1500, 1500], interface_list=self.wanem_interfaces)
        self.removeBIO()

