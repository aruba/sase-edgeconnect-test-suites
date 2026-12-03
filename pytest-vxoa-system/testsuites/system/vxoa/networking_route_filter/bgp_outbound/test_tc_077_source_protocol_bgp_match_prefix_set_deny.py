import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.test_tc_077_source_protocol_bgp_match_prefix_set_deny
]
class Test_TC_077_Source_Protocol_BGP_Match_Prefix_Set_Deny(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: BGP;
    TC-077: Match: Source Protocol:BGP, Prefix; Set: deny;
            Verify matching prefix routes are not advertised to this peer.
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
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "bgp", "prefix": self.match_prefix_1},
                    "set": {"action": "deny"}
                },
                "20": {
                    "self": 20, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "bgp"},
                    "set": {"action": "permit"}
                }
            }
        }
        self.rtmap_bgp_out['0']['bgp_103_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "bgp", "prefix": self.match_prefix_2},
                    "set": {"action": "deny"}
                },
                "20": {
                    "self": 20, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "bgp"},
                    "set": {"action": "permit"}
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
        self.step.genStep("Verify matching prefix routes are not advertised to this peer.")
        # VR2
        sp_adv_to_vr2 = self.BGPCli.filterSubnetTablesByOutboundRules(0, self.spsessions[0], self.vr2_g2)
        self.step.genInfo("sp_adv_to_vr2: %s" % sp_adv_to_vr2)
        vr2_learned = self.vrs[0]['vr_sess'].execute('sh ip bgp neighbors %s routes | tee /append -' % self.ecva_wan1)
        self.step.genInfo("vr2_learned: %s" % vr2_learned)
        for subnet in self.match_prefix_1.split('|'):
            assert_true(subnet not in sp_adv_to_vr2)
            assert_true(subnet not in vr2_learned)
        # bgp learned routes match rule 20 will still be advertised to this peer
        assert_true(self.exp_bgp_route_1 in sp_adv_to_vr2)
        assert_true(self.exp_bgp_route_1 in vr2_learned)
        # VR3
        sp_adv_to_vr3 = self.BGPCli.filterSubnetTablesByOutboundRules(0, self.spsessions[0], self.vr3_g1)
        self.step.genInfo("sp_adv_to_vr3: %s" % sp_adv_to_vr3)
        vr3_learned = self.vrs[1]['vr_sess'].execute('sh ip bgp neighbors %s routes | tee /append -' % self.ecva_lan0)
        self.step.genInfo("vr3_learned: %s" % vr3_learned)
        for subnet in self.match_prefix_2.split('|'):
            assert_true(subnet not in sp_adv_to_vr3)
            assert_true(subnet not in vr3_learned)
        # bgp learned routes match rule 20 will still be advertised to this peer
        assert_true(self.exp_bgp_route_2 in sp_adv_to_vr3)
        assert_true(self.exp_bgp_route_2 in vr3_learned)

    def test_TC_077_Source_Protocol_BGP_Match_Prefix_Set_Deny(self):
        self.systemVxoaRouteFilterTemp()
