import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.BGP_EVPN,
    pytest.mark.test_08_verify_static_routes_added_are_distributed_to_all_evpn_peers_in_respective_vrf,
    pytest.mark.test_mini
]
class Test08VerifyBGPEVPNStaticRouteRedistribution(SystemVxoaBGPEVPN,TestCase):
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
    1. Verify appliance redistributes all types of routes to evpn-bgp peer
    2. Add routes into evpn-bgp peer in different VRFs & verify appliance learns these routes appropriately & advertises them to local routing peers and fabric
    3. Delete routes from evpn-bgp peer (that were added in tc7) & verify appliance remove these routes appropriately & remove them from local routing peers and fabric
    author: <redacted>
    """

    def test_08_verify_static_routes_added_are_distributed_to_all_evpn_peers_in_respective_vrf(self):

        self.step.genStep("Configuration on SP")

        [self.vrfId, self.zoneId] = self.get_seg_zone_id(self.sw0_vrf[0], self.zone_name)

        self.sps_loopback_ip = self.get_loopback_ip(self.sps)
        self.step.genStep("Add Static Route on vrf and verify it is redistributed to bgp peers and learnt")
        self.config_Routes_On_VRF_On_Switch(session=self.sw_sessions[0], network=self.static_routes[0],
                                            nexthop_intf=self.sw_vxlan_intf[0], vrf=self.sw0_vrf[0])

        self.verify_EVPN_Routes_learned_On_SP(sp=self.sps[0], vrfId=self.vrfId,
                                              expected_subnet=self.static_routes[0],
                                              learned_from=self.sws_loopback_ip[0], expected_vni=self.vni_0[0])
        self.step.genStep(
            "Verify the BGP EVPN route learnt by SP is advertised to local routing peers and sdwan fabric")
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[1], vrfId=self.vrfId,
                                                                 expected_subnet=self.static_routes[0],
                                                                 learned_from=self.tb_params["ECVB-WAN1"])
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[2], vrfId=self.vrfId,
                                                                 expected_subnet=self.static_routes[0],
                                                                 learned_from=self.tb_params["ECVB-WAN0"])

    def add_static_routes(self):
        [self.vrfId, self.zoneId] = self.get_seg_zone_id(self.sw0_vrf[0], self.zone_name)
        self.step.genStep("Add Static Route on vrf and verify it is redistributed to bgp peers and learnt")
        self.config_Routes_On_VRF_On_Switch(session=self.sw_sessions[0], network=self.static_routes[0], nexthop_intf=self.sw_vxlan_intf[0], vrf=self.sw0_vrf[0])
        self.step.genStep("Verify the BGP EVPN route learnt by SP is advertised to local routing peers and sdwan fabric")
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[1], vrfId=self.vrfId,
                                              expected_subnet=self.static_routes[0],
                                              learned_from=self.tb_params["ECVB-WAN1"])
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[2], vrfId=self.vrfId,
                                                                 expected_subnet=self.static_routes[0],
                                                                 learned_from=self.tb_params["ECVB-WAN1"])

    def test_delete_static_routes(self):
        [self.vrfId, self.zoneId] = self.get_seg_zone_id(self.sw0_vrf[0], self.zone_name)
        self.step.genStep("Delete Static Route on vrf and verify it is withdrwan from bgp peers")
        self.config_Routes_On_VRF_On_Switch(session=self.sw_sessions[0], network=self.static_routes[0],
                                            nexthop_intf=self.sw_vxlan_intf[0], vrf=self.sw0_vrf[0],add_route=False)
        self.step.genStep(
            "Verify the BGP EVPN route is withdrawn by local routing peers and sdwan fabric")
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[1], vrfId=self.vrfId,
                                                                 expected_subnet=self.static_routes[0],
                                                                 learned_from=self.tb_params["ECVB-WAN1"],learn_routes=False)
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[2], vrfId=self.vrfId,
                                                                 expected_subnet=self.static_routes[0],
                                                                 learned_from=self.tb_params["ECVB-WAN1"],learn_routes=False)



    def tearDown(self):
        self.step.genStep("unconfig BGP")
        self.config_Routes_On_VRF_On_Switch(session=self.sw_sessions[0], network=self.static_routes[0],
                                            nexthop_intf=self.sw_vxlan_intf[0], vrf=self.sw0_vrf[0], add_route=False)
        self.clearAllVRInfo(self.sws)

