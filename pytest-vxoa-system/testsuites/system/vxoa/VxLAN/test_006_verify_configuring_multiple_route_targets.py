import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.BGP_EVPN,
    pytest.mark.test_06_verify_configuring_multiple_route_targets
]
class Test06VerifyConfiguringMultipleRouteTargets(SystemVxoaBGPEVPN,TestCase):
    """
    configure evpn-bgp peer (vni, route-targets); ensure the evpn peer comes up fine & no errors in the log.
    VXOA-XXXX	Testcase to configure bgp evpn
    steps:
    1. Configure Multiple Route targets for a VRF and verify the Peer status

    author: <redacted>
    """

    def test_06_verify_configuring_multiple_route_targets(self):
        self.init()
        self.step.genStep("Configuration on SP")
        [self.vrfId, self.zoneId] = self.get_seg_zone_id(self.sw0_vrf[0], self.zone_name)
        self.sps_loopback_ip = self.get_loopback_ip(self.sps)

        self.step.genStep("Verify if we can configure multiple route targets")
        self.config_BGP_On_VRF_SP(sp=self.sps[0], vrf_id=self.vrfId, asn=self.sp_asn[0], rt_import=self.rd_0[0][1],
                                  rt_export=self.rd_0[0][0], rtr_id=self.sps[0]["mgmt_addr"],multiple_rt = True)
        self.step.genStep("Verfiy BGP status")
        self.verify_BGP_State_On_SP(sp=self.sps[0], peerIP=self.sws_loopback_ip[0])
        self.verify_BGP_State_On_Switch(session=self.sw_sessions[0], peerIP=self.sps_loopback_ip[0])
        time.sleep(20)
        self.step.genStep("Verify BGP EVPN learned Routes")
        self.verify_EVPN_Routes_learned_On_SP(sp=self.sps[0], vrfId=self.vrfId,
                                              expected_subnet=self.sw0_expected_subnet[0],
                                              learned_from=self.sws_loopback_ip[0], expected_vni=self.vni_0[0])
        self.verify_BGP_EVPN_RT_Table(session=self.spsessions[0], vrfId=self.vrfId, vrf=self.sw0_vrf[0], status="Up")

        self.step.genStep("Disable BGP on VRF and verify routes are withdrawn on SP")
        self.config_BGP_On_VRF_SP(sp=self.sps[0], vrf_id=self.vrfId, asn=self.sp_asn[0], rt_import=self.rd_0[0][1],
                                  rt_export=self.rd_0[0][0], rtr_id=self.sps[0]["mgmt_addr"], multiple_rt=True, enable=False)
        self.step.genStep("Verfiy BGP status")
        self.verify_BGP_State_On_SP(sp=self.sps[0], peerIP=self.sws_loopback_ip[0])
        self.verify_EVPN_Routes_learned_On_SP(sp=self.sps[0], vrfId=self.vrfId,
                                              expected_subnet=self.sw0_expected_subnet[0],
                                              learned_from=self.sws_loopback_ip[0], expected_vni=self.vni_0[0],
                                              enabled=False)
        self.verify_BGP_EVPN_RT_Table(session=self.spsessions[0], vrfId=self.vrfId, vrf=self.sw0_vrf[0], status="Up",enable=False)
        self.step.genStep("Enable BGP on VRF and verify routes are learnt on SP")
        self.config_BGP_On_VRF_SP(sp=self.sps[0], vrf_id=self.vrfId, asn=self.sp_asn[0], rt_import=self.rd_0[0][1],
                                  rt_export=self.rd_0[0][0], rtr_id=self.sps[0]["mgmt_addr"], multiple_rt=True,
                                  enable=True)
        self.verify_EVPN_Routes_learned_On_SP(sp=self.sps[0], vrfId=self.vrfId,
                                              expected_subnet=self.sw0_expected_subnet[0],
                                              learned_from=self.sws_loopback_ip[0], expected_vni=self.vni_0[0])
        self.verify_BGP_EVPN_RT_Table(session=self.spsessions[0], vrfId=self.vrfId, vrf=self.sw0_vrf[0], status="Up")


    def tearDown(self):
        self.step.genStep("unconfig BGP")
        self.clearAllVRInfo(self.sws)

