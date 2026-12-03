import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_loopback import SystemVxoaVRFLoopback

pytestmark = [
    pytest.mark.FastMTUDiscovery,
    pytest.mark.test_vxoa_FastMTUDiscovery_10_Disable_Auto_MTUD
]
class TestFastMTUDiscoveryDisableAutoMTUD(SystemVxoaFastMTUDiscoveryTemp, FlowsHelpers, TestCase):
    """
    VXOA-63803: Validate IPSEC UDP tunnel MTUD with disable and enable Auto MTUD
    author: Nithya Veluswamy

    Catagory/Group:SDWAN
    Feature: Fast MTU Discovery
    Supported Version: <redacted-ip>+

    1.Set Tunnel Type as IPSec UDP for Labels MPLS1 & INET1
    2.Set Wanem ETH1 & ETH2 MTU as 800 800
    3.Create Overlay with 'MPLS1' Label as Primary & Apply Overlay & Verify Tunnels are up
    4.Verify Auto MTUD in Audit Logs
    5.Verify Underlay Tunnel MTU is 800
    6.Disable Auto MTUD on both peers and set MTU 1060
    7.Verify Underlay Tunnel MTU is 1060
    8.Enable Auto MTUD on both peers
    9.Verify Auto MTUD in Audit Logs is 800
    """
    def init(self):
        pass

    def test_vxoa_FastMTUDiscovery_Disable_Auto_MTUD(self):

        self.step.genStep("######### SETTING TUNNEL TYPE AS IPSEC UDP ######################")
        self.setTunnelTypeforLables(labels_list=['MPLS1', 'INET1'], tunnel_type='ipsec_udp')

        self.step.genStep("################### SETTING WANEM EGRESS MTU ###################")
        self.modWanemMtu(self.wanem_session,mtu_list=[800, 1500, 800])

        self.step.genStep("################### CREATE AND APPLY BIO - 1 UNDERLAY TUNNEL #############################")
        self.createBIO()
        self.applyBIO()
        self.verifyTunnelsUpCount(self.spsessions, 2, loops=30, interval=15, passthroughinclude=False)

        self.step.genStep(
            "################### VERIFY FAST MTU DISCOVERY FAILED & AUTO MTUD SUCCEEDED MSG IN AUDIT LOG ############")
        self.verifyMTUDInAuditLogs(peer1_session=self.spsessions[0], peer2_session=self.spsessions[1],
                                   pattern="\"FASTMTUD failed\"", validate=True)
        self.verifyMTUDInAuditLogs(peer1_session=self.spsessions[0], peer2_session=self.spsessions[1],
                                   pattern="\"Auto MTU discovery succeeded\"", validate=True)

        self.step.genStep("################### VERIFY MTU #############################")
        self.verifyTunnelMTU(self.spsessions[0], self.ul_tunnel_name[0], 800)
        self.verifyTunnelMTU(self.spsessions[1], self.ul_tunnel_name[1], 800)

        #DISABLE AUTO MTUD

        self.step.genStep("################ DISABLE AUTO MTUD and SET A STATIC VALUE 1060 ################")
        self.EnableDisableAutoMTUD(label='MPLS1', action='disable', mtu=1060)

        time.sleep(30)

        self.verifyTunnelsUpCount(self.spsessions, 2, loops=30, interval=15, passthroughinclude=False)
        self.step.genStep("################### VERIFY MTU is 1060 #############################")
        self.verifyTunnelMTU(self.spsessions[0], self.ul_tunnel_name[0], 1060)
        self.verifyTunnelMTU(self.spsessions[1], self.ul_tunnel_name[1], 1060)

        #ENABLE AUTO MTUD
        self.step.genStep("################ ENABLE AUTO MTUD  ################")
        self.EnableDisableAutoMTUD(label='MPLS1', action='enable')

        self.flap_sp_interface(self.spsessions[0], 'wan0')
        time.sleep(30)

        self.step.genStep("################### VERIFY MTU is 800 #############################")
        self.verifyTunnelMTU(self.spsessions[0], self.ul_tunnel_name[0], 800)
        self.verifyTunnelMTU(self.spsessions[1], self.ul_tunnel_name[1], 800)

    def tearDown(self):
        self.step.genStep("Testcase TearDown")
        self.step.genStep("################ ENABLE AUTO MTUD  ################")
        self.EnableDisableAutoMTUD(label='MPLS1', action='enable')
        self.step.genStep("################### SETTING WANEM EGRESS MTU -1500 ###################")
        self.modWanemMtu(self.wanem_session, mtu_list=[1500, 1500, 1500], interface_list=self.wanem_interfaces)
        self.removeBIO()