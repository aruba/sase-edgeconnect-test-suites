import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.BGP_EVPN,
    pytest.mark.test_13_verify_bgp_outbound_routemap_with_all_src_protocols
]
class Test13VerifyBGPOutboundRouteMapForAllSourceProtocols(SystemVxoaBGPEVPN,TestCase):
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
    1. Test "Deny" SD-WAN fabric routes in the OUTBOUND route-map of evpn-bgp peer; verify appliance doesn't advertise SD-WAN fabric routes across all segments to evpn-bgp peer. (this should applies to all peers that are using same route-map)
    2. Test "Deny" local/static routes in the OUTBOUND route-map of evpn-bgp peer; verify appliance doesn't advertise local/static routes across all segments to evpn-bgp peer. (this should applies to all peers that are using same route-map)
    3. Test "Deny" SD-WAN local/static routes in the OUTBOUND route-map of evpn-bgp peer; verify appliance doesn't advertise "SDWAN local/static" routes across all segments to evpn-bgp peer. (this should applies to all peers that are using same route-map)
    4. Test "Deny" LOCAL BGP routes in the OUTBOUND route-map of evpn-bgp peer; verify appliance doesn't advertise Local bgp learned routes across all segments to evpn-bgp peer. (this should applies to all peers that are using same route-map)
    5. Test "Deny" remote BGP routes in the OUTBOUND route-map of evpn-bgp peer; verify appliance doesn't advertise remote bgp learned routes across all segments to evpn-bgp peer. (this should applies to all peers that are using same route-map)

    author: <redacted>
    """

    def test_13_verify_bgp_outbound_routemap_with_all_src_protocols(self):

        self.step.genStep("Configuration on SP")
        [self.vrfId, self.zoneId] = self.get_seg_zone_id(self.sw0_vrf[0], self.zone_name)
        self.sps_loopback_ip = self.get_loopback_ip(self.sps)
        self.update_bgp_routemap(sp=self.sps[0], src_proto="all", action="permit", dir="out",
                              type="br")
        self.step.genStep("Add route on other SP ex.ECVC appliance on vrf which will be advertised over sdwan fabric and learnt by SP ECVB on respective vrf")
        self.config_Local_Route_On_SP(sp=self.sps[1],subnet=self.sp_static_routes[1],vrf=self.sw0_vrf[0])

        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[0],
                                                expected_subnet=self.sw2_expected_subnet[0],
                                                next_hop=self.sps_loopback_ip[0], origin="B/EV", dist='200',
                                                met=self.def_metric)
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[1],
                                                expected_subnet=self.sw1_expected_subnet[0],
                                                next_hop=self.sps_loopback_ip[0], origin="B/EV", dist='200',
                                                met=self.def_metric)
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[0],
                                                expected_subnet=self.sp_static_routes[1],
                                                next_hop=self.sps_loopback_ip[0], origin="B/EV", dist='200',
                                                met='50')

        self.step.genStep("Verify Deny SD-WAN fabric routes in Outbound route-map of evpn-bgp peer")
        self.update_bgp_routemap(sp=self.sps[0],src_proto=self.rtmap_src_proto['SDWAN-Local'],action="deny", dir="out", type="br")
        self.step.genStep("Verify Appliance doesn't advertise SD-WAN fabric routes across all segments to evpn peer")
        routes = self.get_VRF_Routes_Learned_on_SP(sp=self.sps[0], vrfId=self.vrfId)

        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[0],
                                                expected_subnet=self.sp_static_routes[1],
                                                next_hop=self.sps_loopback_ip[0], origin="B/EV", dist='200',
                                                met='50',learn_route=False)
        self.update_bgp_routemap(sp=self.sps[0], src_proto=self.rtmap_src_proto['SDWAN-Local'], action="permit", dir="out",
                              type="br")

        self.step.genInfo("Deny outbound route map for SDWAN remote BGP routes and verify if the BGP routes learnt over SDWAN are withdrawn")
        self.update_bgp_routemap(sp=self.sps[0], src_proto=self.rtmap_src_proto['SDWAN-BGP'], action="deny", dir="out",
                              type="br")
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[0],
                                                expected_subnet=self.sw2_expected_subnet[0],
                                                next_hop=self.sps_loopback_ip[0], origin="B/EV", dist='200',
                                                met=self.def_metric,learn_route=False)
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[1],
                                                expected_subnet=self.sw1_expected_subnet[0],
                                                next_hop=self.sps_loopback_ip[0], origin="B/EV", dist='200',
                                                met=self.def_metric,learn_route=False)
        self.update_bgp_routemap(sp=self.sps[0], src_proto=self.rtmap_src_proto['SDWAN-BGP'], action="permit", dir="out",
                              type="br")
        self.step.genStep("Add local routes on SP")
        self.config_Local_Route_On_SP(sp=self.sps[0], subnet=self.sp_static_routes[0], vrf=self.sw0_vrf[0])
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[0],
                                                expected_subnet=self.sp_static_routes[0],
                                                next_hop=self.sps_loopback_ip[0], origin="B/EV", dist='200',
                                                met='50')
        self.update_bgp_routemap(sp=self.sps[0], src_proto=self.rtmap_src_proto['Local'], action="deny", dir="out",
                              type="br")
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[0],
                                                expected_subnet=self.sp_static_routes[0],
                                                next_hop=self.sps_loopback_ip[0], origin="B/EV", dist='200',
                                                met='50', learn_route=False)
        self.update_bgp_routemap(sp=self.sps[0], src_proto=self.rtmap_src_proto['Local'], action="permit", dir="out",
                              type="br")
        time.sleep(10)
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[0],
                                                expected_subnet=self.sp_static_routes[0],
                                                next_hop=self.sps_loopback_ip[0], origin="B/EV", dist='200',
                                                met='50')
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[0],
                                                expected_subnet=self.sw2_expected_subnet[0],
                                                next_hop=self.sps_loopback_ip[0], origin="B/EV", dist='200',
                                                met=self.def_metric)
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[1],
                                                expected_subnet=self.sw1_expected_subnet[0],
                                                next_hop=self.sps_loopback_ip[0], origin="B/EV", dist='200',
                                                met=self.def_metric)
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[0],
                                                expected_subnet=self.sp_static_routes[1],
                                                next_hop=self.sps_loopback_ip[0], origin="B/EV", dist='200',
                                                met='50')

    def tearDown(self):
        self.init()
        self.step.genStep("unconfig BGP")
        self.update_bgp_routemap(sp=self.sps[0], src_proto="all", action="permit", dir="out",
                              type="br")
        self.update_bgp_routemap(sp=self.sps[0], src_proto="all", action="permit", dir="in",
                                 type="br")
        self.config_Local_Route_On_SP(sp=self.sps[1], subnet=self.sp_static_routes[1], vrf=self.sw0_vrf[0],add=False)
        self.config_Local_Route_On_SP(sp=self.sps[0], subnet=self.sp_static_routes[0], vrf=self.sw0_vrf[0],add=False)
        self.clearAllVRInfo(self.sws)

