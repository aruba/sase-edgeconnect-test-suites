import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.test_tc_008_source_protocol_sdwan_match_prefix_set_med_55
]
class Test_TC_008_Source_Protocol_SDWAN_Match_Prefix_Set_MED_55(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: SD-WAN (Local/Static)
    TC-008: Match: SD-WAN Fabric & Prefixes; Set: MED: 55; verify.
    author: jhuang
    """
    def init(self):
        self.sp_names = ['sqabgp3-ecva', 'sqabgp3-ecvc']
        self.vr_names = ['sqabgp3-VR2']
        self.match_prefix = self.bgp_on_sp['1']['subnet'][0]
        self.set_local_pref = 1234
        self.set_med = 55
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

        self.step.genStep("You should see this configured prefix in router's show ip route bgp output.")
        output = self.vrs[0]['vr_sess'].execute('sh ip bgp %s' % self.match_prefix, timeout=60)
        self.step.genInfo(output)
        metric_str = 'metric %s' % self.set_med
        assert_true(metric_str in str(output))

    def test_TC_008_Source_Protocol_SDWAN_Match_Prefix_Set_MED_55(self):
        self.systemVxoaRouteFilterTemp()
