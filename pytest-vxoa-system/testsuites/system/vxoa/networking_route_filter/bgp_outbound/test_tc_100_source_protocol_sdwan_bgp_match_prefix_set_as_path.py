import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.test_tc_100_source_protocol_sdwan_bgp_match_prefix_set_as_path
]
class Test_TC_100_Source_Protocol_SDWAN_BGP_Match_Prefix_Set_AS_Path(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: SD-WAN (BGP);
    TC-100: Match: Source Protocol:SD-WAN(BGP), prefix; set: ASN Prepend Count (max 10); verify.
    author: jhuang
    """
    def init(self):
        self.sp_names = ['sqabgp3-ecva', 'sqabgp3-ecvc']
        self.vr_names = ['sqabgp3-VR2', 'sqabgp3-VR3', 'sqabgp3-VR4', 'sqabgp3-VR8', 'sqabgp3-VR9']
        # You can have up to 20 prefixes with pipe symbol:
        # (<redacted-ip>/24|<redacted-ip>/24|<redacted-ip>/24|<redacted-ip>/24|<redacted-ip>/24|<redacted-ip>/24|<redacted-ip>/24|<redacted-ip>/24)
        # and it works as OR.
        self.match_prefix_1 = (lab_credentials.get('ip_0272') + "/24|" + lab_credentials.get('ip_0275') + "/24|" + lab_credentials.get('ip_0280') + "/24|" + lab_credentials.get('ip_0283') + "/24|" + lab_credentials.get('ip_0285') + "/24")
        self.match_prefix_2 = (lab_credentials.get('ip_0273') + "/24|" + lab_credentials.get('ip_0277') + "/24|" + lab_credentials.get('ip_0282') + "/24|" + lab_credentials.get('ip_0284') + "/24|" + lab_credentials.get('ip_0286') + "/24")
        self.unmatch_prefix = "%s/32" % self.bgp_on_vr['3']['subnet'][0]
        # set AS Path Prepend Count to be 1
        self.set_as_path = 10
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "ss-bgp", "prefix": self.match_prefix_1},
                    "set": {"bgp_asn_prepend_cnt": self.set_as_path, "action": "permit"}
                }
            }
        }
        self.rtmap_bgp_out['0']['bgp_103_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "ss-bgp", "prefix": self.match_prefix_2},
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
        self.step.genStep("Verify only matching prefix routes are redistributed with configured AS Prepend Count.")
        # VR2
        sp_adv_to_vr2 = self.BGPCli.filterSubnetTablesByOutboundRules(0, self.spsessions[0], self.vr2_g2)
        self.step.genInfo("sp_adv_to_vr2: %s" % sp_adv_to_vr2)
        vr2_learned = self.vrs[0]['vr_sess'].execute('sh ip bgp neighbors %s routes | tee /append -' % self.ecva_wan1)
        self.step.genInfo("vr2_learned: %s" % vr2_learned)
        for subnet in self.match_prefix_1.split('|'):
            assert_true(subnet in sp_adv_to_vr2)
            assert_true(subnet in vr2_learned)
        assert_true(self.unmatch_prefix not in sp_adv_to_vr2 and self.unmatch_prefix not in vr2_learned)
        # AS Path
        self.step.genStep("For outbound iBGP routes should not appended with ASN")
        vr_s_0 = self.vrs[0]['vr_sess']
        pr_a_s = self.bgp_on_vr['0']['neighbor'][0][1]
        ret2 = verifyRouteAppendedWithASN(vr_s_0, self.ecva_wan1, pr_a_s, self.set_as_path, 'iBGP', sp_adv_to_vr2[0])
        assert_true(ret2)
        # VR3
        sp_adv_to_vr3 = self.BGPCli.filterSubnetTablesByOutboundRules(0, self.spsessions[0], self.vr3_g1)
        self.step.genInfo("sp_adv_to_vr3: %s" % sp_adv_to_vr3)
        vr3_learned = self.vrs[1]['vr_sess'].execute('sh ip bgp neighbors %s routes | tee /append -' % self.ecva_lan0)
        self.step.genInfo("vr3_learned: %s" % vr3_learned)
        for subnet in self.match_prefix_2.split('|'):
            assert_true(subnet in sp_adv_to_vr3)
            assert_true(subnet in vr3_learned)
        assert_true(self.unmatch_prefix not in sp_adv_to_vr3 and self.unmatch_prefix not in vr3_learned)
        # AS Path
        self.step.genStep("For outbound eBGP routes should be appended with ASN")
        vr_s_1 = self.vrs[1]['vr_sess']
        pr_a_s = self.bgp_on_vr['1']['neighbor'][0][1]
        ret3 = verifyRouteAppendedWithASN(vr_s_1, self.ecva_lan0, pr_a_s, self.set_as_path, 'eBGP', sp_adv_to_vr3[0])
        assert_true(ret3)

    def test_TC_100_Source_Protocol_SDWAN_BGP_Match_Prefix_Set_AS_Path(self):
        self.systemVxoaRouteFilterTemp()
