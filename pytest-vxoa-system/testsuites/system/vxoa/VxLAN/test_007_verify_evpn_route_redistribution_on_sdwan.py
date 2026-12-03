import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.BGP_EVPN,
    pytest.mark.test_07_verify_evpn_route_redistribution_on_sdwan,
    pytest.mark.test_mini
]
class Test07VerifyEVPNRouteRedistributionOnSDWAN(SystemVxoaBGPEVPN, TestCase):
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

    Topology:
    ----tgb1----cxb----ecvb=======ecvc------cxc----tgc1---
                 |      ||
                 |      ||
               tgb2     ||
                        ecvd------cxd----tgd1
    In this case, cxb is in vrf emp and mkt, cxc is in mkt and cxd is in emp, so we expect cxb to learn routes in vrf mkt and emp
    as the subnetsharing is enabled, the routes learnt on appliances on respective vrf should be advertised to cx switches only if the vrf exists on cx switch

    Testcases covered:
    1. Verify appliance learns and install  in appropriate segments & advertises them to local routing peers as well as sd-wan fabric

    author: <redacted>
    """

    def test_07_verify_evpn_route_redistribution_on_sdwan(self):
        self.init()
        self.step.genStep("Configuration on SP")
        [self.sp0_vrfId_0, self.sp0_zoneId] = self.get_seg_zone_id(self.sw0_vrf[0], self.zone_name)
        [self.sp1_vrfId_0, self.sp1_zoneId] = self.get_seg_zone_id(self.sw1_vrf[0], self.zone_name)
        [self.sp2_vrfId_0, self.sp2_zoneId] = self.get_seg_zone_id(self.sw2_vrf[0], self.zone_name)

        self.sps_loopback_ip = self.get_loopback_ip(self.sps)

        self.step.genStep("Configure RoutMap")
        for sp in self.sps:
            self.update_rtmap_subsh(sp=sp)
        self.step.genStep("Verify BGP EVPN learned Routes after subnet sharing")
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[0], vrfId=self.sp2_vrfId_0,
                                                                 expected_subnet=self.tb_params['TGD1-ETH1'],
                                                                 learned_from=self.tb_params["ECVD-WAN0"])
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[0], vrfId=self.sp1_vrfId_0,
                                                                 expected_subnet=self.tb_params['TGC1-ETH1'],
                                                                 learned_from=self.tb_params["ECVC-WAN0"])
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[1], vrfId=self.sp0_vrfId_0,
                                                                 expected_subnet=self.tb_params['TGB1-ETH1'],
                                                                 learned_from=self.tb_params["ECVB-WAN1"])
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[1], vrfId=self.sp2_vrfId_0,
                                                                 expected_subnet=self.tb_params['TGD1-ETH1'],
                                                                 learned_from=self.tb_params["ECVD-WAN1"])
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[2], vrfId=self.sp0_vrfId_0,
                                                                 expected_subnet=self.tb_params['TGB1-ETH1'],
                                                                 learned_from=self.tb_params["ECVB-WAN0"])
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[2], vrfId=self.sp1_vrfId_0,
                                                                 expected_subnet=self.tb_params['TGC1-ETH1'],
                                                                 learned_from=self.tb_params["ECVC-WAN0"])
        self.step.genInfo("Verify routes are learnt on the both vrf %s on CXB switch"%self.sw0_vrf)
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[0],vrf=self.sw0_vrf[0],
                                                expected_subnet=self.tb_params['TGD1-ETH1'],
                                                next_hop=self.sps_loopback_ip[0],origin="B/EV",dist='200',
                                                met=self.def_metric)
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[1],
                                                expected_subnet=self.tb_params['TGC1-ETH1'],
                                                next_hop=self.sps_loopback_ip[0], origin="B/EV", dist='200',
                                                met=self.def_metric)
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[1], vrf=self.sw1_vrf[0],
                                                expected_subnet=self.tb_params['TGB2-ETH1'],
                                                next_hop=self.sps_loopback_ip[1], origin="B/EV", dist='200',
                                                met=self.def_metric)
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[2], vrf=self.sw2_vrf[0],
                                                expected_subnet=self.tb_params['TGB1-ETH1'],
                                                next_hop=self.sps_loopback_ip[2], origin="B/EV", dist='200',
                                                met=self.def_metric)

    def tearDown(self):
        self.step.genStep("unconfig BGP")
        self.clearAllVRInfo(self.sws)