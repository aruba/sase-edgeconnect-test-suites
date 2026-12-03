import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.BGP_EVPN,
    pytest.mark.test_04_enable_bgp_evpn_via_cli,
    pytest.mark.test_mini
]
class Test04EnableBGPEVPNCli(SystemVxoaBGPEVPN,TestCase):
    """
    configure evpn-bgp peer (vni, route-targets); ensure the evpn peer comes up fine & no errors in the log.
    VXOA-XXXX	Testcase to configure bgp evpn
    steps:
    1. Once the BGP session is up, disable and enable bgp evpn peer via CLI and verify the route learned
    Testcase Covered:
    1. Enable evpn-bgp peer from CLI
    2. Verify route-map changes are consistence with cli
    author: <redacted>
    """

    def test_04_enable_BGP_EVPN_CLI(self):
        self.init()
        self.step.genStep("Configuration on SP")
        [self.vrfId, self.zoneId] = self.get_seg_zone_id(self.sw0_vrf[0], self.zone_name)
        self.sps_loopback_ip = self.get_loopback_ip(self.sps)

        self.step.genStep("Verfiy BGP status")
        self.verify_BGP_State_On_SP(sp=self.sps[0], peerIP=self.sws_loopback_ip[0])
        self.verify_BGP_State_On_Switch(session=self.sw_sessions[0], peerIP=self.sps_loopback_ip[0])
        self.step.genStep("Verify BGP EVPN learned Routes")
        self.verify_EVPN_Routes_learned_On_SP(sp=self.sps[0], vrfId=self.vrfId,
                                              expected_subnet=self.sw0_expected_subnet[0],
                                              learned_from=self.sws_loopback_ip[0], expected_vni=self.vni_0[0])
        self.verify_BGP_EVPN_RT_Table(session=self.spsessions[0], vrfId=self.vrfId, vrf=self.sw0_vrf[0], status="Up")

        self.step.genStep("Disable BGP EVPN on Appliance via CLI and verify the routes are withdrawn")
        bgp_evpn_cmd = ["end","config term", "no bgp segment 0 neighbor %s evpn"%self.sws_loopback_ip[0],"end"]
        for cmd in bgp_evpn_cmd:
            self.spsessions[0].execute(cmd)
        self.verify_EVPN_Routes_learned_On_SP(sp=self.sps[0], vrfId=self.vrfId,
                                              expected_subnet=self.sw0_expected_subnet[0],
                                              learned_from=self.sws_loopback_ip[0], expected_vni=self.vni_0[0],enabled=False)
        self.step.genStep("Enable BGP EVPN Peer via CLI")
        bgp_evpn_cmd = ["config term", "bgp segment 0 neighbor %s evpn" % self.sws_loopback_ip[0], "end"]
        for cmd in bgp_evpn_cmd:
            self.spsessions[0].execute(cmd)
        time.sleep(15)
        self.verify_EVPN_Routes_learned_On_SP(sp=self.sps[0], vrfId=self.vrfId,
                                              expected_subnet=self.sw0_expected_subnet[0],
                                              learned_from=self.sws_loopback_ip[0], expected_vni=self.vni_0[0])
        self.verify_BGP_EVPN_RT_Table(session=self.spsessions[0], vrfId=self.vrfId, vrf=self.sw0_vrf[0], status="Up")

    def tearDown(self):
        self.step.genStep("unconfig BGP")
        bgp_evpn_cmd = ["config term", "bgp segment 0 neighbor %s evpn" % self.sws_loopback_ip[0]]
        for cmd in bgp_evpn_cmd:
            self.spsessions[0].execute(cmd)
        self.clearAllVRInfo(self.sws)
