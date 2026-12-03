import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.networking_route_filter_mini_reg,
    pytest.mark.test_tc_105_source_protocol_sdwan_bgp_match_communities_set_nexthop
]
class Test_TC_105_Source_Protocol_SDWAN_BGP_Match_Communities_Set_NextHop(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: SD-WAN (BGP);
    TC-105: Match: Source Protocol:SD-WAN(BGP), communities; set: nexthop;
            Verify matching communities routes are redistributed with configured nexthop.
    author: jhuang
    """
    def init(self):
        self.sp_names = ['sqabgp3-ecva', 'sqabgp3-ecvc']
        self.vr_names = ['sqabgp3-VR2', 'sqabgp3-VR3', 'sqabgp3-VR4', 'sqabgp3-VR8', 'sqabgp3-VR9']
        self.match_comm = str(self.bgp_on_vr['3']['route-map'][0][1]).replace(' ', '|')
        # set NextHop
        self.set_nh = [
            (lab_credentials.get('ip_1249')),
            (lab_credentials.get('ip_1246'))
        ]
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "ss-bgp", "comm_flt": self.match_comm},
                    "set": {"nhop_addr": self.set_nh[0], "action": "permit"}
                }
            }
        }
        self.rtmap_bgp_out['0']['bgp_103_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "ss-bgp", "comm_flt": self.match_comm},
                    "set": {"nhop_addr": self.set_nh[1], "action": "permit"}
                }
            }
        }

    def setupTestScenarios(self):
        self.step.genStep("Config BGP Outbound Route-Map on appliance: %s" % self.sp_names[0])
        self.BGPCli.configBGPOutboundRouteMap(0, self.rtmap_bgp_out['0'])

        self.step.genStep("Re-assign the BGP Outbound Route-Map for two bgp peers on %s" % self.sp_names[0])
        self.spsessions[0].execute('bgp neighbor %s route-map bgp_102_out outbound' % self.vr2_g2)
        self.spsessions[0].execute('bgp neighbor %s route-map bgp_103_out outbound' % self.vr3_g1)
        time.sleep(30)

    def verifyBGPRedistribution(self):
        self.step.genStep("Verify only matching communities routes are redistributed with configured NextHop.")
        # VR2
        sp_adv_to_vr2 = self.BGPCli.filterSubnetTablesByOutboundRules(0, self.spsessions[0], self.vr2_g2)
        self.step.genInfo("sp_adv_to_vr2: %s" % sp_adv_to_vr2)
        # NextHop
        out_2 = self.vrs[0]['vr_sess'].execute('sh ip bgp %s' % sp_adv_to_vr2[0])
        self.step.genInfo(out_2)
        assert_true(str(self.set_nh[0]) in str(out_2))
        # VR3
        sp_adv_to_vr3 = self.BGPCli.filterSubnetTablesByOutboundRules(0, self.spsessions[0], self.vr3_g1)
        self.step.genInfo("sp_adv_to_vr3: %s" % sp_adv_to_vr3)
        # NextHop
        out_3 = self.vrs[1]['vr_sess'].execute('sh ip bgp %s' % sp_adv_to_vr3[0])
        self.step.genInfo(out_3)
        assert_true(str(self.set_nh[1]) in str(out_3))

    def test_TC_105_Source_Protocol_SDWAN_BGP_Match_Communities_Set_NextHop(self):
        self.systemVxoaRouteFilterTemp()
