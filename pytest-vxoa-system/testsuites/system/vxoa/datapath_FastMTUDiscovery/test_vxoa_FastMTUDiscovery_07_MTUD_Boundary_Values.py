import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.FastMTUDiscovery,
    pytest.mark.test_vxoa_FastMTUDiscovery_07_MTUD_Boundary_Values
]
class TestFastMTUDiscoveryMTUDBoundaryValues(SystemVxoaFastMTUDiscoveryTemp, FlowsHelpers, TestCase):
    """
    VXOA-63800: Validate IPSEC UDP Tunnel MTUD with Boundary Values
    author: Nithya Veluswamy

    Catagory/Group:SDWAN
    Feature: Fast MTU Discovery
    Supported Version: <redacted-ip>+

    1.Set Tunnel Type as IPSec UDP for Labels MPLS1 & INET1
    2.Set Wanem ETH1 & ETH2 MTU as 1500
    3.Create Overlay & Apply Overlay & Verify Tunnels are up
    4.Verify Underlay Tunnel MTU is 1488
    5.Change Wanem Eth1 & Eth2 MTU as 700
    6.Verify Underlay Tunnel MTU is 1400
    7.Change Wanem Eth1 & Eth2 MTU as 704
    8.Verify Underlay Tunnel MTU is 704
    9.Change Wanem Eth1 & Eth2 MTU as 1555
    10.Verify Underlay Tunnel MTU is 1400
    """
    def init(self):
        pass

    def test_vxoa_FastMTUDiscovery_MTUD_Boundary_Values(self):

        self.step.genStep("######### SETTING TUNNEL TYPE AS IPSEC UDP ######################")
        self.setTunnelTypeforLables(labels_list=['MPLS1', 'INET1'], tunnel_type='ipsec_udp')

        self.step.genStep("################### SETTING WANEM EGRESS MTU - 1500 ###################")
        self.modWanemMtu(self.wanem_session,mtu_list=[1500, 1500, 1500])

        self.step.genStep("################### CREATE AND APPLY BIO - 1 UNDERLAY TUNNEL #############################")
        self.createBIO()
        self.applyBIO()
        self.verifyTunnelsUpCount(self.spsessions, 2, loops=30, interval=15, passthroughinclude=False)

        self.step.genStep("################### VERIFY MTU #############################")
        self.verifyTunnelMTU(self.spsessions[0], self.ul_tunnel_name[0], 1488)
        self.verifyTunnelMTU(self.spsessions[1], self.ul_tunnel_name[1], 1488)

        self.step.genStep("################### SETTING WANEM EGRESS MTU - 700 & 700 ###################")
        self.modWanemMtu(self.wanem_session, mtu_list=[700, 1500, 700])

        self.step.genStep("################### VERIFY MTU #############################")
        self.verifyTunnelMTU(self.spsessions[0], self.ul_tunnel_name[0], 1400)
        self.verifyTunnelMTU(self.spsessions[1], self.ul_tunnel_name[1], 1400)

        self.step.genStep("################### SETTING WANEM EGRESS MTU - 704 & 704 ###################")
        self.modWanemMtu(self.wanem_session, mtu_list=[704, 1500, 704], flap=False)

        self.step.genStep("####################### FLAP UNDERLAY TUNNEL ######################")
        self.change_tunnel_state(sp=self.sps[0], tunnel_alias=self.ul_tunnel_name[0], state="down")
        self.change_tunnel_state(sp=self.sps[2], tunnel_alias=self.ul_tunnel_name[1], state="down")
        time.sleep(60)
        self.change_tunnel_state(sp=self.sps[0], tunnel_alias=self.ul_tunnel_name[0], state="up")
        self.change_tunnel_state(sp=self.sps[2], tunnel_alias=self.ul_tunnel_name[1], state="up")
        time.sleep(60)

        self.step.genStep("################### VERIFY MTU #############################")
        self.verifyTunnelMTU(self.spsessions[0], self.ul_tunnel_name[0], 704)
        self.verifyTunnelMTU(self.spsessions[1], self.ul_tunnel_name[1], 704)

        self.step.genStep("################### SETTING WANEM EGRESS MTU ###################")
        self.modWanemMtu(self.wanem_session, mtu_list=[1555, 1500, 1555],flap=False)

        self.step.genStep("####################### FLAP UNDERLAY TUNNEL ######################")
        self.change_tunnel_state(sp=self.sps[0], tunnel_alias=self.ul_tunnel_name[0], state="down")
        self.change_tunnel_state(sp=self.sps[2], tunnel_alias=self.ul_tunnel_name[1], state="down")
        time.sleep(60)
        self.change_tunnel_state(sp=self.sps[0], tunnel_alias=self.ul_tunnel_name[0], state="up")
        self.change_tunnel_state(sp=self.sps[2], tunnel_alias=self.ul_tunnel_name[1], state="up")
        time.sleep(60)

        self.step.genStep("################### VERIFY MTU #############################")
        self.verifyTunnelMTU(self.spsessions[0], self.ul_tunnel_name[0], 1488)
        self.verifyTunnelMTU(self.spsessions[1], self.ul_tunnel_name[1], 1488)

    def tearDown(self):
        self.step.genStep("Testcase TearDown")
        self.step.genStep("################### SETTING WANEM EGRESS MTU -1500 ###################")
        self.modWanemMtu(self.wanem_session, mtu_list=[1500, 1500, 1500], interface_list=self.wanem_interfaces)
        self.removeBIO()