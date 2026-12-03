import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.BGP_EVPN,
    pytest.mark.test_09_admin_down_evpn_peer_verify_routes_are_withdrawn,
    pytest.mark.test_mini
]
class Test09AdminDownEVPNPeerVerifyRoutes(SystemVxoaBGPEVPN,TestCase):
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
    1. Admin down evpn-bgp peer from peer's config; verify routes leaned from this peer removed from subnet, rtm, withdrawn from local routing peers, and sd-wan fabric
    2. Admin UP evpn-bgp peer from peer's config; verify routes learned from this peer installed in subnet, rtm and advertised to sd-wan fabric & local routing peers
    author: <redacted>
    """

    def test_09_admin_down_evpn_peer_verify_routes_are_withdrawn(self):

        self.step.genStep("Configuration on SP")

        [self.vrfId, self.zoneId] = self.get_seg_zone_id(self.sw0_vrf[0], self.zone_name)

        self.sps_loopback_ip = self.get_loopback_ip(self.sps)
        self.step.genStep("Add Static Route on vrf and verify it is redistributed to bgp peers and learnt")
        self.config_Routes_On_VRF_On_Switch(session=self.sw_sessions[0], network=self.static_routes[0],
                                            nexthop_intf=self.sw_vxlan_intf[0], vrf=self.sw0_vrf[0])
        self.step.genInfo("Verify the state before doing admin down")
        self.verify_BGP_State_On_Switch(session=self.sw_sessions[0], peerIP=self.sps_loopback_ip[0])
        self.verify_BGP_State_On_SP(sp=self.sps[0], peerIP=self.sws_loopback_ip[0])
        self.step.genStep("Admin down EVPN peer on switch side and verify routes are withdrawn")
        admin_down_cmds = ["config term", "router bgp %s"%self.sw_asn[0], "neighbor %s shutdown"%self.sps_loopback_ip[0]]
        for cmd in admin_down_cmds:
            self.sw_sessions[0].execute(cmd)
        self.verify_BGP_State_On_Switch(session=self.sw_sessions[0], peerIP=self.sps_loopback_ip[0],state="Down")
        self.verify_BGP_State_On_SP(sp=self.sps[0], peerIP=self.sws_loopback_ip[0],peer_state="Down")
        self.step.genStep("verify routes are withdrawn after admin down")
        self.verify_EVPN_Routes_learned_On_SP(sp=self.sps[0], vrfId=self.vrfId,
                                              expected_subnet=self.sw0_expected_subnet[0],
                                              learned_from=self.sws_loopback_ip[0], expected_vni=self.vni_0[0], enabled=False)
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[1], vrfId=self.vrfId,
                                                                 expected_subnet=self.static_routes[0],
                                                                 learned_from=self.tb_params["ECVB-WAN1"],
                                                                 learn_routes=False)
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[2], vrfId=self.vrfId,
                                                                 expected_subnet=self.static_routes[0],
                                                                 learned_from=self.tb_params["ECVB-WAN1"],
                                                                 learn_routes=False)

        self.step.genStep("Admin UP evpn peer and verify routes are advertised and learnt by BGP EVPN peer")
        admin_up_cmds = ["config term", "router bgp %s"%self.sw_asn[0],
                           "no neighbor %s shutdown"%self.sps_loopback_ip[0]]
        for cmd in admin_up_cmds:
            self.sw_sessions[0].execute(cmd)
        time.sleep(20)
        self.verify_BGP_State_On_Switch(session=self.sw_sessions[0], peerIP=self.sps_loopback_ip[0])
        self.verify_BGP_State_On_SP(sp=self.sps[0], peerIP=self.sws_loopback_ip[0])
        self.step.genInfo("Verify Routes are learnt after Admin UP")
        self.verify_EVPN_Routes_learned_On_SP(sp=self.sps[0], vrfId=self.vrfId,
                                              expected_subnet=self.sw0_expected_subnet[0],
                                              learned_from=self.sws_loopback_ip[0], expected_vni=self.vni_0[0])
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[1], vrfId=self.vrfId,
                                                                 expected_subnet=self.static_routes[0],
                                                                 learned_from=self.tb_params["ECVB-WAN1"])
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[2], vrfId=self.vrfId,
                                                                 expected_subnet=self.static_routes[0],
                                                                 learned_from=self.tb_params["ECVB-WAN0"])

    def tearDown(self):
        self.init()
        self.step.genStep("enable BGP")
        admin_up_cmds = ["config term", "router bgp %s" % self.sw_asn[0],
                         "no neighbor %s shutdown" % self.sps_loopback_ip[0]]
        for cmd in admin_up_cmds:
            self.sw_sessions[0].execute(cmd)
        time.sleep(20)
        self.clearAllVRInfo(self.sws)
