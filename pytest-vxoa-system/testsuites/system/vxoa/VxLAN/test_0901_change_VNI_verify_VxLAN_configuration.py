import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.test_901_change_VNI_and_verify_VxLAN_config,
    pytest.mark.VxLAN,
    pytest.mark.test_mini
]
class Test901ChangeVNIVerifyVxLANConfig(SystemVxoaBGPEVPN,TestCase):
    """
    configure Vxlan (vni, route-targets); ensure the tunnel comes up fine & no errors in the log.
    VXOA-XXXX	Testcase to configure Vxlan
    steps:
    1. Configure VNI with Segement, Firewall Zone and Fallback Role and verify


    Testcases covered:
    1. Change VNI associated with Segment, Firewall Zone and Fallback Role and verify.
    author: <redacted>
    """

    def test_901_change_VNI_and_verify_VxLAN_config(self):
        self.init()
        self.step.genStep("Configuration on SP")

        [self.vrfId, self.zoneId] = self.get_seg_zone_id(self.sw0_vrf[0], self.zone_name)
        self.sps_loopback_ip = self.get_loopback_ip(self.sps)

        self.config_Local_Route_On_SP(sp=self.sps[0], subnet=self.sp_static_routes[0], vrf=self.sw0_vrf[0])
        self.config_Routes_On_VRF_On_Switch(session=self.sw_sessions[0], network=self.static_routes[0],
                                            nexthop_intf=self.sw_vxlan_intf[0], vrf=self.sw0_vrf[0])

        self.step.genStep("Configuration on sw")
        vxlan_parsed_output= self.parse_VxLAN_Interface_Output(session=self.sw_sessions[0])
        vni_id= self.get_VNI_by_VRF(parsed_output=vxlan_parsed_output,vrf=self.sw0_vrf[0])
        if vni_id != None:
            self.step.genInfo(f"VRF {self.sw0_vrf[0]} is associated with VNI {vni_id} so remove it to add it as part of new vni")
            self.remove_VRF_from_VNI(session=self.sw_sessions[0], vrf=self.sw0_vrf[0],vni_id=vni_id)

        self.step.genStep("Change VNI associated with Segment, Firewall Zone and Fallback Role and verify.")
        new_vni = '5000'
        self.config_Vxlan_On_SP(sp=self.sps[0], vni=new_vni, seg_name=self.sw0_vrf[0])
        self.config_VxLAN_on_Switch(session=self.sw_sessions[0], vni=new_vni, vrf=self.sw0_vrf[0],
                                    src_ip=self.sws_loopback_ip[0])

        self.step.genStep("Verfiy BGP status")
        self.verify_BGP_State_On_SP(sp=self.sps[0], peerIP=self.sws_loopback_ip[0])
        self.verify_BGP_State_On_Switch(session=self.sw_sessions[0], peerIP=self.sps_loopback_ip[0])
        time.sleep(30)
        self.step.genStep("Verify BGP EVPN learned Routes")
        self.verify_EVPN_Routes_learned_On_SP(sp=self.sps[0], vrfId=self.vrfId,
                                              expected_subnet=self.sw0_expected_subnet[0],
                                              learned_from=self.sws_loopback_ip[0], expected_vni=new_vni)
        self.verify_BGP_EVPN_RT_Table(session=self.spsessions[0], vrfId=self.vrfId, vrf=self.sw0_vrf[0], status="Up")

        self.step.genStep("Verify BGP EVPN learned Routes for static routes")
        self.verify_EVPN_Routes_learned_On_SP(sp=self.sps[0], vrfId=self.vrfId,
                                              expected_subnet=self.static_routes[0],
                                              learned_from=self.sws_loopback_ip[0], expected_vni=new_vni)

        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[0],
                                                expected_subnet=self.sp_static_routes[0],
                                                next_hop=self.sps_loopback_ip[0], origin="B/EV", dist='200',
                                                met='50')

        routes = self.parse_bgp_l2vpn_evpn_route_type_5(session=self.sw_sessions[0], prefix=self.sp_static_routes[0],
                                                        metric='50', vni=new_vni, asn=self.sp_asn[0])

        vxlan_parsed_output = self.parse_VxLAN_Interface_Output(session=self.sw_sessions[0])
        vni_id = self.get_VNI_by_VRF(parsed_output=vxlan_parsed_output, vrf=self.sw0_vrf[0])
        if vni_id != None:
            self.step.genInfo(
                f"VRF {self.sw0_vrf[0]} is associated with VNI {vni_id} so remove it to add it as part of new vni")
            self.remove_VRF_from_VNI(session=self.sw_sessions[0], vrf=self.sw0_vrf[0], vni_id=vni_id)
        self.config_Vxlan_On_SP(sp=self.sps[0], vni=self.vni_0[0], seg_name=self.sw0_vrf[0])
        self.config_VxLAN_on_Switch(session=self.sw_sessions[0], vni=self.vni_0[0], vrf=self.sw0_vrf[0],
                                    src_ip=self.sws_loopback_ip[0])

        self.step.genStep("Verfiy BGP status")
        self.verify_BGP_State_On_SP(sp=self.sps[0], peerIP=self.sws_loopback_ip[0])
        self.verify_BGP_State_On_Switch(session=self.sw_sessions[0], peerIP=self.sps_loopback_ip[0])
        time.sleep(30)
        self.step.genStep("Verify BGP EVPN learned Routes")
        self.verify_EVPN_Routes_learned_On_SP(sp=self.sps[0], vrfId=self.vrfId,
                                              expected_subnet=self.sw0_expected_subnet[0],
                                              learned_from=self.sws_loopback_ip[0], expected_vni=self.vni_0[0])
        self.verify_BGP_EVPN_RT_Table(session=self.spsessions[0], vrfId=self.vrfId, vrf=self.sw0_vrf[0], status="Up")

        self.step.genStep("Verify BGP EVPN learned Routes for static routes")
        self.verify_EVPN_Routes_learned_On_SP(sp=self.sps[0], vrfId=self.vrfId,
                                              expected_subnet=self.static_routes[0],
                                              learned_from=self.sws_loopback_ip[0], expected_vni=self.vni_0[0])

        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[0],
                                                expected_subnet=self.sp_static_routes[0],
                                                next_hop=self.sps_loopback_ip[0], origin="B/EV", dist='200',
                                                met='50')

        routes = self.parse_bgp_l2vpn_evpn_route_type_5(session=self.sw_sessions[0], prefix=self.sp_static_routes[0],
                                                        metric='50', vni=self.vni_0[0], asn=self.sp_asn[0])


    def tearDown(self):
        self.init()
        self.step.genStep("Teardown")
        vxlan_parsed_output = self.parse_VxLAN_Interface_Output(session=self.sw_sessions[0])
        vni_id = self.get_VNI_by_VRF(parsed_output=vxlan_parsed_output, vrf=self.sw0_vrf[0])
        if vni_id != None:
            self.step.genInfo(
                f"VRF {self.sw0_vrf[0]} is associated with VNI {vni_id} so remove it to add it as part of new vni")
            self.remove_VRF_from_VNI(session=self.sw_sessions[0], vrf=self.sw0_vrf[0], vni_id=vni_id)
        self.config_Vxlan_On_SP(sp=self.sps[0], vni=self.vni_0[0], seg_name=self.sw0_vrf[0])
        self.config_VxLAN_on_Switch(session=self.sw_sessions[0], vni=self.vni_0[0], vrf=self.sw0_vrf[0],
                                    src_ip=self.sws_loopback_ip[0])
        self.clearAllVRInfo(self.sws)


