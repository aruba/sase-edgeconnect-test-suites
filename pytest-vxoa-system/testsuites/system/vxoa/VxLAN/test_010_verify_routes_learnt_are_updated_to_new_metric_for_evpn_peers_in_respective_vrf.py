import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.BGP_EVPN,
    pytest.mark.test_10_verify_routes_learnt_are_updated_to_new_metric_for_evpn_peers_in_respective_vrf,
    pytest.mark.test_mini
]
class Test10VerifyRoutesLearntWithNewMetricBGPEVPNStaticRouteRedistribution(SystemVxoaBGPEVPN,TestCase):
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
    1. Change the metric for some routes in peer's config; ensure appliance learns & update the route table accordingly with new metric value in each segment & advertised routes to fabric & local routing peers with new metric
    author: <redacted>
    """

    def test_10_verify_routes_learnt_are_updated_to_new_metric_for_evpn_peers_in_respective_vrf(self):

        self.step.genStep("Configuration on SP")

        [self.vrfId, self.zoneId] = self.get_seg_zone_id(self.sw0_vrf[0], self.zone_name)

        self.sps_loopback_ip = self.get_loopback_ip(self.sps)
        self.config_Local_Route_On_SP(sp=self.sps[1],subnet=self.sp_static_routes[1],vrf=self.sw1_vrf[0])
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[1],
                                                expected_subnet=self.sp_static_routes[1],
                                                next_hop=self.sps_loopback_ip[0], origin="B/EV", dist='200',
                                                met='50')
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[1], vrf=self.sw0_vrf[1],
                                                expected_subnet=self.sp_static_routes[1],
                                                next_hop=self.sps_loopback_ip[1], origin="B/EV", dist='200',
                                                met='50')
        self.step.genStep("Update metric to non-default value and verify that same is updated on evpn peers")
        self.config_Local_Route_On_SP(sp=self.sps[1], subnet=self.sp_static_routes[1], vrf=self.sw1_vrf[0],metric='75')
        time.sleep(10)
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[1],
                                                expected_subnet=self.sp_static_routes[1],
                                                next_hop=self.sps_loopback_ip[0], origin="B/EV", dist='200',
                                                met='75')
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[1], vrf=self.sw0_vrf[1],
                                                expected_subnet=self.sp_static_routes[1],
                                                next_hop=self.sps_loopback_ip[1], origin="B/EV", dist='200',
                                                met='75')
        self.config_Local_Route_On_SP(sp=self.sps[1], subnet=self.sp_static_routes[1], vrf=self.sw1_vrf[0],add=False)


    def tearDown(self):
        self.init()
        self.step.genStep("unconfig BGP")
        self.config_Local_Route_On_SP(sp=self.sps[1], subnet=self.sp_static_routes[1], vrf=self.sw1_vrf[0], add=False)
        self.clearAllVRInfo(self.sws)
