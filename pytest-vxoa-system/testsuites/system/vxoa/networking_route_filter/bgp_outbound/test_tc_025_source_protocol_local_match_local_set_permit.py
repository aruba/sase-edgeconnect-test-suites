import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.test_tc_025_source_protocol_local_match_local_set_permit
]
class Test_TC_025_Source_Protocol_Local_Match_Local_Set_Permit(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: Local/Static:
    TC-025: Match: Local; Set: Permit (enabled);
            Verify all local routes including static & connected redistributed to this peer.
    author: jhuang
    """
    def init(self):
        self.sp_names = ['sqabgp3-ecva']
        self.vr_names = ['sqabgp3-VR2', 'sqabgp3-VR3']
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "bgp_out_10", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "local"},
                    "set": {"action": "permit"}
                }
            }
        }
        self.rtmap_bgp_out['0']['bgp_103_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "bgp_out_10", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "local"},
                    "set": {"action": "permit"}
                }
            }
        }

    def setupTestScenarios(self):
        self.step.genStep("Config BGP Outbound Route-Map on appliance: %s" % self.sp_names[0])
        self.BGPCli.configBGPOutboundRouteMap(0, self.rtmap_bgp_out['0'])

        self.step.genStep("Re-assign the BGP Outbound Route-Map for two bgp peers on appliance: %s" % self.sp_names[0])
        self.spsessions[0].execute('bgp neighbor %s route-map bgp_102_out outbound' % self.vr2_g2)
        self.spsessions[0].execute('bgp neighbor %s route-map bgp_103_out outbound' % self.vr3_g1)
        time.sleep(15)

    def verifyBGPRedistribution(self):
        self.step.genStep("Verify all local routes including static & connected redistributed to this peer(VR2).")
        subnet_local = self.BGPCli.getExportSubnet(0, self.spsessions[0], self.vr2_g2)
        self.step.genInfo(subnet_local)
        vr_subnet = getVRRoutes(self.vrs[0]['vr_sess'])
        ret = self.BGPCli.verifySubnetExported(subnet_local, vr_subnet)
        assert_true(ret)

    def test_TC_025_Source_Protocol_Local_Match_Local_Set_Permit(self):
        self.systemVxoaRouteFilterTemp()
