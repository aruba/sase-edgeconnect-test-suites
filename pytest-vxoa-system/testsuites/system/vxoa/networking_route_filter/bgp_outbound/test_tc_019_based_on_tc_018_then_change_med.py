import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.networking_route_filter_mini_reg,
    pytest.mark.test_tc_019_based_on_tc_018_then_change_med
]
class Test_TC_019_Based_On_TC_018_Then_Change_MED(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: SD-WAN (Local/Static)
    TC-019: Match: SD-WAN Fabric & communities; Set: Change MED to 60; verify.
    author: jhuang
    """
    def init(self):
        self.sp_names = ['sqabgp3-ecva', 'sqabgp3-ecvc']
        self.vr_names = ['sqabgp3-VR2']
        self.match_prefix = self.bgp_on_sp['1']['subnet'][0]
        self.match_comm = self.subnet_shared_matrix['1']['adv_bgp_community'][1]
        self.set_med = 55
        self.new_med = 66
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "subshare", "comm_flt": self.match_comm},
                    "set": {"bgp_med": self.set_med, "action": "permit"}
                },
                "20": {
                    "self": 20, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "subshare"},
                    "set": {"bgp_med": self.set_med, "action": "permit"}
                }
            }
        }

        # enable advertised bgp communities
        self.subnet_shared_matrix['1']['adv_bgp_community'][0] = 'enable'

    def setupTestScenarios(self):
        self.step.genStep("Config BGP Outbound Route-Map on appliance: %s" % self.sp_names[0])
        self.BGPCli.configBGPOutboundRouteMap(0, self.rtmap_bgp_out['0'])

        self.step.genStep("Enable advertised bgp communities on appliance: %s" % self.sp_names[1])
        self.spsessions[1].execute('system auto-subnet add-lcl-communities')

    def verifyBGPRedistribution(self):
        self.step.genStep("You should see this configured prefix in router's show ip route bgp output.")
        output = self.vrs[0]['vr_sess'].execute('sh ip bgp %s' % self.match_prefix, timeout=60)
        self.step.genInfo(output)
        self.step.genStep("And Communities should be: %s" % self.match_comm)
        assert_true(self.match_comm in str(output))
        self.step.genStep("And Metric should be: %s" % self.set_med)
        metric_str = 'metric %s' % self.set_med
        assert_true(metric_str in str(output))

        self.step.genStep('Change MED to be: %s' % self.new_med)
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "subshare", "comm_flt": self.match_comm},
                    "set": {"bgp_med": self.new_med, "action": "permit"}
                },
                "20": {
                    "self": 20, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "subshare"},
                    "set": {"bgp_med": self.new_med, "action": "permit"}
                }
            }
        }
        self.BGPCli.configBGPOutboundRouteMap(0, self.rtmap_bgp_out['0'])
        time.sleep(15)

        self.step.genStep("Check VR new metric value should be: %s" % self.new_med)
        output2 = self.vrs[0]['vr_sess'].execute('sh ip bgp %s' % self.match_prefix, timeout=60)
        self.step.genInfo(output2)
        metric_str2 = 'metric %s' % self.new_med
        assert_true(metric_str2 in str(output2))

    def test_TC_019_Based_On_TC_018_Then_Change_MED(self):
        self.systemVxoaRouteFilterTemp()
