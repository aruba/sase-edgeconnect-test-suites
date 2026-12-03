import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.test_tc_001_source_protocol_sdwan_permit
]
class Test_TC_001_Source_Protocol_SDWAN_Permit(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: SD-WAN (Local/Static)
    TC-001: Match: SD-WAN Fabric, Set: Permit; verify all remote local routes are redistributed to this bgp peer;
    author: jhuang
    """
    def init(self):
        self.sp_names = ['sqabgp3-ecva']
        self.vr_names = ['sqabgp3-VR2']
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "subshare"}, "set": {"action": "permit"}
                }
            }
        }

    def setupTestScenarios(self):
        self.step.genStep("Config BGP Outbound Route-Map on appliance: %s" % self.sp_names[0])
        self.BGPCli.configBGPOutboundRouteMap(0, self.rtmap_bgp_out['0'])

    def verifyBGPRedistribution(self):
        self.step.genStep('Verify all remote local routes are redistributed to this bgp peer')
        subnet_learned = self.BGPCli.getSubnetLearnedFromRemoteIP(self.spsessions[0], self.ecvc_wan0)
        self.step.genInfo(subnet_learned)
        vr_subnet = getVRRoutes(self.vrs[0]['vr_sess'])
        ret = self.BGPCli.verifySubnetExported(subnet_learned['Shared'], vr_subnet)
        assert_true(ret)

    def test_TC_001_Source_Protocol_SDWAN_Permit(self):
        self.systemVxoaRouteFilterTemp()
