import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_inbound,
    pytest.mark.networking_route_filter_mini_reg,
    pytest.mark.test_tc_108_source_protocol_bgp_set_permit
]
class Test_TC_108_Source_Protocol_BGP_Set_Permit(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Inbound Route-map; Source-protocol:BGP;
    TC-108: Match: BGP; Set: Permit; verify
    author: jhuang
    """
    def init(self):
        # Initialize settings
        self.init_subnet_sharing = 1
        self.init_bgp = 1
        self.init_ospf = 1
        self.init_tunnel = 1
        self.init_teardown = 0
        self.exp_sn_1 = "%s/32" % self.bgp_on_vr['0']['subnet'][0]
        self.exp_sn_2 = "%s/32" % self.bgp_on_vr['1']['subnet'][0]
        self.rtmap_bgp_in['0']['bgp_102_in'] = {
            "map_type": "bgp-inbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "bgp"},
                    "set": {"action": "permit"}
                }
            }
        }
        self.rtmap_bgp_in['0']['bgp_103_in'] = {
            "map_type": "bgp-inbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "bgp"},
                    "set": {"action": "permit"}
                }
            }
        }

    def verifyBGPRedistribution(self):
        self.step.genStep("Verify all bgp learned bgp routes are installed.")
        # VR2
        sp_import_from_vr2 = self.BGPCli.getImportSubnet(self.spsessions[0], self.vr2_g2)
        self.step.genInfo("sp_import_from_vr2: %s" % sp_import_from_vr2)
        assert_true(self.exp_sn_1 in sp_import_from_vr2)
        # VR3
        sp_import_from_vr3 = self.BGPCli.getImportSubnet(self.spsessions[0], self.vr3_g1)
        self.step.genInfo("sp_import_from_vr3: %s" % sp_import_from_vr3)
        assert_true(self.exp_sn_2 in sp_import_from_vr3)

    def test_TC_108_Source_Protocol_BGP_Set_Permit(self):
        self.systemVxoaRouteFilterTemp()
