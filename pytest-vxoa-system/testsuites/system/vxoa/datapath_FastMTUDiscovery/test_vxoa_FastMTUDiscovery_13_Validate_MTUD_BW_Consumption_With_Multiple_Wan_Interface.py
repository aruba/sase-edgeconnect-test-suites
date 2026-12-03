import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_shaping_limits_temp import *

pytestmark = [
    pytest.mark.FastMTUDiscovery,
    pytest.mark.test_vxoa_FastMTUDiscovery_13_Validate_MTUD_BW_Consumption_With_Multiple_WAN_Interface
]
class TestFastMTUDiscoveryValidateMTUDBWConsumptionWithMultipleWANInterface(SystemVxoaFastMTUDiscoveryTemp,
                                                                            FlowsHelpers, TestCase):
    """
    VXOA-63806: Validate IPSEC UDP Tunnel MTUD is not consuming more than 10% of interface BW,with
    Multiple WAN Deployed interface.
    author: Nithya Veluswamy

    Catagory/Group:SDWAN
    Feature: Fast MTU Discovery
    Supported Version: <redacted-ip>+

    1.SETTING Wan0 BW 4000kbps,Wan1 BW 1000kbps,SYSTEM OUT BW 10000kbps
    2.SETTING TUNNEL TYPE AS IPSEC UDP
    3.SETTING WANEM EGRESS MTU -1500
    4.Create Overlay with 'MPLS1' Label as Primary & Apply Overlay & Verify Tunnels are up
    5.Verify Underlay Tunnel MTU is 1500
    6.VERIFY TUNBUG C0 - 2 Tunnels
    7.SETTING 'Wan0' BW as 10000 Kbps & 'Wan1' BW as 20000 System out BW as 20000
    8.FLAP Tunnel SP INTERFACE
    9.VERIFY TUNBUG C0 - 20 Tunnels
    10.SETTING 'Wan0' BW 10000 Kbps,'Wan1' BW 20000kbps System out BW as 8000
    11.FLAP Tunnel SP INTERFACE
    12.VERIFY TUNBUG C0 - 16 Tunnels

    """
    def init(self):
        pass


    def test_vxoa_FastMTUDiscovery_Validate_MTUD_BW_Consumption_With_Multiple_WAN_Interface(self):

        self.step.genStep("########### SETTING Wan0 BW 4000kbps,Wan1 BW 1000kbps,SYSTEM OUT BW 10000kbps #############")

        self.update_deployment_bw_lic(sp=self.sps[0], interface='wan0', int_out_bw=4000, sys_out_bw=10000)
        self.update_deployment_bw_lic(sp=self.sps[0], interface='wan1', int_out_bw=1000, sys_out_bw=10000)

        self.step.genStep("############## SETTING TUNNEL TYPE AS IPSEC UDP ######################")
        self.setTunnelTypeforLables(labels_list=['MPLS1', 'INET1'], tunnel_type='ipsec_udp')

        self.step.genStep("################### SETTING WANEM EGRESS MTU -1500 ###################")
        self.modWanemMtu(self.wanem_session)

        self.step.genStep("################### CREATE AND APPLY BIO - 2 UNDERLAY TUNNEL #############################")
        self.createBIO()
        self.applyBIO()
        self.verifyTunnelsUpCount(self.spsessions, 2, loops=30, interval=15, passthroughinclude=False)

        self.step.genStep("################### VERIFY MTU is 1488 #############################")
        self.verifyTunnelMTU(self.spsessions[0], self.ul_tunnel_name[0], 1488)
        self.verifyTunnelMTU(self.spsessions[1], self.ul_tunnel_name[1], 1488)

        time.sleep(20)

        self.step.genStep("################## VERIFY TUNBUG C0 ##########################")
        self.verifyTunnelsinTunbugC0(self.spsessions[0], exp_max_tunnels=2)

        self.step.genStep("######### SETTING 'Wan0' BW as 10000 Kbps & 'Wan1' BW as 20000 System out BW as 20000 ####")
        self.update_deployment_bw_lic(sp=self.sps[0], interface='wan0', int_out_bw=10000, sys_out_bw=20000)
        self.update_deployment_bw_lic(sp=self.sps[0], interface='wan1', int_out_bw=20000, sys_out_bw=20000)

        self.step.genStep("#################### FLAP SP INTERFACE ###################")
        self.flap_sp_interface(self.spsessions[0], 'wan0')
        self.flap_sp_interface(self.spsessions[0], 'wan1')

        time.sleep(60)

        self.step.genStep("################## VERIFY TUNBUG C0 ##########################")
        self.verifyTunnelsinTunbugC0(self.spsessions[0], exp_max_tunnels=20)

        self.step.genStep(
            "######### SETTING 'Wan0' BW 8000 Kbps,'Wan1' BW 8000kbps System out BW as 8000 ##################")
        self.update_deployment_bw_lic(sp=self.sps[0], interface='wan0', int_out_bw=8000, sys_out_bw=8000)
        self.update_deployment_bw_lic(sp=self.sps[0], interface='wan1', int_out_bw=8000, sys_out_bw=8000)

        self.step.genStep("#################### FLAP SP INTERFACE ###################")
        self.flap_sp_interface(self.spsessions[0], 'wan0')
        self.flap_sp_interface(self.spsessions[0], 'wan1')

        time.sleep(60)

        self.step.genStep("################## VERIFY TUNBUG C0 ##########################")
        self.verifyTunnelsinTunbugC0(self.spsessions[0], exp_max_tunnels=16)

    def tearDown(self):
        self.step.genStep("Testcase TearDown")
        self.removeBIO()
