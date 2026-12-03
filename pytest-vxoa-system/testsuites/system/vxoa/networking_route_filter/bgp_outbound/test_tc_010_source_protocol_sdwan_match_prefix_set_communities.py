import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.test_tc_010_source_protocol_sdwan_match_prefix_set_communities
]
class Test_TC_010_Source_Protocol_SDWAN_Match_Prefix_Set_Communities(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: SD-WAN (Local/Static)
    TC-010: Match: SD-WAN Fabric & Prefixes; Set: communities; verify.
    author: jhuang
    """
    def init(self):
        self.sp_names = ['sqabgp3-ecva', 'sqabgp3-ecvc']
        self.vr_names = ['sqabgp3-VR2']
        self.match_prefix = self.bgp_on_sp['1']['subnet'][0]
        self.set_comm = '678:90'
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "subshare", "prefix": self.match_prefix},
                    "set": {"bgp_community": self.set_comm, "action": "permit"}
                },
                "20": {
                    "self": 20, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "subshare"},
                    "set": {"bgp_community": self.set_comm, "action": "permit"}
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

        self.step.genStep("Check VR the community value should be: %s" % self.set_comm)
        output = self.vrs[0]['vr_sess'].execute('sh ip bgp %s' % self.match_prefix, timeout=60)
        self.step.genInfo(output)
        assert_true(self.set_comm in str(output))

    def test_TC_010_Source_Protocol_SDWAN_Match_Prefix_Set_Communities(self):
        self.systemVxoaRouteFilterTemp()
