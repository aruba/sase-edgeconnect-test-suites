import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.networking_route_filter_mini_reg,
    pytest.mark.test_tc_015_source_protocol_sdwan_match_prefix_set_nexthop_not_blank_change_ip
]
class Test_TC_015_Source_Protocol_SDWAN_Match_Prefix_Set_NextHop_Not_Blank_Change_IP(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: SD-WAN (Local/Static)
    TC-015: Match: SD-WAN Fabric & Prefixes; Set: Next hop to different ip than previous test case; verify.
    author: jhuang
    """
    def init(self):
        self.sp_names = ['sqabgp3-ecva', 'sqabgp3-ecvc']
        self.vr_names = ['sqabgp3-VR2', 'sqabgp3-VR3']
        self.match_prefix = self.bgp_on_sp['1']['subnet'][0]
        self.set_nh = (lab_credentials.get('ip_1246'))
        self.new_nh = (lab_credentials.get('ip_1245'))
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
        self.rtmap_bgp_out['0']['bgp_103_out'] = {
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

        self.step.genStep("Check VR2 the next-hop value should be: %s" % self.set_nh)
        cmd_2 = 'sh ip bgp neighbors %s routes | include %s' % (self.ecva_wan1, self.match_prefix)
        out_2 = self.vrs[0]['vr_sess'].execute(cmd_2)
        self.step.genInfo(out_2)
        assert_true(self.set_nh in str(out_2))

        self.step.genStep("Check VR3 the next-hop value should be: %s" % self.set_nh)
        cmd_3 = 'sh ip bgp neighbors %s routes | include %s' % (self.ecva_lan0, self.match_prefix)
        out_3 = self.vrs[1]['vr_sess'].execute(cmd_3)
        self.step.genInfo(out_3)
        assert_true(self.set_nh in str(out_3))

        self.step.genStep('Change NextHop to be: %s' % self.new_nh)
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "subshare", "prefix": self.match_prefix},
                    "set": {"nhop_addr": self.new_nh, "action": "permit"}
                },
                "20": {
                    "self": 20, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "subshare"},
                    "set": {"nhop_addr": self.new_nh, "action": "permit"}
                }
            }
        }
        self.rtmap_bgp_out['0']['bgp_103_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "subshare", "prefix": self.match_prefix},
                    "set": {"nhop_addr": self.new_nh, "action": "permit"}
                },
                "20": {
                    "self": 20, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "subshare"},
                    "set": {"nhop_addr": self.new_nh, "action": "permit"}
                }
            }
        }
        self.BGPCli.configBGPOutboundRouteMap(0, self.rtmap_bgp_out['0'])
        time.sleep(15)

        self.step.genStep("Check VR2 the next-hop value should be: %s" % self.new_nh)
        cmd_2 = 'sh ip bgp neighbors %s routes | include %s' % (self.ecva_wan1, self.match_prefix)
        out_2 = self.vrs[0]['vr_sess'].execute(cmd_2)
        self.step.genInfo(out_2)
        assert_true(self.new_nh in str(out_2))

        self.step.genStep("Check VR3 the next-hop value should be: %s" % self.new_nh)
        cmd_3 = 'sh ip bgp neighbors %s routes | include %s' % (self.ecva_lan0, self.match_prefix)
        out_3 = self.vrs[1]['vr_sess'].execute(cmd_3)
        self.step.genInfo(out_3)
        assert_true(self.new_nh in str(out_3))

    def test_TC_015_Source_Protocol_SDWAN_Match_Prefix_Set_NextHop_Not_Blank_Change_IP(self):
        self.systemVxoaRouteFilterTemp()
