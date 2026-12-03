import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.BGP_EVPN,
    pytest.mark.test_14_verify_ospf_route_distribution_across_bgp_evpn_peers,
    pytest.mark.test_mini
]
class Test14VerifyOspfRouteDistributionAcrossBGPEVPNPeers(SystemVxoaBGPEVPN,TestCase):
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
    1. Ensure all fields shows appropriately for evpn-bgp, bgp, ospf, etc
    2. Test "Deny" LOCAL OSPF routes in the OUTBOUND route-map of evpn-bgp peer; verify appliance doesn't advertise Local ospf learned routes across all segments to evpn-bgp peer. (this should applies to all peers that are using same route-map)
    3. Test "Deny" remote OSPF routes in the OUTBOUND route-map of evpn-bgp peer; verify appliance doesn't advertise remote OSPF learned routes across all segments to evpn-bgp peer. (this should applies to all peers that are using same route-map)
    4. Test & verify with mix routing peers ospf, bgp, evpn-bgp

    author: <redacted>
    """

    def test_14_verify_ospf_route_distribution_across_bgp_evpn_peers(self):
        self.ospf_intf = "lan1"
        self.sw_ospf_intf = "1/1/1"
        self.ospf_static_route = (lab_credentials.get('ip_2377'))
        self.ospf_nexthop = self.tb_params["ECVC-LAN1"]
        self.eng_seg_id = self.get_segment_id(segment=self.sw0_vrf[2])
        self.Update_vrf_deployment(self.sps[1], self.ospf_intf,self.eng_seg_id)
        self.step.genStep("Configuration of BGP on SP")
        [self.vrfId, self.zoneId] = self.get_seg_zone_id(self.sw0_vrf[2], self.zone_name)
        self.sps_loopback_ip = self.get_loopback_ip(self.sps)
        self.config_Vxlan_On_SP(sp=self.sps[0], vni=self.vni_0[2], seg_name=self.sw0_vrf[2])
        self.config_BGP_On_VRF_SP(sp=self.sps[0], vrf_id=self.vrfId, asn=self.sp_asn[0], rt_import=self.rd_0[2][1],
                                  rt_export=self.rd_0[2][0], rtr_id=self.sps[0]["mgmt_addr"])
        self.config_Vrf_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[2], rd_import=self.rd_0[2][0],
                                  rd_export=self.rd_0[2][1])
        self.config_Evpn_On_Switch(session=self.sw_sessions[0], vlan_id=self.sw0_vlan[2], vrf=self.sw0_vrf[2],
                                   vlan_intf_ip=self.sw0_vlan_intf_ip[2],add_intf=False)
        self.config_VxLAN_on_Switch(session=self.sw_sessions[0], vni=self.vni_0[2], vrf=self.sw0_vrf[2],
                                    src_ip=self.sws_loopback_ip[0])
        self.config_BGP_EVPN_VRF_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[2], as_no=self.sw_asn[0])

        self.step.genStep("Configuration of OSPF on SP")

        self.config_OSPF_On_VRF(sp=self.sps[1],vrfId=self.vrfId)
        self.config_OSPF_On_Intf(sp=self.sps[1],vrfId=self.vrfId,intf=self.ospf_intf)
        self.config_OSPF_Area_On_VRF(sp=self.sps[1],vrfId=self.vrfId)

        self.step.genStep("Configuration of OSPF on Switch")
        self.config_Loopback_Intf_On_Switch(session=self.sw_sessions[1],loopback_intf=1,vrf=self.sw0_vrf[2],loopback_ip=(lab_credentials.get('ip_0013') + "/32"))
        self.config_OSPF_On_Switch_VRF(session=self.sw_sessions[1],vrf=self.sw0_vrf[2],rtr_id=(lab_credentials.get('ip_0013')))
        self.config_OSPF_On_Switch_Intf(session=self.sw_sessions[1],intf=self.sw_ospf_intf,vrf=self.sw0_vrf[2],intf_ip=self.tb_params[f"SW-CX-C-{self.sw_ospf_intf}"])
        time.sleep(20)
        self.verify_OSPF_Status_On_SP(sp=self.sps[1],vrfId=self.vrfId,intf=self.ospf_intf)
        self.step.genStep("Add Static Route on vrf and verify it is redistributed to bgp peers and learnt")
        self.config_Routes_On_VRF_On_Switch(session=self.sw_sessions[1], network=self.ospf_static_route,
                                            nexthop_intf=self.ospf_nexthop, vrf=self.sw0_vrf[2])
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[1], vrfId=self.vrfId,
                                                                 expected_subnet=self.ospf_static_route,
                                                                 learned_from=self.tb_params[f"SW-CX-C-{self.sw_ospf_intf}"],proto="OSPF",metric='25')
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[0], vrfId=self.vrfId,
                                                                 expected_subnet=self.ospf_static_route,
                                                                 learned_from=self.tb_params["ECVC-WAN0"], proto="OSPF",metric='25')
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[2],
                                                expected_subnet=self.ospf_static_route,
                                                next_hop=self.sps_loopback_ip[0], origin="B/EV", dist='200',
                                                met='25')
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[2],
                                                expected_subnet=self.tb_params["ECVC-LAN1"],
                                                next_hop=self.sps_loopback_ip[0], origin="B/EV", dist='200',
                                                met='50')

        self.step.genStep("Verify Deny SD-WAN fabric routes and Local OSPF routes in Outbound route-map of evpn-bgp peer")
        self.update_bgp_routemap(sp=self.sps[0],src_proto=self.rtmap_src_proto['SDWAN-OSPF'],action="deny", dir="out", type="br")
        self.step.genStep("Verify Appliance doesn't advertise SD-WAN fabric routes across all segments to evpn peer")
        time.sleep(60)
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[2],
                                                expected_subnet=self.ospf_static_route,
                                                next_hop=self.sps_loopback_ip[0], origin="B/EV", dist='200',
                                                met='25',learn_route=False)
        self.update_bgp_routemap(sp=self.sps[0], src_proto="all", action="permit", dir="out",
                                 type="br")




    def tearDown(self):
        self.init()
        self.step.genStep("unconfig BGP")
        self.update_bgp_routemap(sp=self.sps[0], src_proto="all", action="permit", dir="out",
                              type="br")
        self.update_bgp_routemap(sp=self.sps[0], src_proto="all", action="permit", dir="in",
                                 type="br")
        self.config_Routes_On_VRF_On_Switch(session=self.sw_sessions[1], network=self.ospf_static_route,
                                            nexthop_intf=self.ospf_nexthop, vrf=self.sw0_vrf[2],add_route=False)
        self.clearAllVRInfo(self.sws)

