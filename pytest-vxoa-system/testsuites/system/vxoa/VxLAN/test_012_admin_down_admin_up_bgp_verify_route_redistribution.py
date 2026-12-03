import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.BGP_EVPN,
    pytest.mark.test_12_admin_down_admin_up_bgp_verify_route_redistribution
]
class Test12AdminDownAdminUpBGPVerifyRouteRedistribution(SystemVxoaBGPEVPN,TestCase):
    """
    configure evpn-bgp peer (vni, route-targets); ensure the evpn peer comes up fine & no errors in the log.
    VXOA-XXXX	Testcase to configure bgp evpn
    steps:
    1. Configure loopback orchestration and loopback intefaces with respective subnets
    2. Configure VxLAN on GMS
    3. Configure BGP and EVPN on SP
    4. Configure route to reach loopback intf of CX switch
    5. Configure VxLAN on switch
    6. Configure BGP EVPN on switch
    7. Configure static route to reach loopback intf of sp on switch

    Testcases covered:
    1. Admin down evpn-bgp peer in "default"; verify appliance removes routes learned from this peer in all segments; moreover, these evpn-bgp learned routes are withdrawn from local routing peers & sdwan fabric peers
    2. Admin up evpn-bgp peer in "default"; verify appliance learns routes  from evpn-bgp peer and installs them in all segments; moreover, these evpn-bgp learned routes are advertised to local routing peers & sdwan fabric peers
    author: <redacted>
    """

    def test_12_admin_down_admin_up_bgp_verify_route_redistribution(self):

        self.step.genStep("Configuration on SP")
        [self.vrfId, self.zoneId] = self.get_seg_zone_id(self.sw1_vrf[0], self.zone_name)
        self.sps_loopback_ip = self.get_loopback_ip(self.sps)
        self.step.genStep(f"Admin Down BGP Peer Config on {self.sps[1]['name']}")
        self.config_BGP_on_SP(sp=self.sps[1], asn=self.sp_asn[1], remote_asn=self.sw_asn[1],
                              neighIP=self.sws_loopback_ip[1], rtr_id=self.sps[1]["mgmt_addr"],admin_status=False)
        self.step.genStep("Verfiy BGP status")
        self.verify_BGP_State_On_SP(sp=self.sps[1], peerIP=self.sws_loopback_ip[1],state="AdminDown")
        self.step.genStep("Verify BGP EVPN learned Routes are withdrawn after BGP disabled")
        self.verify_EVPN_Routes_learned_On_SP(sp=self.sps[1], vrfId=self.vrfId,
                                              expected_subnet=self.sw1_expected_subnet[0],
                                              learned_from=self.sws_loopback_ip[1], expected_vni=self.vni_1[0],
                                              enabled=False)
        self.verify_EVPN_Routes_learned_On_SP(sp=self.sps[0], vrfId=self.vrfId,
                                              expected_subnet=self.sw1_expected_subnet[0],
                                              learned_from=self.sws_loopback_ip[1], expected_vni=self.vni_1[0],
                                              enabled=False)
        self.verify_EVPN_Routes_learned_On_SP(sp=self.sps[2], vrfId=self.vrfId,
                                              expected_subnet=self.sw1_expected_subnet[0],
                                              learned_from=self.sws_loopback_ip[1], expected_vni=self.vni_1[0],
                                              enabled=False)
        self.step.genStep(f"Admin UP BGP Peer Config on {self.sps[1]['name']}")
        self.config_BGP_on_SP(sp=self.sps[1], asn=self.sp_asn[1], remote_asn=self.sw_asn[1],
                              neighIP=self.sws_loopback_ip[1], rtr_id=self.sps[1]["mgmt_addr"])
        self.step.genStep("Verify BGP EVPN Routes are re-advertised and learnt by peers after BGP Admin UP")
        time.sleep(10)
        self.verify_EVPN_Routes_learned_On_SP(sp=self.sps[1], vrfId=self.vrfId,
                                              expected_subnet=self.sw1_expected_subnet[0],
                                              learned_from=self.sws_loopback_ip[1], expected_vni=self.vni_1[0])
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[0], vrfId=self.vrfId,
                                                                 expected_subnet=self.tb_params['TGC1-ETH1'],
                                                                 learned_from=self.tb_params["ECVC-WAN0"])
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[2], vrfId=self.vrfId,
                                                                 expected_subnet=self.tb_params['TGC1-ETH1'],
                                                                 learned_from=self.tb_params["ECVC-WAN0"])




    def tearDown(self):
        self.init()
        self.step.genStep("unconfig BGP")
        self.clearAllVRInfo(self.sws)
