import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.networking_route_filter_mini_reg,
    pytest.mark.test_tc_024_create_bgp_outbound_routemap_and_assign_to_two_bgp_peers
]
class Test_TC_024_Create_BGP_Outbound_RouteMap_And_Assign_To_Two_BGP_Peers(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: SD-WAN (Local/Static)
    TC-024: Create bgp outbound routemap; assign it to two bgp peers; verify it works.
    author: jhuang
    """
    def init(self):
        self.sp_names = ['sqabgp3-ecva', 'sqabgp3-ecvc']
        self.vr_names = ['sqabgp3-VR2', 'sqabgp3-VR3']
        self.match_prefix = self.bgp_on_sp['1']['subnet'][0]
        self.set_nh = (lab_credentials.get('ip_1246'))
        # create bgp outbound route-map bgp_out
        self.rtmap_bgp_out['0']['bgp_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "subshare"},
                    "set": {"nhop_addr": self.set_nh, "action": "permit"}
                }
            }
        }

    def setupTestScenarios(self):
        self.step.genStep("Config BGP Outbound Route-Map on appliance: %s" % self.sp_names[0])
        self.BGPCli.configBGPOutboundRouteMap(0, self.rtmap_bgp_out['0'])

        self.step.genStep("Assign the route-map bgp_out to two bgp peers on appliance: %s" % self.sp_names[0])
        self.spsessions[0].execute('bgp neighbor %s route-map bgp_out outbound' % self.vr2_g2)
        self.spsessions[0].execute('bgp neighbor %s route-map bgp_out outbound' % self.vr3_g1)
        time.sleep(15)

    def verifyBGPRedistribution(self):
        self.step.genStep("Verify appliance redistributes route with configured IP: %s" % self.set_nh)

        self.step.genStep("Check VR2 the next-hop value should be: %s" % self.set_nh)
        cmd_1 = 'sh ip bgp neighbors %s routes | include %s' % (self.ecva_wan1, self.match_prefix)
        out_1 = self.vrs[0]['vr_sess'].execute(cmd_1)
        self.step.genInfo(out_1)
        assert_true(self.set_nh in str(out_1))

        self.step.genStep("uncomment below verification once VXOA-51096 is fixed.")
        # Todo: uncomment below verification once VXOA-51096 is fixed.
        # self.step.genStep("Check VR3 the next-hop value should be: %s" % self.set_nh)
        # cmd_2 = 'sh ip bgp neighbors %s routes | include %s' % (self.ecva_lan0, self.match_prefix)
        # out_2 = self.vrs[1]['vr_sess'].execute(cmd_2)
        # self.step.genInfo(out_2)
        # assert_true(self.set_nh in str(out_2))

    def test_TC_024_Create_BGP_Outbound_RouteMap_And_Assign_To_Two_BGP_Peers(self):
        self.systemVxoaRouteFilterTemp()
