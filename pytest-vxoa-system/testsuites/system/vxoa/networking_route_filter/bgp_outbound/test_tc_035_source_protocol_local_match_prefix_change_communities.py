import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.test_tc_035_source_protocol_local_match_prefix_change_communities
]
class Test_TC_035_Source_Protocol_Local_Match_Prefix_Change_Communities(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: Local/Static:
    TC-035: Match: Prefixes; Set: change communities to 111:111; verify.
    author: jhuang
    """
    def init(self):
        self.sp_names = ['sqabgp3-ecva', 'sqabgp3-ecvc']
        self.vr_names = ['sqabgp3-VR2', 'sqabgp3-VR3']
        self.match_prefix = self.bgp_on_sp['0']['subnet'][0]
        self.set_comm = '111:110'
        self.new_comm = '111:111'
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "local", "prefix": self.match_prefix},
                    "set": {"bgp_community": self.set_comm, "action": "permit"}
                }
            }
        }
        self.rtmap_bgp_out['0']['bgp_103_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "local", "prefix": self.match_prefix},
                    "set": {"bgp_community": self.set_comm, "action": "permit"}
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
        vr_subnet = getVRRoutes(self.vrs[0]['vr_sess'])
        ret = self.BGPCli.verifySubnetExported([self.match_prefix], vr_subnet)
        assert_true(ret)

        self.step.genStep("Check VR2 the Commmunities value should be: %s" % self.set_comm)
        output = self.vrs[0]['vr_sess'].execute('sh ip bgp %s' % self.match_prefix, timeout=60)
        self.step.genInfo(output)
        assert_true(self.set_comm in str(output))

        self.step.genStep("Check VR3 the Communities value should be: %s" % self.set_comm)
        output2 = self.vrs[1]['vr_sess'].execute('sh ip bgp %s' % self.match_prefix, timeout=60)
        self.step.genInfo(output2)
        assert_true(self.set_comm in str(output2))

        self.step.genStep('Change Community to be: %s' % self.new_comm)
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "local", "prefix": self.match_prefix},
                    "set": {"bgp_community": self.new_comm, "action": "permit"}
                }
            }
        }
        self.rtmap_bgp_out['0']['bgp_103_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "local", "prefix": self.match_prefix},
                    "set": {"bgp_community": self.new_comm, "action": "permit"}
                }
            }
        }
        self.BGPCli.configBGPOutboundRouteMap(0, self.rtmap_bgp_out['0'])
        time.sleep(15)

        self.step.genStep("Check VR2 the Commmunities value should be: %s" % self.new_comm)
        output3 = self.vrs[0]['vr_sess'].execute('sh ip bgp %s' % self.match_prefix, timeout=60)
        self.step.genInfo(output3)
        assert_true(self.new_comm in str(output3))

        self.step.genStep("Check VR3 the Communities value should be: %s" % self.new_comm)
        output4 = self.vrs[1]['vr_sess'].execute('sh ip bgp %s' % self.match_prefix, timeout=60)
        self.step.genInfo(output4)
        assert_true(self.new_comm in str(output4))

    def test_TC_035_Source_Protocol_Local_Match_Prefix_Change_Communities(self):
        self.systemVxoaRouteFilterTemp()
