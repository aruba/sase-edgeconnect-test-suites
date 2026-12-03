import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.FastMTUDiscovery,
    pytest.mark.test_vxoa_FastMTUDiscovery_12_Validate_MTUD_BW_Consumption_With_One_WAN_Interface
]
class TestFastMTUDiscoveryValidateMTUDBWConsumptionWithOneWANInterface(SystemVxoaFastMTUDiscoveryTemp, FlowsHelpers,
                                                                       TestCase):
    """
    VXOA-63805: Validate IPSEC UDP Tunnel MTUD is not consuming more than 10% of interface BW,with
    One WAN Deployed interface.
    author: Nithya Veluswamy

    Catagory/Group:SDWAN
    Feature: Fast MTU Discovery
    Supported Version: <redacted-ip>+

    1.SETTING 'Wan0' BW as 4000 Kbps SYSTEM OUT BW 10000
    2.SETTING TUNNEL TYPE AS IPSEC UDP
    3.SETTING WANEM EGRESS MTU -1500
    4.Create Overlay with 'MPLS1' Label as Primary & Apply Overlay & Verify Tunnels are up
    5.Verify Underlay Tunnel MTU is 1500
    6.VERIFY TUNBUG C0 - 8 Tunnels
    7.SETTING 'Wan0' BW as 20000 Kbps and SYSTEM OUT BW as 20000
    8.FLAP Tunnel SP INTERFACE
    9.VERIFY TUNBUG C0 - 40 Tunnels
    10.SETTING 'Wan0' BW as 20000 Kbps and SYSTEM OUT BW as 10000
    11.FLAP Tunnel SP INTERFACE
    12.VERIFY TUNBUG C0 - 20 Tunnels

    """
    def init(self):
        pass


    def test_vxoa_FastMTUDiscovery_Validate_MTUD_BW_Consumption_With_One_WAN_Interface(self):

        self.step.genStep("######### SETTING 'Wan0' BW as 4000 Kbps SYSTEM OUT BW 10000######################")
        self.update_deployment_bw_lic(sp=self.sps[0], interface='wan0', int_out_bw=4000, sys_out_bw=10000)

        self.step.genStep("######### SETTING TUNNEL TYPE AS IPSEC UDP ######################")
        self.setTunnelTypeforLables(labels_list=['MPLS1', 'INET1'], tunnel_type='ipsec_udp')

        self.step.genStep("################### SETTING WANEM EGRESS MTU -1500 ###################")
        self.modWanemMtu(self.wanem_session)

        self.step.genStep("################### CREATE AND APPLY BIO - 1 UNDERLAY TUNNEL #############################")
        BIOdetail = {'name': "Catchall",
                     'wanPorts': {"primary": ['1'], "backup": []},
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                        "localBreakout": {"primary": ["2"], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,"
                                       "\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=BIOdetail)
        self.applyBIO()
        self.verifyTunnelsUpCount(self.spsessions, 2, loops=30, interval=15, passthroughinclude=False)

        self.step.genStep("################### VERIFY MTU is 1488 #############################")
        self.verifyTunnelMTU(self.spsessions[0], self.ul_tunnel_name[0], 1488)
        self.verifyTunnelMTU(self.spsessions[1], self.ul_tunnel_name[1], 1488)

        self.step.genStep("################## VERIFY TUNBUG C0 ##########################")
        self.verifyTunnelsinTunbugC0(self.spsessions[0], exp_max_tunnels=8)

        self.step.genStep("######### SETTING 'Wan0' BW as 20000 Kbps and SYSTEM OUT BW as 20000 ######################")
        self.update_deployment_bw_lic(sp=self.sps[0], interface='wan0', int_out_bw=20000, sys_out_bw=20000)

        # self.step.genStep("#################### FLAP SP INTERFACE ###################")
        # self.flap_sp_interface(self.spsessions[0], 'wan0')

        time.sleep(60)

        self.step.genStep("################## VERIFY TUNBUG C0 ##########################")
        self.verifyTunnelsinTunbugC0(self.spsessions[0], exp_max_tunnels=40)

        self.step.genStep("######## SETTING 'Wan0' BW as 10000 Kbps and SYSTEM OUT BW as 10000 ######################")
        self.update_deployment_bw_lic(sp=self.sps[0], interface='wan0', int_out_bw=10000, sys_out_bw=10000)

        # self.step.genStep("#################### FLAP SP INTERFACE ###################")
        # self.flap_sp_interface(self.spsessions[0], 'wan0')

        time.sleep(60)

        self.step.genStep("################## VERIFY TUNBUG C0 ##########################")
        self.verifyTunnelsinTunbugC0(self.spsessions[0], exp_max_tunnels=20)

    def tearDown(self):
        self.step.genStep("Testcase TearDown")
        self.removeBIO()
