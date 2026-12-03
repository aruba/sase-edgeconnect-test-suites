import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.test_tc_078_source_protocol_bgp_match_prefix_set_med
]
class Test_TC_078_Source_Protocol_BGP_Match_Prefix_Set_MED(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: BGP;
    TC-078: Match: Source Protocol:BGP, Prefix; set: MED-30;
            Verify only matching prefix routes are redistributed with configured MED.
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
        # set MED
        self.set_med = [30, 33, 40, 44]
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "bgp", "prefix": self.match_prefix_1},
                    "set": {"bgp_med": self.set_med[0], "action": "permit"}
                },
                "20": {
                    "self": 20, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "bgp"},
                    "set": {"bgp_med": self.set_med[1], "action": "permit"}
                }
            }
        }
        self.rtmap_bgp_out['0']['bgp_103_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "bgp", "prefix": self.match_prefix_2},
                    "set": {"bgp_med": self.set_med[2], "action": "permit"}
                },
                "20": {
                    "self": 20, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "bgp"},
                    "set": {"bgp_med": self.set_med[3], "action": "permit"}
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
        self.step.genStep("Verify only matching prefix routes are redistributed with configured MED.")
        # VR2 MED
        out_1 = self.vrs[0]['vr_sess'].execute('sh ip bgp %s' % self.match_prefix_1.split('|')[0])
        self.step.genInfo(out_1)
        assert_true(str("metric %s" % self.set_med[0]) in str(out_1))
        out_2 = self.vrs[0]['vr_sess'].execute('sh ip bgp %s' % self.exp_bgp_route_1)
        self.step.genInfo(out_2)
        assert_true(str("metric %s" % self.set_med[1]) in str(out_2))
        # VR3 MED
        out_3 = self.vrs[1]['vr_sess'].execute('sh ip bgp %s' % self.match_prefix_2.split('|')[0])
        self.step.genInfo(out_3)
        assert_true(str("metric %s" % self.set_med[2]) in str(out_3))
        out_4 = self.vrs[1]['vr_sess'].execute('sh ip bgp %s' % self.exp_bgp_route_2)
        self.step.genInfo(out_4)
        assert_true(str("metric %s" % self.set_med[3]) in str(out_4))

    def test_TC_078_Source_Protocol_BGP_Match_Prefix_Set_MED(self):
        self.systemVxoaRouteFilterTemp()
