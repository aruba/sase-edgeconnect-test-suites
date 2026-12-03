import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.BGP_EVPN,
    pytest.mark.test_17_verify_bgp_inbound_routemap_for_bgp_evpn_routes
]
class Test17VerifyBGPInboundRouteMapForBGPEVPNRoutes(SystemVxoaBGPEVPN,TestCase):
    """
    configure evpn-bgp peer (vni, route-targets); ensure the evpn peer comes up fine & no errors in the log.

    "Note: This testcase is assumed with the BGP and VxLAN is up and routes are learnt on ECVB and ECVD, if not run setup, tc01 and tc03"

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
    1. Inbound route-map for evpn-bgp peer; test & verify match:prefix
    2. Inbound route-map for evpn-bgp peer; test & verify match:bgp communities
    3. Inbound route-map for evpan-bgp peer: test & verify match:prefix; set:metric
    4. Inbound route-map for evpan-bgp peer: test & verify match:prefix; action:deny
    5. Once the routes are learned from evpn-bgp peer & are installed in routes table;
       make changes to evpn-bgp peer inbound route-map and verify non-effected routes are still installed in subnet table

    author: <redacted>
    """

    def test_17_verify_bgp_inbound_routemap_for_bgp_evpn_routes(self):

        self.step.genStep("Configuration on SP")
        [self.vrfId, self.zoneId] = self.get_seg_zone_id(self.sw0_vrf[0], self.zone_name)
        self.sps_loopback_ip = self.get_loopback_ip(self.sps)
        self.update_bgp_routemap(sp=self.sps[0], src_proto="all", action="permit", dir="in", type="br", bgp_lcl_pref="100")

        self.verify_EVPN_Routes_learned_On_SP(sp=self.sps[0], vrfId=self.vrfId,
                                              expected_subnet=self.sw0_expected_subnet[0],
                                              learned_from=self.sws_loopback_ip[0], expected_vni=self.vni_0[0])
        self.verify_EVPN_Routes_learned_On_SP(sp=self.sps[2], vrfId=self.vrfId,
                                              expected_subnet=self.sw2_expected_subnet[0],
                                              learned_from=self.sws_loopback_ip[2], expected_vni=self.vni_2[0])
        self.step.genInfo("Verfy that directly connected TG route is learnt from switch by "
                          "ECVB and ECVD is reshared over sdwan to ECVB and ECVD on respective VRF")
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[0], vrfId=self.vrfId,
                                                                 expected_subnet=self.sw2_expected_subnet[0],
                                                                 learned_from=self.tb_params["ECVD-WAN1"])
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[2], vrfId=self.vrfId,
                                                                 expected_subnet=self.sw0_expected_subnet[0],
                                                                 learned_from=self.tb_params["ECVB-WAN1"])
        self.step.genInfo("Verfy that route is learnt by "
                          "ECVB and ECVD over sdwan is shared with switch on respective VRF")
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[0],
                                                expected_subnet=self.sw2_expected_subnet[0],
                                                next_hop=self.sps_loopback_ip[0], origin="B/EV", dist='200')
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[2], vrf=self.sw0_vrf[0],
                                                expected_subnet=self.sw0_expected_subnet[0],
                                                next_hop=self.sps_loopback_ip[2], origin="B/EV", dist='200')
        self.step.genStep("Verify metric and prefix for BGP learned routes inbound route-map of evpn-bgp peer")
        self.update_bgp_routemap(sp=self.sps[0], dir="in", src_proto=self.rtmap_src_proto['BGP'],
                                 prefix=self.sw0_expected_subnet[0], metric='190', bgp_lcl_pref="100")

        self.verify_EVPN_Routes_learned_On_SP(sp=self.sps[0], vrfId=self.vrfId,
                                              expected_subnet=self.sw0_expected_subnet[0],
                                              learned_from=self.sws_loopback_ip[0], expected_vni=self.vni_0[0],metric='190')
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[2], vrfId=self.vrfId,
                                                                 expected_subnet=self.sw0_expected_subnet[0],
                                                                 learned_from=self.tb_params["ECVB-WAN1"],metric='190')
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[2], vrf=self.sw0_vrf[0],
                                                expected_subnet=self.sw0_expected_subnet[0],
                                                next_hop=self.sps_loopback_ip[2], origin="B/EV", dist='200',
                                                met='190')
        routes = self.parse_bgp_l2vpn_evpn_route_type_5(session=self.sw_sessions[2],prefix=self.sw0_expected_subnet[0],
                                                        metric='190',vni=self.vni_2[0],asn=self.sp_asn[2])

        self.step.genStep("Verify Deny for src_proto BGP Inbound route-map of evpn-bgp peer")
        self.update_bgp_routemap(sp=self.sps[0], dir="in", src_proto=self.rtmap_src_proto['BGP'],
                                 prefix=self.sw0_expected_subnet[0], action="deny", bgp_lcl_pref="100")

        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[2], vrf=self.sw0_vrf[0],
                                                expected_subnet=self.sw0_expected_subnet[0],
                                                next_hop=self.sps_loopback_ip[2], origin="B/EV", dist='200',
                                                learn_route=False)
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[2], vrfId=self.vrfId,
                                                                 expected_subnet=self.sw0_expected_subnet[0],
                                                                 learned_from=self.tb_params["ECVB-WAN1"],
                                                                 metric='190',learn_routes=False)
        self.step.genStep("Verify BGP Inbound routmap by changing local preference value for BGP EVPN Route")
        self.update_bgp_routemap(sp=self.sps[0], dir="in", src_proto=self.rtmap_src_proto['BGP'],
                                 action="permit", prefix=self.sw0_expected_subnet[0], bgp_lcl_pref="200")
        self.verify_EVPN_Routes_learned_On_SP(sp=self.sps[0], vrfId=self.vrfId,
                                              expected_subnet=self.sw0_expected_subnet[0],
                                              learned_from=self.sws_loopback_ip[0], expected_vni=self.vni_0[0])
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[2], vrfId=self.vrfId,
                                                                 expected_subnet=self.sw0_expected_subnet[0],
                                                                 learned_from=self.tb_params["ECVB-WAN1"])
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[2], vrf=self.sw0_vrf[0],
                                                expected_subnet=self.sw0_expected_subnet[0],
                                                next_hop=self.sps_loopback_ip[2], origin="B/EV", dist='200')
        self.step.genStep("Once the routes are learned from evpn-bgp peer & are installed in routes table;"
                          " make changes to evpn-bgp peer inbound route-map and verify non-effected routes are still installed in subnet table")
        self.step.genInfo("Verify that other routes learnt form SDWAN-Fabric over BGP is not impacted with local preference change for src_proto BGP")
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[0], vrfId=self.vrfId,
                                                                 expected_subnet=self.sw2_expected_subnet[0],
                                                                 learned_from=self.tb_params["ECVD-WAN1"])
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[0],
                                                expected_subnet=self.sw2_expected_subnet[0],
                                                next_hop=self.sps_loopback_ip[0], origin="B/EV", dist='200')



    def tearDown(self):
        self.init()
        self.step.genStep("unconfig BGP")
        self.update_bgp_routemap(sp=self.sps[0], src_proto="all", action="permit", dir="in",
                              type="br", bgp_lcl_pref="100")
        self.update_bgp_routemap(sp=self.sps[0], src_proto="all", action="permit", dir="out",
                                 type="br")
        self.config_Local_Route_On_SP(sp=self.sps[1], subnet=self.sp_static_routes[1], vrf=self.sw0_vrf[0],add=False)
        self.config_Local_Route_On_SP(sp=self.sps[0], subnet=self.sp_static_routes[0], vrf=self.sw0_vrf[0],add=False)
        self.clearAllVRInfo(self.sws)

