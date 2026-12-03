import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.test_tc_036_source_protocol_local_match_prefix_set_nexthop_blank
]
class Test_TC_036_Source_Protocol_Local_Match_Prefix_Set_NextHop_Blank(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: Local/Static:
    TC-036: Match: Prefixes; Set: Next hop & leave the field blank;
            Verify appliance advertises routes with its own NH in ebgp case.
    author: jhuang
    """
    def init(self):
        self.sp_names = ['sqabgp3-ecva', 'sqabgp3-ecvc']
        self.vr_names = ['sqabgp3-VR2', 'sqabgp3-VR3']
        self.match_prefix = self.bgp_on_sp['0']['subnet'][0]
        #self.set_nh = ''
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "local", "prefix": self.match_prefix},
                    "set": {"action": "permit"}
                }
            }
        }
        self.rtmap_bgp_out['0']['bgp_103_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "local", "prefix": self.match_prefix},
                    "set": {"action": "permit"}
                }
            }
        }

    def setupTestScenarios(self):
        self.step.genStep("Config BGP Outbound Route-Map on appliance: %s" % self.sp_names[0])
        self.BGPCli.configBGPOutboundRouteMap(0, self.rtmap_bgp_out['0'])

        self.step.genStep("Re-assign the BGP Outbound Route-Map for two bgp peers on %s" % self.sp_names[0])
        self.spsessions[0].execute('bgp neighbor %s route-map bgp_102_out outbound' % self.vr2_g2)
        self.spsessions[0].execute('bgp neighbor %s route-map bgp_103_out outbound' % self.vr3_g1)
        time.sleep(15)

    def verifyBGPRedistribution(self):
        self.step.genStep("Verify this prefix redistributed to the peer.")
        vr2_subnet = getVRRoutes(self.vrs[0]['vr_sess'])
        ret = self.BGPCli.verifySubnetExported([self.match_prefix], vr2_subnet)
        assert_true(ret)
        vr3_subnet = getVRRoutes(self.vrs[1]['vr_sess'])
        ret = self.BGPCli.verifySubnetExported([self.match_prefix], vr3_subnet)
        assert_true(ret)

        self.step.genStep("Verify appliance redistributes route with interface IP that peer is connected on")

        self.step.genStep("Check VR2 the next-hop value should be: %s" % self.ecva_wan1)
        cmd_2 = 'sh ip bgp neighbors %s routes | include %s' % (self.ecva_wan1, self.match_prefix)
        output_2 = self.vrs[0]['vr_sess'].execute(cmd_2)
        self.step.genInfo(output_2)
        assert_true(self.ecva_wan1 in str(output_2))

        self.step.genStep("Check VR3 the next-hop value should be: %s" % self.ecva_lan0)
        cmd_3 = 'sh ip bgp neighbors %s routes | include %s' % (self.ecva_lan0, self.match_prefix)
        output_3 = self.vrs[1]['vr_sess'].execute(cmd_3)
        self.step.genInfo(output_3)
        assert_true(self.ecva_lan0 in str(output_3))

    def test_TC_036_Source_Protocol_Local_Match_Prefix_Set_NextHop_Blank(self):
        self.systemVxoaRouteFilterTemp()
