import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.networking_route_filter_mini_reg,
    pytest.mark.test_tc_012_source_protocol_sdwan_match_prefix_set_nexthop_blank
]
class Test_TC_012_Source_Protocol_SDWAN_Match_Prefix_Set_NextHop_Blank(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: SD-WAN (Local/Static)
    TC-012: Match: SD-WAN Fabric & Prefixes; Set: Next hop but leave the field blank;
            Verify appliance redistributes route with its own IP (interface IP that peer is connected on).
    author: jhuang
    """
    def init(self):
        self.sp_names = ['sqabgp3-ecva', 'sqabgp3-ecvc']
        self.vr_names = ['sqabgp3-VR2']
        self.match_prefix = self.bgp_on_sp['1']['subnet'][0]
        #self.set_nh = ''
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "subshare", "prefix": self.match_prefix},
                    "set": {"action": "permit"}
                },
                "20": {
                    "self": 20, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "subshare"},
                    "set": {"action": "permit"}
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

        self.step.genStep("Verify appliance redistributes route with interface IP that peer is connected on")

        self.step.genStep("Check VR the next-hop value should be: %s" % self.ecva_wan1)
        cmd_1 = 'sh ip bgp neighbors %s routes | include %s' % (self.ecva_wan1, self.match_prefix)
        output = self.vrs[0]['vr_sess'].execute(cmd_1)
        self.step.genInfo(output)
        assert_true(self.ecva_wan1 in str(output))

    def test_TC_012_Source_Protocol_SDWAN_Match_Prefix_Set_NextHop_Blank(self):
        self.systemVxoaRouteFilterTemp()
