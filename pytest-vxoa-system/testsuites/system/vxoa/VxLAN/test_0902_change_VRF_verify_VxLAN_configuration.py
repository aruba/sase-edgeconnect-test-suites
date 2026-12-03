import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.test_902_change_VRF_and_verify_VxLAN_config,
    pytest.mark.VxLAN,
    pytest.mark.test_mini
]
class Test902ChangeVRFVerifyVxLANConfig(SystemVxoaBGPEVPN,TestCase):
    """
    configure Vxlan (vni, route-targets); ensure the tunnel comes up fine & no errors in the log.
    VXOA-XXXX	Testcase to configure Vxlan
    steps:
    1. Configure VNI with Segement, Firewall Zone and Fallback Role and verify


    Testcases covered:
    1. Change Segment associated with VNI and verify.
    author: <redacted>
    """

    def test_902_change_VRF_and_verify_VxLAN_config(self):
        self.init()
        self.step.genStep("Configuration on SP")

        [self.vrfId, self.zoneId] = self.get_seg_zone_id(self.sw0_vrf[0], self.zone_name)
        self.sps_loopback_ip = self.get_loopback_ip(self.sps)

        self.config_Local_Route_On_SP(sp=self.sps[0], subnet=self.sp_static_routes[0], vrf=self.sw0_vrf[0])
        self.config_Routes_On_VRF_On_Switch(session=self.sw_sessions[0], network=self.static_routes[0],
                                            nexthop_intf=self.sw_vxlan_intf[0], vrf=self.sw0_vrf[0])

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

        self.step.genStep(f"Configure New VRF {self.sw0_vrf[2]} on Switch and SP appliance and enable BGP EVPN on swicth and SP")

        [self.new_vrfId, self.zoneId] = self.get_seg_zone_id(self.sw0_vrf[2], self.zone_name)
        self.config_BGP_On_VRF_SP(sp=self.sps[0], vrf_id=self.new_vrfId, asn=self.sp_asn[0], rt_import=self.rd_2[0][1],
                                  rt_export=self.rd_2[0][0], rtr_id=self.sps[0]["mgmt_addr"])
        self.config_Vrf_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[2], rd_import=self.rd_2[0][0],
                                  rd_export=self.rd_2[0][1])
        self.config_Evpn_On_Switch(session=self.sw_sessions[0], vlan_id=self.sw0_vlan[2], vrf=self.sw0_vrf[2],
                                   vlan_intf_ip=self.sw0_vlan_intf_ip[0],
                                   vlan_intf=self.sw0_vlan_intf[0])

        self.step.genStep(f"Change the VRF associated with VNI {self.vni_0[0]} from vrf {self.sw0_vrf[0]} to new vrf {self.sw0_vrf[2]} on Switch and SP appliance")
        self.config_Vxlan_On_SP(sp=self.sps[0], vni=self.vni_0[0], seg_name=self.sw0_vrf[0],config=False)
        self.config_Vxlan_On_SP(sp=self.sps[0], vni=self.vni_0[0], seg_name=self.sw0_vrf[2])
        self.config_VxLAN_on_Switch(session=self.sw_sessions[0],vni=self.vni_0[0],vrf=self.sw0_vrf[2], src_ip=self.sws_loopback_ip[0])

        self.config_vlan_for_port_access_role_on_switch(session=self.sw_sessions[0],role=self.roles[0], vlanId=self.sw0_vlan[2])
        self.flap_bgp_vrf_config(sp=self.sps[0], vrfId=self.new_vrfId)
        self.step.genStep("Verfiy BGP status")
        self.verify_BGP_State_On_SP(sp=self.sps[0], peerIP=self.sws_loopback_ip[0])
        self.verify_BGP_State_On_Switch(session=self.sw_sessions[0], peerIP=self.sps_loopback_ip[0])
        time.sleep(30)
        self.step.genStep("Verify BGP EVPN learned Routes")
        self.verify_EVPN_Routes_learned_On_SP(sp=self.sps[0], vrfId=self.new_vrfId,
                                              expected_subnet=self.sw0_expected_subnet[0],
                                              learned_from=self.sws_loopback_ip[0], expected_vni=self.vni_0[0])
        self.verify_BGP_EVPN_RT_Table(session=self.spsessions[0], vrfId=self.new_vrfId, vrf=self.sw0_vrf[2], status="Up")

        self.step.genStep("Verify BGP EVPN learned Routes for static routes")
        self.verify_EVPN_Routes_learned_On_SP(sp=self.sps[0], vrfId=self.new_vrfId,
                                              expected_subnet=self.static_routes[0],
                                              learned_from=self.sws_loopback_ip[0], expected_vni=self.vni_0[0],enabled=False)

        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[2],
                                                expected_subnet=self.sp_static_routes[0],
                                                next_hop=self.sps_loopback_ip[0], origin="B/EV", dist='200',
                                                met='50',learn_route=False)

        self.config_Vxlan_On_SP(sp=self.sps[0], vni=self.vni_0[0], seg_name=self.sw0_vrf[2], config=False)
        self.config_Vxlan_On_SP(sp=self.sps[0], vni=self.vni_0[0], seg_name=self.sw0_vrf[0])
        self.config_VxLAN_on_Switch(session=self.sw_sessions[0], vni=self.vni_0[0], vrf=self.sw0_vrf[0],
                                    src_ip=self.sws_loopback_ip[0])
        self.config_vlan_for_port_access_role_on_switch(session=self.sw_sessions[0], role=self.roles[0],
                                                        vlanId=self.sw0_vlan[0])
        self.flap_bgp_vrf_config(sp=self.sps[0], vrfId=self.vrfId)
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
        self.config_Vxlan_On_SP(sp=self.sps[0], vni=self.vni_0[0], seg_name=self.sw0_vrf[2],config=False)
        self.config_Vxlan_On_SP(sp=self.sps[0], vni=self.vni_0[0], seg_name=self.sw0_vrf[0])
        self.config_VxLAN_on_Switch(session=self.sw_sessions[0], vni=self.vni_0[0], vrf=self.sw0_vrf[0],
                                    src_ip=self.sws_loopback_ip[0])
        self.config_vlan_for_port_access_role_on_switch(session=self.sw_sessions[0], role=self.roles[0],
                                                        vlanId=self.sw0_vlan[0])

        self.clearAllVRInfo(self.sws)
