import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.BGP_EVPN,
    pytest.mark.test_18_verify_bgp_outbound_routemap_with_community_attributes
]
class Test18VerifyBGPOutboundRouteMapWithCommunityAttributes(SystemVxoaBGPEVPN,TestCase):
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
    1. Test set:BGP community "append" test case & verify
    2. Test set:BGP community "override" test case & verify
    3. Test set:BGP community "remove" test case & verify

    author: <redacted>
    """

    def test_18_verify_bgp_outbound_routemap_with_community_attributes(self):
        self.rtmap_name = "bgp_switch_rtmap"
        self.switch_set_community = "100:101"
        self.sp_set_community = "500:501"
        self.append_community = "205:206"
        self.step.genStep("Configuration on SP")
        [self.vrfId, self.zoneId] = self.get_seg_zone_id(self.sw0_vrf[0], self.zone_name)
        self.sps_loopback_ip = self.get_loopback_ip(self.sps)
        for sp in self.sps:
            for dir in ["in","out"]:
                self.update_bgp_routemap(sp=sp, src_proto="all", action="permit", dir=dir,
                              type="br")
        self.apply_rtmap_to_BGP_On_Switch(session=self.sw_sessions[0],asn=self.sw_asn[0],
                                          rtmap_name=self.rtmap_name, neighbor=self.sps_loopback_ip[0], apply=False)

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
        self.step.genStep("Configure Routemap on Switch with outbound community")

        self.config_Routemap_On_Switch(session=self.sw_sessions[0], rtmap_name=self.rtmap_name, set_community=self.switch_set_community)
        self.apply_rtmap_to_BGP_On_Switch(session=self.sw_sessions[0],asn=self.sw_asn[0],rtmap_name=self.rtmap_name,neighbor=self.sps_loopback_ip[0])
        self.verify_EVPN_Routes_learned_On_SP(sp=self.sps[0], vrfId=self.vrfId,
                                              expected_subnet=self.sw0_expected_subnet[0],
                                              learned_from=self.sws_loopback_ip[0], expected_vni=self.vni_0[0],
                                              community=self.switch_set_community)
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[2], vrfId=self.vrfId,
                                                                 expected_subnet=self.sw0_expected_subnet[0],
                                                                 learned_from=self.tb_params["ECVB-WAN1"],
                                                                 community=self.switch_set_community)
        self.update_bgp_routemap(sp=self.sps[0], src_proto=self.rtmap_src_proto['SDWAN-BGP'],
                                 prefix=self.sw2_expected_subnet[0], metric='150',set_bgp_community=self.sp_set_community)
        self.parse_bgp_ip_unicast_route(session=self.sw_sessions[0],vrf=self.sw0_vrf[0],route=self.sw2_expected_subnet[0],as_path=self.sp_asn[0],
                                        communities=[self.sp_set_community])

        self.update_bgp_routemap(sp=self.sps[2], src_proto=self.rtmap_src_proto['SDWAN-BGP'],
                                 prefix=self.sw0_expected_subnet[0], metric='150',
                                 set_bgp_community=self.append_community,bgp_comm_action="append")
        self.parse_bgp_ip_unicast_route(session=self.sw_sessions[2], vrf=self.sw0_vrf[0],
                                        route=self.sw0_expected_subnet[0], as_path=self.sp_asn[2],
                                        communities=[self.switch_set_community,self.append_community])
        self.update_bgp_routemap(sp=self.sps[2], src_proto=self.rtmap_src_proto['SDWAN-BGP'],
                                 prefix=self.sw0_expected_subnet[0], metric='150',
                                 set_bgp_community=self.append_community, bgp_comm_action="override")
        self.parse_bgp_ip_unicast_route(session=self.sw_sessions[2], vrf=self.sw0_vrf[0],
                                        route=self.sw0_expected_subnet[0], as_path=self.sp_asn[2],
                                        communities=[self.append_community])
        self.update_bgp_routemap(sp=self.sps[2], src_proto=self.rtmap_src_proto['SDWAN-BGP'],
                                 prefix=self.sw0_expected_subnet[0], metric='150',
                                 set_bgp_community=self.append_community, bgp_comm_action="remove")
        self.parse_bgp_ip_unicast_route(session=self.sw_sessions[2], vrf=self.sw0_vrf[0],
                                        route=self.sw0_expected_subnet[0], as_path=self.sp_asn[2],
                                        communities=[])

    def tearDown(self):
        self.init()
        self.step.genStep("unconfig BGP")
        self.update_bgp_routemap(sp=self.sps[0], src_proto="all", action="permit", dir="in",
                                 type="br")
        self.update_bgp_routemap(sp=self.sps[0], src_proto="all", action="permit", dir="out",
                              type="br")
        self.config_Local_Route_On_SP(sp=self.sps[1], subnet=self.sp_static_routes[1], vrf=self.sw0_vrf[0], add=False)
        self.config_Local_Route_On_SP(sp=self.sps[0], subnet=self.sp_static_routes[0], vrf=self.sw0_vrf[0], add=False)
        self.config_Routemap_On_Switch(session=self.sw_sessions[0], rtmap_name=self.rtmap_name,
                                       set_community=self.switch_set_community, config=False)
        self.apply_rtmap_to_BGP_On_Switch(session=self.sw_sessions[0], asn=self.sw_asn[0], rtmap_name=self.rtmap_name,
                                          neighbor=self.sps_loopback_ip[0], apply=False)
        self.clearAllVRInfo(self.sws)

