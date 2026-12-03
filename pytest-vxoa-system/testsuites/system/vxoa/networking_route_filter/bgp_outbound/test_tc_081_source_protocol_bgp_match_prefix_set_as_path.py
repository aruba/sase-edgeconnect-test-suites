import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.test_tc_081_source_protocol_bgp_match_prefix_set_as_path
]
class Test_TC_081_Source_Protocol_BGP_Match_Prefix_Set_AS_Path(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: BGP;
    TC-081: Match: Source Protocol:BGP, prefix; set: ASN Prepend Count (max 10); verify.
    author: jhuang
    """
    def init(self):
        self.sp_names = ['sqabgp3-ecva']
        self.vr_names = ['sqabgp3-VR2', 'sqabgp3-VR3']
        # You can have up to 20 prefixes with pipe symbol: (<redacted-ip>/24|<redacted-ip>/24|...|<redacted-ip>/24) and it works as OR.
        self.match_prefix_1 = (lab_credentials.get('ip_0127') + "/24|" + lab_credentials.get('ip_0128') + "/24|" + lab_credentials.get('ip_0129') + "/24|" + lab_credentials.get('ip_0130') + "/24|" + lab_credentials.get('ip_0131') + "/24")
        self.match_prefix_2 = (lab_credentials.get('ip_0109') + "/24|" + lab_credentials.get('ip_0110') + "/24|" + lab_credentials.get('ip_0111') + "/24|" + lab_credentials.get('ip_0112') + "/24|" + lab_credentials.get('ip_0113') + "/24")
        self.exp_bgp_route_1 = "%s/32" % self.bgp_on_vr['1']['subnet'][0]
        self.exp_bgp_route_2 = "%s/32" % self.bgp_on_vr['0']['subnet'][0]
        # set AS Path Prepend Count to be 1
        self.set_as_path_1 = 10
        self.set_as_path_2 = 2
        self.set_as_path_3 = 10
        self.set_as_path_4 = 4
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "bgp", "prefix": self.match_prefix_1},
                    "set": {"bgp_asn_prepend_cnt": self.set_as_path_1, "action": "permit"}
                },
                "20": {
                    "self": 20, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "bgp"},
                    "set": {"bgp_asn_prepend_cnt": self.set_as_path_2, "action": "permit"}
                }
            }
        }
        self.rtmap_bgp_out['0']['bgp_103_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "bgp", "prefix": self.match_prefix_2},
                    "set": {"bgp_asn_prepend_cnt": self.set_as_path_3, "action": "permit"}
                },
                "20": {
                    "self": 20, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "bgp"},
                    "set": {"bgp_asn_prepend_cnt": self.set_as_path_4, "action": "permit"}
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
        self.step.genStep("Verify matching prefix routes are redistributed with configured AS Prepend Count.")
        # VR2
        vr2_learned = self.vrs[0]['vr_sess'].execute('sh ip bgp neighbors %s routes | tee /append -' % self.ecva_wan1)
        self.step.genInfo("vr2_learned: %s" % vr2_learned)
        # AS Path
        self.step.genStep("For outbound iBGP routes should not appended with ASN")
        vr_s_0 = self.vrs[0]['vr_sess']
        pr_a_s = self.bgp_on_vr['0']['neighbor'][0][1]
        exp_route_1 = self.match_prefix_1.split('|')[0]
        ret2 = verifyRouteAppendedWithASN(vr_s_0, self.ecva_wan1, pr_a_s, self.set_as_path_1, 'iBGP', exp_route_1)
        assert_true(ret2)
        exp_route_2 = self.exp_bgp_route_1
        ret2 = verifyRouteAppendedWithASN(vr_s_0, self.ecva_wan1, pr_a_s, self.set_as_path_2, 'iBGP', exp_route_2)
        assert_true(ret2)

        # VR3
        vr3_learned = self.vrs[1]['vr_sess'].execute('sh ip bgp neighbors %s routes | tee /append -' % self.ecva_lan0)
        self.step.genInfo("vr3_learned: %s" % vr3_learned)
        # AS Path
        self.step.genStep("For outbound eBGP routes should be appended with ASN")
        vr_s_1 = self.vrs[1]['vr_sess']
        pr_a_s = self.bgp_on_vr['1']['neighbor'][0][1]
        exp_route_3 = self.match_prefix_2.split('|')[0]
        ret3 = verifyRouteAppendedWithASN(vr_s_1, self.ecva_lan0, pr_a_s, self.set_as_path_3, 'eBGP', exp_route_3)
        assert_true(ret3)
        exp_route_4 = self.exp_bgp_route_2
        ret4 = verifyRouteAppendedWithASN(vr_s_1, self.ecva_lan0, pr_a_s, self.set_as_path_4, 'eBGP', exp_route_4)
        assert_true(ret4)

    def test_TC_081_Source_Protocol_BGP_Match_Prefix_Set_AS_Path(self):
        self.systemVxoaRouteFilterTemp()
