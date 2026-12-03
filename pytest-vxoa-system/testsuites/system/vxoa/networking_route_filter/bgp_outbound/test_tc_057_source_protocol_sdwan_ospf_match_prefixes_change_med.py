import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.test_tc_057_source_protocol_sdwan_ospf_match_prefixes_change_med
]
class Test_TC_057_Source_Protocol_SDWAN_OSPF_Match_Prefixes_Change_MED(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: SD-WAN (OSPF);
    TC-057: Match: SD-WAN (OSPF),Prefixes; Set: MED to 95; verify.
    author: jhuang
    """
    def init(self):
        self.sp_names = ['sqabgp3-ecva', 'sqabgp3-ecvc']
        self.vr_names = ['sqabgp3-VR2', 'sqabgp3-VR3', 'sqabgp3-VR4', 'sqabgp3-VR8', 'sqabgp3-VR9']
        # You can have up to 20 prefixes with pipe symbol:
        # (<redacted-ip>/24|<redacted-ip>/24|<redacted-ip>/24|<redacted-ip>/24|<redacted-ip>/24|<redacted-ip>/24|<redacted-ip>/24|<redacted-ip>/24)
        # and it works as OR.
        self.match_prefix_1 = (lab_credentials.get('ip_0387') + "/24|" + lab_credentials.get('ip_0390') + "/24|" + lab_credentials.get('ip_0392') + "/24|" + lab_credentials.get('ip_0396') + "/24|" + lab_credentials.get('ip_0399') + "/24")
        self.match_prefix_2 = (lab_credentials.get('ip_0388') + "/24|" + lab_credentials.get('ip_0391') + "/24|" + lab_credentials.get('ip_0394') + "/24|" + lab_credentials.get('ip_0397') + "/24|" + lab_credentials.get('ip_0400') + "/24")
        self.set_med_1 = 88
        self.set_med_2 = 99
        self.exp_med_1 = 'metric %s' % self.set_med_1
        self.exp_med_2 = 'metric %s' % self.set_med_2
        # change MED
        self.set_med_3 = 85
        self.set_med_4 = 95
        self.exp_med_3 = 'metric %s' % self.set_med_3
        self.exp_med_4 = 'metric %s' % self.set_med_4
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "ss-ospf", "prefix": self.match_prefix_1},
                    "set": {"bgp_med": self.set_med_1, "action": "permit"}
                }
            }
        }
        self.rtmap_bgp_out['0']['bgp_103_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "ss-ospf", "prefix": self.match_prefix_2},
                    "set": {"bgp_med": self.set_med_2, "action": "permit"}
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
        self.step.genStep("Verify matched remote OSPF routes are redistributed with configured MED.")
        # VR2
        self.step.genInfo("VR2 exp_med: %s" % self.exp_med_1)
        out_2 = self.vrs[0]['vr_sess'].execute('sh ip bgp %s' % self.match_prefix_1.split('|')[0])
        self.step.genInfo(out_2)
        assert_true(self.exp_med_1 in str(out_2))
        # VR3
        self.step.genInfo("VR3 exp_med: %s" % self.exp_med_2)
        out_3 = self.vrs[1]['vr_sess'].execute('sh ip bgp %s' % self.match_prefix_2.split('|')[0])
        self.step.genInfo(out_3)
        assert_true(self.exp_med_2 in str(out_3))

    def additionalTestingAndValidation(self):
        # Change MED
        self.step.genStep('BGP peer to VR2 outbound route-map change MED to be: %s' % self.set_med_3)
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "ss-ospf", "prefix": self.match_prefix_1},
                    "set": {"bgp_med": self.set_med_3, "action": "permit"}
                }
            }
        }
        self.step.genStep('BGP peer to VR3 outbound route-map change MED to be: %s' % self.set_med_4)
        self.rtmap_bgp_out['0']['bgp_103_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "ss-ospf", "prefix": self.match_prefix_2},
                    "set": {"bgp_med": self.set_med_4, "action": "permit"}
                }
            }
        }
        self.BGPCli.configBGPOutboundRouteMap(0, self.rtmap_bgp_out['0'])
        time.sleep(15)
        self.step.genStep("Verify matched remote OSPF routes are redistributed with changed MED.")
        # VR2
        self.step.genInfo("VR2 exp_med: %s" % self.exp_med_3)
        out_2 = self.vrs[0]['vr_sess'].execute('sh ip bgp %s' % self.match_prefix_1.split('|')[0])
        self.step.genInfo(out_2)
        assert_true(self.exp_med_3 in str(out_2))
        # VR3
        self.step.genInfo("VR3 exp_med: %s" % self.exp_med_4)
        out_3 = self.vrs[1]['vr_sess'].execute('sh ip bgp %s' % self.match_prefix_2.split('|')[0])
        self.step.genInfo(out_3)
        assert_true(self.exp_med_4 in str(out_3))

    def test_TC_057_Source_Protocol_SDWAN_OSPF_Match_Prefixes_Change_MED(self):
        self.systemVxoaRouteFilterTemp()
