import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.FastMTUDiscovery,
    pytest.mark.test_vxoa_FastMTUDiscovery_06_MTUD_Multiples_of_16
]
class TestFastMTUDiscoveryMTUDMultiplesof16(SystemVxoaFastMTUDiscoveryTemp, FlowsHelpers, TestCase):
    """
    VXOA-63799: Validate AUTO MTU Calculated are Multiples of 16
    author: Nithya Veluswamy

    Catagory/Group:SDWAN
    Feature: Fast MTU Discovery
    Supported Version: <redacted-ip>+

    1.Set Tunnel Type as IPSec for Labels MPLS1 & INET1
    2.Set Wanem ETH1 & ETH2 MTU as 1450 & 1450
    3.Create Overlay & Apply Overlay & Verify Tunnels are up
    4.Verify Underlay Tunnel MTU is 1440 & 1440
    5.Change Wanem Eth1 & Eth2 MTU as 1320 & 1320
    6.Verify Underlay Tunnel MTU is 1312 & 1312
    7.Change Wanem Eth1 & Eth2 MTU as 1233 & 1233
    8.Verify Underlay Tunnel MTU is 1232 & 1232
    9.Change Wanem Eth1 & Eth2 MTU as 1264 & 1264
    10.Verify Underlay Tunnel MTU is 1264 & 1264
    11.Change Wanem Eth1 & Eth2 MTU as 1060 & 1060
    12.Verify Underlay Tunnel MTU is 1056 & 1056
    13.Change Wanem Eth1 & Eth2 MTU as 750 & 750
    14.Verify Underlay Tunnel MTU is 736 & 736
    """
    def init(self):
        pass

    def test_vxoa_FastMTUDiscovery_MTUD_Multiples_of_16(self):

        self.step.genStep("######### SETTING TUNNEL TYPE AS IPSEC UDP ######################")
        self.setTunnelTypeforLables(labels_list=['MPLS1', 'INET1'], tunnel_type='ipsec_udp')

        self.step.genStep("################### SETTING WANEM EGRESS MTU ###################")
        self.modWanemMtu(self.wanem_session, mtu_list=[1450, 1500, 1450])

        self.step.genStep("################### CREATE AND APPLY BIO - 2 UNDERLAY TUNNEL #############################")
        self.createBIO()
        self.applyBIO()
        self.verifyTunnelsUpCount(self.spsessions, 2, loops=30, interval=15, passthroughinclude=False)

        self.step.genStep("################### VERIFY MTU #############################")
        self.verifyTunnelMTU(self.spsessions[0], self.ul_tunnel_name[0], 1440)
        self.verifyTunnelMTU(self.spsessions[1], self.ul_tunnel_name[1], 1440)

        self.step.genStep("################### SETTING WANEM EGRESS MTU - 1320 & 1350 ###################")
        self.modWanemMtu(self.wanem_session,mtu_list=[1320, 1500, 1320])

        self.step.genStep("################### VERIFY MTU #############################")
        self.verifyTunnelMTU(self.spsessions[0], self.ul_tunnel_name[0], 1312)
        self.verifyTunnelMTU(self.spsessions[1], self.ul_tunnel_name[1], 1312)

        self.step.genStep("################### SETTING WANEM EGRESS MTU - 1264 & 1233 ###################")
        self.modWanemMtu(self.wanem_session,mtu_list=[1233, 1500, 1233])

        self.step.genStep("################### VERIFY MTU #############################")
        self.verifyTunnelMTU(self.spsessions[0], self.ul_tunnel_name[0], 1232)
        self.verifyTunnelMTU(self.spsessions[1], self.ul_tunnel_name[1], 1232)

        self.step.genStep("################### SETTING WANEM EGRESS MTU - 1060 & 896 ###################")
        self.modWanemMtu(self.wanem_session, mtu_list=[1060, 1500, 1060])

        self.step.genStep("################### VERIFY MTU #############################")
        self.verifyTunnelMTU(self.spsessions[0], self.ul_tunnel_name[0], 1056)
        self.verifyTunnelMTU(self.spsessions[1], self.ul_tunnel_name[1], 1056)

        self.step.genStep("################### SETTING WANEM EGRESS MTU - 750 & 810 ###################")
        self.modWanemMtu(self.wanem_session, mtu_list=[750, 1500, 750])

        self.step.genStep("################### VERIFY MTU #############################")
        self.verifyTunnelMTU(self.spsessions[0], self.ul_tunnel_name[0], 736)
        self.verifyTunnelMTU(self.spsessions[1], self.ul_tunnel_name[1], 736)

    def tearDown(self):
        self.step.genStep("Testcase TearDown")
        self.step.genStep("################### SETTING WANEM EGRESS MTU -1500 ###################")
        self.modWanemMtu(self.wanem_session, mtu_list=[1500, 1500, 1500], interface_list=self.wanem_interfaces)
        self.removeBIO()




