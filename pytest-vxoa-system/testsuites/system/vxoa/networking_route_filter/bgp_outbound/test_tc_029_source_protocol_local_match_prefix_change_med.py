import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.networking_route_filter_mini_reg,
    pytest.mark.test_tc_029_source_protocol_local_match_prefix_change_med
]
class Test_TC_029_Source_Protocol_Local_Match_Prefix_Change_MED(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: Local/Static:
    TC-028: Match: Prefixes; Set: MED to 77; verify.
    author: jhuang
    """
    def init(self):
        self.sp_names = ['sqabgp3-ecva', 'sqabgp3-ecvc']
        self.vr_names = ['sqabgp3-VR2']
        self.match_prefix = self.bgp_on_sp['0']['subnet'][0]
        self.set_med = 70
        self.new_med = 79
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "local", "prefix": self.match_prefix},
                    "set": {"bgp_med": self.set_med, "action": "permit"}
                }
            }
        }

    def setupTestScenarios(self):
        self.step.genStep("Config BGP Outbound Route-Map on appliance: %s" % self.sp_names[0])
        self.BGPCli.configBGPOutboundRouteMap(0, self.rtmap_bgp_out['0'])

        self.step.genStep("Re-assign the BGP Outbound Route-Map for bgp peer: %s" % self.vr2_g2)
        self.spsessions[0].execute('bgp neighbor %s route-map bgp_102_out outbound' % self.vr2_g2)
        time.sleep(15)

    def verifyBGPRedistribution(self):
        self.step.genStep("You should see this configured prefix in router's show ip route bgp output.")
        output = self.vrs[0]['vr_sess'].execute('sh ip bgp %s' % self.match_prefix, timeout=60)
        self.step.genInfo(output)
        assert_true('Network not in table' not in str(output))
        self.step.genStep("And metric should be: %s" % self.set_med)
        med_str = 'metric %s' % self.set_med
        assert_true(med_str in str(output))

        self.step.genStep('Change MED to be: %s' % self.new_med)
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "local", "prefix": self.match_prefix},
                    "set": {"bgp_med": self.new_med, "action": "permit"}
                }
            }
        }
        self.BGPCli.configBGPOutboundRouteMap(0, self.rtmap_bgp_out['0'])
        time.sleep(15)

        self.step.genStep("Check VR2 new metric value should be: %s" % self.new_med)
        output2 = self.vrs[0]['vr_sess'].execute('sh ip bgp %s' % self.match_prefix, timeout=60)
        self.step.genInfo(output2)
        metric_str2 = 'metric %s' % self.new_med
        assert_true(metric_str2 in str(output2))

    def test_TC_029_Source_Protocol_Local_Match_Prefix_Change_MED(self):
        self.systemVxoaRouteFilterTemp()
