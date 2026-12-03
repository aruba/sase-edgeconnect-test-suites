import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.test_tc_106_source_protocol_sdwan_bgp_match_communities_set_as_path
]
class Test_TC_106_Source_Protocol_SDWAN_BGP_Match_Communities_Set_AS_Path(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: SD-WAN (BGP);
    TC-106: Match: Source Protocol:SD-WAN(BGP), communities; set: ASN Prepend Count (max 10); verify.
    author: jhuang
    """
    def init(self):
        self.sp_names = ['sqabgp3-ecva', 'sqabgp3-ecvc']
        self.vr_names = ['sqabgp3-VR2', 'sqabgp3-VR3', 'sqabgp3-VR4', 'sqabgp3-VR8', 'sqabgp3-VR9']
        self.match_comm = str(self.bgp_on_vr['3']['route-map'][0][1]).replace(' ', '|')
        # set AS Path Prepend Count to be 10
        self.set_as_path = 10
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "ss-bgp", "comm_flt": self.match_comm},
                    "set": {"bgp_asn_prepend_cnt": self.set_as_path, "action": "permit"}
                }
            }
        }
        self.rtmap_bgp_out['0']['bgp_103_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "ss-bgp", "comm_flt": self.match_comm},
                    "set": {"bgp_asn_prepend_cnt": self.set_as_path, "action": "permit"}
                }
            }
        }

    def setupTestScenarios(self):
        self.step.genStep("Config BGP Outbound Route-Map on appliance: %s" % self.sp_names[0])
        self.BGPCli.configBGPOutboundRouteMap(0, self.rtmap_bgp_out['0'])

        self.step.genStep("Re-assign the BGP Outbound Route-Map for two bgp peers on %s" % self.sp_names[0])
        self.spsessions[0].execute('bgp neighbor %s route-map bgp_102_out outbound' % self.vr2_g2)
        self.spsessions[0].execute('bgp neighbor %s route-map bgp_103_out outbound' % self.vr3_g1)
        time.sleep(30)

    def verifyBGPRedistribution(self):
        self.step.genStep("Verify only matching communities routes are redistributed with configured NextHop.")
        # VR2
        sp_adv_to_vr2 = self.BGPCli.filterSubnetTablesByOutboundRules(0, self.spsessions[0], self.vr2_g2)
        self.step.genInfo("sp_adv_to_vr2: %s" % sp_adv_to_vr2)
        # AS Path
        self.step.genStep("For outbound iBGP routes should not appended with ASN")
        vr_s_0 = self.vrs[0]['vr_sess']
        pr_a_s = self.bgp_on_vr['0']['neighbor'][0][1]
        ret2 = verifyRouteAppendedWithASN(vr_s_0, self.ecva_wan1, pr_a_s, self.set_as_path, 'iBGP', sp_adv_to_vr2[0])
        assert_true(ret2)
        # VR3
        sp_adv_to_vr3 = self.BGPCli.filterSubnetTablesByOutboundRules(0, self.spsessions[0], self.vr3_g1)
        self.step.genInfo("sp_adv_to_vr3: %s" % sp_adv_to_vr3)
        # AS Path
        self.step.genStep("For outbound eBGP routes should be appended with ASN")
        vr_s_1 = self.vrs[1]['vr_sess']
        pr_a_s = self.bgp_on_vr['1']['neighbor'][0][1]
        ret3 = verifyRouteAppendedWithASN(vr_s_1, self.ecva_lan0, pr_a_s, self.set_as_path, 'eBGP', sp_adv_to_vr3[0])
        assert_true(ret3)

    def test_TC_106_Source_Protocol_SDWAN_BGP_Match_Communities_Set_AS_Path(self):
        self.systemVxoaRouteFilterTemp()
