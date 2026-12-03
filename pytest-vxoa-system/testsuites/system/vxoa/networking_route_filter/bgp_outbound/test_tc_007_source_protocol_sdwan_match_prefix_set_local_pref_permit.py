import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.test_tc_007_source_protocol_sdwan_match_prefix_set_local_pref_permit
]
class Test_TC_007_Source_Protocol_SDWAN_Match_Prefix_Set_Local_Pref_Permit(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: SD-WAN (Local/Static)
    TC-007: Match: SD-WAN Fabric & Prefix; set: allow (check Permit); verify this prefix redistributed to the peer.
    author: jhuang
    """
    def init(self):
        self.sp_names = ['sqabgp3-ecva', 'sqabgp3-ecvc']
        self.vr_names = ['sqabgp3-VR2']
        self.match_prefix = self.bgp_on_sp['1']['subnet'][0]
        self.set_local_pref = 1234
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "subshare", "prefix": self.match_prefix},
                    "set": {"bgp_lcl_pref": self.set_local_pref, "action": "permit"}
                },
                "20": {
                    "self": 20, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "subshare"},
                    "set": {"bgp_lcl_pref": self.set_local_pref, "action": "permit"}
                }
            }
        }

    def setupTestScenarios(self):
        self.step.genStep("Config BGP Outbound Route-Map on appliance: %s" % self.sp_names[0])
        self.BGPCli.configBGPOutboundRouteMap(0, self.rtmap_bgp_out['0'])

    def verifyBGPRedistribution(self):
        self.step.genStep("You should see this configured prefix in router's show ip route bgp output.")
        output = self.vrs[0]['vr_sess'].execute('sh ip bgp neighbors %s routes | tee /append -' % self.ecva_wan1)
        self.step.genInfo(output)
        assert_true(self.match_prefix in str(output))

        self.step.genStep("And Local Pref should be: %s" % self.set_local_pref)
        output = self.vrs[0]['vr_sess'].execute('sh ip bgp %s' % self.match_prefix, timeout=60)
        self.step.genInfo(output)
        local_pref_str = 'localpref %s' % self.set_local_pref
        assert_true(local_pref_str in str(output))

    def test_TC_007_Source_Protocol_SDWAN_Match_Prefix_Set_Local_Pref_Permit(self):
        self.systemVxoaRouteFilterTemp()
