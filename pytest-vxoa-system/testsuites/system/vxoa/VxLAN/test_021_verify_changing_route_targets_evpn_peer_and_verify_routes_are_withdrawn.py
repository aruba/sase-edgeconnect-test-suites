import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.BGP_EVPN,
    pytest.mark.test_21_verify_changing_route_targets_for_evpn_peer_and_verify_routes_are_withdrawn,
    pytest.mark.test_mini
]
class Test21VerifyChangingRouteTargetsForEVPNPeerAndVerifyRoutes(SystemVxoaBGPEVPN,TestCase):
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
    1. Once the evpn-bgp peers are established; change route targets for import|export for evpn-bgp peer;
     verify routes learned from this peer are removed from subnet/rtm/fabric; reconfigured appropriate targets & verify routes are installed & readvertised to peers

    author: <redacted>
    """

    def test_21_verify_changing_route_targets_for_evpn_peer_and_verify_routes_are_withdrawn(self):
        src_tg=self.tgs[0]['tgsess']
        dst_tg=self.tgs[4]['tgsess']
        self.metric="150"
        self.init()
        self.step.genStep("Configuration on SP")
        self.configRolesOnSP(clearRoles=True)
        self.configRolesOnSP(createRoles=True)

        self.sps_loopback_ip = self.get_loopback_ip(self.sps)
        self.step.genStep("Configuration on SP")

        self.configure_sp_and_switch(0, 0, self.sw0_vrf[0], self.vni_0[0], self.sp_asn[0], self.sw_asn[0],
                                     self.sws_loopback_ip[0], self.sw0_vmac, self.sw0_vlan[0], self.sw0_vlan_intf_ip[0],
                                     self.sw0_vlan_intf[0], self.sw0_expected_subnet[0], self.vni_0[0])
        self.configure_sp_and_switch(2, 2, self.sw2_vrf[0], self.vni_2[0], self.sp_asn[2], self.sw_asn[2],
                                     self.sws_loopback_ip[2], self.sw2_vmac, self.sw2_vlan[0],
                                     self.tb_params[f"SW-CX-D-{self.sw2_vlan_intf[0]}"], self.sw2_vlan_intf[0],
                                     self.sw2_expected_subnet[0], self.vni_2[0])

        # Configuring RoutMap for all SPs
        self.step.genStep("Configure RoutMap")
        for sp in self.sps:
            self.update_rtmap_subsh(sp=sp)
        [vrfId_0, zoneId_0] = self.get_seg_zone_id(self.sw0_vrf[0], self.zone_name)
        [vrfId_2, zoneId_2] = self.get_seg_zone_id(self.sw2_vrf[0], self.zone_name)
        # Verifying routes with subnet sharing
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[0], vrfId=vrfId_0,
                                                                 expected_subnet=self.tb_params['TGD1-ETH1'],
                                                                 learned_from=self.tb_params["ECVD-WAN0"])
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[2], vrfId=vrfId_2,
                                                                 expected_subnet=self.tb_params['TGB1-ETH1'],
                                                                 learned_from=self.tb_params["ECVB-WAN0"])
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[0],
                                                expected_subnet=self.tb_params['TGD1-ETH1'],
                                                next_hop=self.sps_loopback_ip[0], origin="B/EV", dist='200')
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[2], vrf=self.sw2_vrf[0],
                                                expected_subnet=self.tb_params['TGB1-ETH1'],
                                                next_hop=self.sps_loopback_ip[2], origin="B/EV", dist='200')
        self.step.genStep("Verify Changing Route_Targets for EVPN Peer and Verify Routes are Withdrawn")


        self.config_BGP_On_VRF_SP(sp=self.sps[0], vrf_id=vrfId_0, asn=self.sp_asn[0], rt_import=self.rd_2[0][1],
                                rt_export=self.rd_2[0][0], rtr_id=self.sps[0]["mgmt_addr"])
        time.sleep(10)
        self.step.genStep("Verify BGP EVPN learned Routes")
        self.verify_EVPN_Routes_learned_On_SP(sp=self.sps[0], vrfId=vrfId_0,
                                              expected_subnet=self.sw0_expected_subnet[0],
                                              learned_from=self.sws_loopback_ip[0], expected_vni=self.vni_0[0],enabled=False)
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[0],
                                                expected_subnet=self.tb_params['TGD1-ETH1'],
                                                next_hop=self.sps_loopback_ip[0], origin="B/EV", dist='200', learn_route=False)
        self.step.genStep("Verify restoring route targets for EVPN Peer and Verify Routes are Relearnt")

        self.config_BGP_On_VRF_SP(sp=self.sps[0], vrf_id=vrfId_0, asn=self.sp_asn[0], rt_import=self.rd_0[0][1],
                                 rt_export=self.rd_0[0][0], rtr_id=self.sps[0]["mgmt_addr"])
        self.step.genStep("Verify BGP status")
        self.verify_BGP_State_On_SP(sp=self.sps[0], peerIP=self.sws_loopback_ip[0])
        self.verify_BGP_State_On_Switch(session=self.sw_sessions[0], peerIP=self.sps_loopback_ip[0])
        time.sleep(30)
        self.step.genStep("Verify BGP EVPN learned Routes")
        self.verify_EVPN_Routes_learned_On_SP(sp=self.sps[0], vrfId=vrfId_0,
                                              expected_subnet=self.sw0_expected_subnet[0],
                                              learned_from=self.sws_loopback_ip[0], expected_vni=self.vni_0[0])
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[0],
                                                expected_subnet=self.tb_params['TGD1-ETH1'],
                                                next_hop=self.sps_loopback_ip[0], origin="B/EV", dist='200')


    def tearDown(self):
        self.init()
        self.step.genStep("Unconfig")
        [vrfId_0, zoneId_0] = self.get_seg_zone_id(self.sw0_vrf[0], self.zone_name)
        [vrfId_2, zoneId_2] = self.get_seg_zone_id(self.sw2_vrf[0], self.zone_name)
        self.config_BGP_On_VRF_SP(sp=self.sps[0], vrf_id=vrfId_0, asn=self.sp_asn[0], rt_import=self.rd_0[0][1],
                                  rt_export=self.rd_0[0][0], rtr_id=self.sps[0]["mgmt_addr"])
        self.clearAllVRInfo(self.sws)



