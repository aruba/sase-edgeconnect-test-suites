import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.networking_route_filter_mini_reg,
    pytest.mark.test_tc_009_based_on_tc_008_then_change_med_to_be_60
]
class Test_TC_009_Based_On_TC_008_Then_Change_MED_To_Be_60(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: SD-WAN (Local/Static)
    TC-009: Match: SD-WAN Fabric & Prefixes (same as above test case); Set: Change MED to 60;
            Verify new MED value applied to this prefix immediately.
    author: jhuang
    """
    def init(self):
        self.sp_names = ['sqabgp3-ecva', 'sqabgp3-ecvc']
        self.vr_names = ['sqabgp3-VR2']
        self.match_prefix = self.bgp_on_sp['1']['subnet'][0]
        self.set_local_pref = 1234
        self.set_med = 55
        self.new_med = 60
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "subshare", "prefix": self.match_prefix},
                    "set": {"bgp_lcl_pref": self.set_local_pref, "bgp_med": self.set_med, "action": "permit"}
                },
                "20": {
                    "self": 20, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "subshare"},
                    "set": {"bgp_lcl_pref": self.set_local_pref, "bgp_med": self.set_med, "action": "permit"}
                }
            }
        }

    def setupTestScenarios(self):
        self.step.genStep("Config BGP Outbound Route-Map on appliance: %s" % self.sp_names[0])
        self.BGPCli.configBGPOutboundRouteMap(0, self.rtmap_bgp_out['0'])

    def verifyBGPRedistribution(self):
        self.step.genStep("Verify this prefix redistributed to the peer.")
        vr_subnet = getVRRoutes(self.vrs[0]['vr_sess'])
        ret = self.BGPCli.verifySubnetExported([self.match_prefix], vr_subnet)
        assert_true(ret)

        self.step.genStep("Check VR the metric value should be: %s" % self.set_med)
        output = self.vrs[0]['vr_sess'].execute('sh ip bgp %s' % self.match_prefix, timeout=60)
        self.step.genInfo(output)
        metric_str = 'metric %s' % self.set_med
        assert_true(metric_str in str(output))

        self.step.genStep('Change MED to be: %s' % self.new_med)
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "subshare", "prefix": self.match_prefix},
                    "set": {"bgp_lcl_pref": self.set_local_pref, "bgp_med": self.new_med, "action": "permit"}
                },
                "20": {
                    "self": 20, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "subshare"},
                    "set": {"bgp_lcl_pref": self.set_local_pref, "bgp_med": self.new_med, "action": "permit"}
                }
            }
        }
        self.BGPCli.configBGPOutboundRouteMap(0, self.rtmap_bgp_out['0'])
        time.sleep(15)

        self.step.genStep("Check VR new metric value should be: %s" % self.set_med)
        output2 = self.vrs[0]['vr_sess'].execute('sh ip bgp %s' % self.match_prefix, timeout=60)
        self.step.genInfo(output2)
        metric_str2 = 'metric %s' % self.new_med
        assert_true(metric_str2 in str(output2))

    def test_TC_009_Based_On_TC_008_Then_Change_MED_To_Be_60(self):
        self.systemVxoaRouteFilterTemp()
