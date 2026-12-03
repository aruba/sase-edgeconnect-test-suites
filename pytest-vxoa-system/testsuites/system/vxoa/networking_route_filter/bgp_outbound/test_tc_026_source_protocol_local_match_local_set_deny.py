import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.test_tc_026_source_protocol_local_match_local_set_deny
]
class Test_TC_026_Source_Protocol_Local_Match_Local_Set_Deny(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: Local/Static:
    TC-026: Match: Local; Set: Permit (disabled);
            Verify all local routes including static & connected NOT redistributed to this peer.
    author: jhuang
    """
    def init(self):
        self.sp_names = ['sqabgp3-ecva', 'sqabgp3-ecvc']
        self.vr_names = ['sqabgp3-VR2']
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "bgp_out_10", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "local"},
                    "set": {"action": "deny"}
                }
            }
        }

    def setupTestScenarios(self):
        self.step.genStep("Config BGP Outbound Route-Map on appliance: %s" % self.sp_names[0])
        self.BGPCli.configBGPOutboundRouteMap(0, self.rtmap_bgp_out['0'])

        self.step.genStep("Re-assign the BGP Outbound Route-Map for bgp peer: %s" % self.vr2_g2)
        self.spsessions[0].execute('bgp neighbor %s route-map bgp_102_out outbound' % self.vr2_g2)
        time.sleep(15)

    def verifyBGPRedistribution(self):
        self.step.genStep("Verify all local routes including static & connected NOT redistributed to this peer(VR2).")
        subnet_local = self.BGPCli.getSubnet(self.spsessions[0], 'configured')
        self.step.genInfo(subnet_local)
        vr_subnet = getVRRoutes(self.vrs[0]['vr_sess'])
        ret = self.BGPCli.verifySubnetNotExported(subnet_local, vr_subnet)
        assert_true(ret)

    def test_TC_026_Source_Protocol_Local_Match_Local_Set_Deny(self):
        self.systemVxoaRouteFilterTemp()
