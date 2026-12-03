import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.BGP_EVPN,
    pytest.mark.test_15_verify_sdwan_fabric_routemap_with_all_src_protocols_and_evpn_bgp_routes
]
class Test15VerifySdwanRouteMapForAllSourceProtocolsAndBGPEVPNRoutes(SystemVxoaBGPEVPN,TestCase):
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
        -----TGB1---CX6300B----ECVB========ECVD----CX6300D-----TGD1
                        vrf emp on both ecvb and ecvd
    Testcases covered:
    1. Add routes into evpn-bgp peer in different VRFs & verify appliance learns these routes appropriately & advertises them to local routing peers and fabric
    2. Source protocol:BGP; prefix:evpn-bgp learned routes/prefixes; set action: Metic:90; verify matched prefixes (evpn-bgp) are shared with metric of 90
    3. Source protocol:BGP; prefix:evpn-bgp learned routes/prefixes; set action: deny; verify matched prefixes are denied from subnet share
    4. Source protocol:BGP; BGP communities: configure that are learned with evpn-bgp peer; set action: Metic:100; verify matched communities prefixes (evpn-bgp) are shared with metric of 100
    5. Source protocol: BGP; prefix:default settings; set action: deny; verify all BGP routes are denied from subnet share
    6. Deny evpn-bgp prefixes & permit BGP learned prefixes; verify evpn-bgp learned routes are deny from subnet sharing, and other bgp learned routes are permitted
    7. Permit evpn-bgp prefixes & deny BGP learned prefixes; verify evpn-bgp learned routes are permitted for subnet sharing, and other bgp learned routes are deny
    8. Test metric change for evpn-bgp learned routes
    9. Test metric change for regular bgp learned routes

    author: <redacted>
    """

    def test_15_verify_sdwan_fabric_routemap_with_all_src_protocols_and_evpn_bgp_routes(self):

        self.step.genStep("Configuration on SP")
        [self.vrfId, self.zoneId] = self.get_seg_zone_id(self.sw0_vrf[0], self.zone_name)
        self.sps_loopback_ip = self.get_loopback_ip(self.sps)
        self.rtmap_name = "vrf_%s_bgp_rtmap" % self.sw0_vrf[0]
        self.update_rtmap_for_vrf(sp=self.sps[0], vrfId=self.vrfId)
        self.step.genInfo("Verfy that directly connected TG route is advertised by switch to SP")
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
                                                                 learned_from=self.tb_params["ECVD-WAN0"])
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[2], vrfId=self.vrfId,
                                                                 expected_subnet=self.sw0_expected_subnet[0],
                                                                 learned_from=self.tb_params["ECVB-WAN0"])
        self.step.genInfo("Verfy that routes learnt over SDWAN is advertised and learnt by Switch on the same VRF if BGP is Up and running on that VRF")
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[0],
                                                expected_subnet=self.sw2_expected_subnet[0],
                                                next_hop=self.sps_loopback_ip[0], origin="B/EV", dist='200',
                                                met=self.def_metric)
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[2], vrf=self.sw0_vrf[0],
                                                expected_subnet=self.sw0_expected_subnet[0],
                                                next_hop=self.sps_loopback_ip[2], origin="B/EV", dist='200',
                                                met=self.def_metric)

        self.step.genStep("Configure Static routes on SP and Switch")
        self.config_Local_Route_On_SP(sp=self.sps[0], subnet=self.sp_static_routes[0], vrf=self.sw0_vrf[0],metric=75)
        self.config_Routes_On_VRF_On_Switch(session=self.sw_sessions[0], network=self.static_routes[0],
                                            nexthop_intf=self.sw_vxlan_intf[0], vrf=self.sw0_vrf[0])
        time.sleep(5)
        self.step.genInfo("Verfy that static routes configured on SP is advertised and learnt by Switch on the same VRF if BGP is Up and running on that VRF")
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[0],
                                                expected_subnet=self.sp_static_routes[0],
                                                next_hop=self.sps_loopback_ip[0], origin="B/EV", dist='200',
                                                met='75')
        self.step.genInfo("Verfy that static routes configured on Switch is advertised and learnt by SP ECVB on the same VRF if BGP is Up and running on that VRF")
        self.verify_EVPN_Routes_learned_On_SP(sp=self.sps[0], vrfId=self.vrfId,
                                              expected_subnet=self.static_routes[0],
                                              learned_from=self.sws_loopback_ip[0], expected_vni=self.vni_0[0])
        self.step.genInfo(
            "Verfy that static routes configured on Switch  and SP is advertised and learnt by SP ECVD on the same VRF"
            " over SDWAN Fabric if BGP is Up and running on that VRF")

        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[2], vrfId=self.vrfId,
                                                                 expected_subnet=self.static_routes[0],
                                                                 learned_from=self.tb_params["ECVB-WAN1"])
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[2], vrfId=self.vrfId,
                                                                 expected_subnet=self.sp_static_routes[0],
                                                                 learned_from=self.tb_params["ECVB-WAN1"],proto="SDWAN",metric='75')
        self.step.genInfo("Update the SDWAN Fabric routemap for the BGP EVPN route learnt by SP")
        self.update_rtmap_subsh(sp=self.sps[0],rtmap_name=self.rtmap_name, src_proto="bgp", action="permit",prefix=self.sw0_expected_subnet[0],metric='90')
        self.update_rtmap_for_vrf(sp=self.sps[0],rtmap_name=self.rtmap_name,vrfId=self.vrfId)
        time.sleep(20)
        self.step.genInfo("Verify Only the the route with matching prefix is impacted with the metric change")
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[2], vrf=self.sw0_vrf[0],
                                                expected_subnet=self.sw0_expected_subnet[0],
                                                next_hop=self.sps_loopback_ip[2], origin="B/EV", dist='200',
                                                met='90')
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[2], vrfId=self.vrfId,
                                                                 expected_subnet=self.sw0_expected_subnet[0],
                                                                 learned_from=self.tb_params["ECVB-WAN1"],metric='90')
        self.step.genInfo("Verify Only the the route with matching prefix is impacted with the metric change")
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[0],
                                                expected_subnet=self.sp_static_routes[0],
                                                next_hop=self.sps_loopback_ip[0], origin="B/EV", dist='200',
                                                met='75')
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[2], vrf=self.sw0_vrf[0],
                                                expected_subnet=self.sp_static_routes[0],
                                                next_hop=self.sps_loopback_ip[2], origin="B/EV", dist='200',
                                                met='75')
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[2], vrfId=self.vrfId,
                                                                 expected_subnet=self.sp_static_routes[0],
                                                                 learned_from=self.tb_params["ECVB-WAN1"],
                                                                 proto="SDWAN", metric='75')

        self.step.genStep("Set Source protocol:BGP; prefix:evpn-bgp learned routes/prefixes; set action: deny; verify matched prefixes are denied from subnet share")
        self.update_rtmap_subsh(sp=self.sps[0],rtmap_name=self.rtmap_name, src_proto="bgp", action="deny", prefix=self.sw0_expected_subnet[0])
        self.update_rtmap_subsh(sp=self.sps[0], rtmap_name=self.rtmap_name, src_proto="bgp",prio_offset=10)
        time.sleep(20)
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[2], vrf=self.sw0_vrf[0],
                                                expected_subnet=self.sw0_expected_subnet[0],
                                                next_hop=self.sps_loopback_ip[2], origin="B/EV", dist='200',
                                                met='90',learn_route=False)
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[2], vrfId=self.vrfId,
                                                                 expected_subnet=self.sw0_expected_subnet[0],
                                                                 learned_from=self.tb_params["ECVB-WAN1"], metric='90',learn_routes=False)
        self.step.genStep("Deny evpn-bgp prefixes & permit BGP learned prefixes; verify evpn-bgp learned routes are deny from subnet sharing, and other bgp learned routes are permitted")

        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[0],
                                                expected_subnet=self.sp_static_routes[0],
                                                next_hop=self.sps_loopback_ip[0], origin="B/EV", dist='200',
                                                met='75')
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[2], vrf=self.sw0_vrf[0],
                                                expected_subnet=self.sp_static_routes[0],
                                                next_hop=self.sps_loopback_ip[2], origin="B/EV", dist='200',
                                                met='75')
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[2], vrfId=self.vrfId,
                                                                 expected_subnet=self.sp_static_routes[0],
                                                                 learned_from=self.tb_params["ECVB-WAN1"],
                                                                 proto="SDWAN", metric='75')
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[2], vrfId=self.vrfId,
                                                                 expected_subnet=self.static_routes[0],
                                                                 learned_from=self.tb_params["ECVB-WAN1"])


        self.step.genStep("Permit evpn-bgp prefixes & deny BGP learned prefixes; verify evpn-bgp learned routes are permitted for subnet sharing, and other bgp learned routes are deny")
        self.update_rtmap_subsh(sp=self.sps[0],rtmap_name=self.rtmap_name, src_proto="bgp", action="deny", prefix=self.static_routes[0])
        time.sleep(20)
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[2], vrf=self.sw0_vrf[0],
                                                expected_subnet=self.sw0_expected_subnet[0],
                                                next_hop=self.sps_loopback_ip[2], origin="B/EV", dist='200',
                                                met=self.def_metric)
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[2], vrf=self.sw0_vrf[0],
                                                expected_subnet=self.sp_static_routes[0],
                                                next_hop=self.sps_loopback_ip[2], origin="B/EV", dist='200',
                                                met='75')
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[2], vrfId=self.vrfId,
                                                                 expected_subnet=self.sp_static_routes[0],
                                                                 learned_from=self.tb_params["ECVB-WAN1"],
                                                                 proto="SDWAN", metric='75')
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[2], vrfId=self.vrfId,
                                                                 expected_subnet=self.static_routes[0],
                                                                 learned_from=self.tb_params["ECVB-WAN1"], metric='90',
                                                                 learn_routes=False)
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[2], vrf=self.sw0_vrf[0],
                                                expected_subnet=self.static_routes[0],
                                                next_hop=self.sps_loopback_ip[2], origin="B/EV", dist='200',
                                                met='75',learn_route=False)




    def tearDown(self):
        self.init()
        self.step.genStep("unconfig BGP")
        self.update_rtmap_subsh(sp=self.sps[0],rtmap_name=self.rtmap_name,src_proto="bgp",reset=True,delete=True)
        self.update_rtmap_for_vrf(sp=self.sps[0], vrfId=self.vrfId)
        self.update_bgp_routemap(sp=self.sps[0], src_proto="all", action="permit", dir="out",
                              type="br")
        self.update_bgp_routemap(sp=self.sps[0], src_proto="all", action="permit", dir="in",
                                 type="br")
        self.config_Local_Route_On_SP(sp=self.sps[0], subnet=self.sp_static_routes[0], vrf=self.sw0_vrf[0], metric=75,add=False)
        self.config_Routes_On_VRF_On_Switch(session=self.sw_sessions[0], network=self.static_routes[0],
                                            nexthop_intf=self.sw_vxlan_intf[0], vrf=self.sw0_vrf[0],add_route=False)
        self.clearAllVRInfo(self.sws)
