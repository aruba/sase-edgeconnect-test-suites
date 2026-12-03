import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.test_907_change_destination_udp_port_from_default_and_verify,
    pytest.mark.VxLAN
]
class Test907ChangeDestinationUdpPortAndVerify(SystemVxoaBGPEVPN,TestCase):
    """
    configure Vxlan (vni, route-targets); ensure the tunnel comes up fine & no errors in the log.
    VXOA-XXXX	Testcase to configure Vxlan
    steps:
    1. Configure VNI with Segement, Firewall Zone and Fallback Role and verify


    Testcases covered:
    1. Change Destination UDP Port from 4789 and verify.

    author: <redacted>
    """

    def test_907_change_destination_udp_port_from_default_and_verify(self):
        self.init()
        self.step.genStep("Configuration on SP")
        self.add_zones(zones=self.zones)
        applianceCliToShell(self.spsessions[0])

        [self.vrfId, self.zoneId] = self.get_seg_zone_id(self.sw0_vrf[0], self.zone_name)
        self.sps_loopback_ip = self.get_loopback_ip(self.sps)

        self.config_Local_Route_On_SP(sp=self.sps[0], subnet=self.sp_static_routes[0], vrf=self.sw0_vrf[0])
        self.config_Routes_On_VRF_On_Switch(session=self.sw_sessions[0], network=self.static_routes[0],
                                            nexthop_intf=self.sw_vxlan_intf[0], vrf=self.sw0_vrf[0])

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
        fabric_id = self.get_Fabric_Id(role=self.roles[-1])
        non_default_udp_port="5123"
        self.step.genStep(f"Change destination UDP port from default 4789 to non-default port {non_default_udp_port} and verify.")
        [self.vrfId, self.new_zoneId] = self.get_seg_zone_id(self.sw0_vrf[0], self.zones[0])

        self.config_Vxlan_On_SP(sp=self.sps[0], vni=self.vni_0[0], seg_name=self.sw0_vrf[0],port=non_default_udp_port)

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
        self.config_Vxlan_On_SP(sp=self.sps[0], vni=self.vni_0[0], seg_name=self.sw0_vrf[0])
        self.clearAllVRInfo(self.sws)


