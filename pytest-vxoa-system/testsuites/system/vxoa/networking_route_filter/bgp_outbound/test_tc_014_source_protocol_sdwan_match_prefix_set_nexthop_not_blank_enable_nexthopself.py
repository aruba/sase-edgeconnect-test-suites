import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.test_tc_014_source_protocol_sdwan_match_prefix_set_nexthop_not_blank_enable_nexthopself
]
class Test_TC_014_Source_Protocol_SDWAN_Match_Prefix_Set_NextHop_Not_Blank_Enable_NextHopSelf(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: SD-WAN (Local/Static)
    TC-014: Match: SD-WAN Fabric & Prefixes; Set: Next hop with some IP address in the field;
            Also, enable "next-hop-self" in update peer dialog box;
            Verify appliance redistributes route with configured IP only not self IP.
    author: jhuang
    """
    def init(self):
        self.sp_names = ['sqabgp3-ecva', 'sqabgp3-ecvc']
        self.vr_names = ['sqabgp3-VR2']
        self.match_prefix = self.bgp_on_sp['1']['subnet'][0]
        self.set_nh = (lab_credentials.get('ip_1246'))
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "subshare", "prefix": self.match_prefix},
                    "set": {"nhop_addr": self.set_nh, "action": "permit"}
                },
                "20": {
                    "self": 20, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "subshare"},
                    "set": {"nhop_addr": self.set_nh, "action": "permit"}
                }
            }
        }

    def setupTestScenarios(self):
        self.step.genStep("Config BGP Outbound Route-Map on appliance: %s" % self.sp_names[0])
        self.BGPCli.configBGPOutboundRouteMap(0, self.rtmap_bgp_out['0'])

    def verifyBGPRedistribution(self):
        self.step.genStep("Verify appliance redistributes route with configured IP: %s" % self.set_nh)

        self.step.genStep("Check VR the next-hop value should be: %s" % self.set_nh)
        cmd_1 = 'sh ip bgp neighbors %s routes | include %s' % (self.ecva_wan1, self.match_prefix)
        output = self.vrs[0]['vr_sess'].execute(cmd_1)
        self.step.genInfo(output)
        assert_true(self.set_nh in str(output))

    def test_TC_014_Source_Protocol_SDWAN_Match_Prefix_Set_NextHop_Not_Blank_Enable_NextHopSelf(self):
        self.systemVxoaRouteFilterTemp()
