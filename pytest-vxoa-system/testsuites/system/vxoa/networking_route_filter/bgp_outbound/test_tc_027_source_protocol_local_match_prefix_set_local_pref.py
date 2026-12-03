import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.test_tc_027_source_protocol_local_match_prefix_set_local_pref
]
class Test_TC_027_Source_Protocol_Local_Match_Prefix_Set_Local_Pref(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: Local/Static:
    TC-027: Match: Prefixes; Set: Local Pref; verify.
    author: jhuang
    """
    def init(self):
        self.sp_names = ['sqabgp3-ecva', 'sqabgp3-ecvc']
        self.vr_names = ['sqabgp3-VR2']
        self.match_prefix = self.bgp_on_sp['0']['subnet'][0]
        self.set_local_pref = 110
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "local", "prefix": self.match_prefix},
                    "set": {"bgp_lcl_pref": self.set_local_pref, "action": "permit"}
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
        self.step.genStep("And Local Pref should be: %s" % self.set_local_pref)
        local_pref_str = 'localpref %s' % self.set_local_pref
        assert_true(local_pref_str in str(output))

    def test_TC_027_Source_Protocol_Local_Match_Prefix_Set_Local_Pref(self):
        self.systemVxoaRouteFilterTemp()
