import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_inbound,
    pytest.mark.test_tc_111_source_protocol_bgp_set_med
]
class Test_TC_111_Source_Protocol_BGP_Set_MED(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Inbound Route-map; Source-protocol:BGP;
    TC-111: Match: BGP; Set: permit, BGP MED & verify all BGP learned routes are installed with configured MED.
    author: jhuang
    """
    def init(self):
        self.sp_names = ['sqabgp3-ecva']
        self.vr_names = ['sqabgp3-VR2', 'sqabgp3-VR3']
        # set MED
        self.set_med = [30, 40]
        self.exp_sn_1 = "%s/32" % self.bgp_on_vr['0']['subnet'][0]
        self.exp_sn_2 = "%s/32" % self.bgp_on_vr['1']['subnet'][0]
        self.rtmap_bgp_in['0']['bgp_102_in'] = {
            "map_type": "bgp-inbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "bgp"},
                    "set": {"bgp_med": self.set_med[0], "action": "permit"}
                }
            }
        }
        self.rtmap_bgp_in['0']['bgp_103_in'] = {
            "map_type": "bgp-inbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "bgp"},
                    "set": {"bgp_med": self.set_med[1], "action": "permit"}
                }
            }
        }

    def setupTestScenarios(self):
        self.step.genStep("Config BGP Inbound Route-Map on appliance: %s" % self.sp_names[0])
        self.BGPCli.configBGPInboundRouteMap(0, self.rtmap_bgp_in['0'])

        self.step.genStep("Re-assign the BGP Inbound Route-Map for two bgp peers on %s" % self.sp_names[0])
        self.spsessions[0].execute('bgp neighbor %s route-map bgp_102_in inbound' % self.vr2_g2)
        self.spsessions[0].execute('bgp neighbor %s route-map bgp_103_in inbound' % self.vr3_g1)
        time.sleep(30)

    def verifyBGPRedistribution(self):
        self.step.genStep("Verify all BGP learned routes are installed with configured MED.")
        # VR2
        sp_import_from_vr2 = self.BGPCli.getImportSubnet(self.spsessions[0], self.vr2_g2)
        self.step.genInfo("sp_import_from_vr2: %s" % sp_import_from_vr2)
        assert_true(self.exp_sn_1 in sp_import_from_vr2)
        # MED
        exp_metric_1 = self.BGPCli.getBGPRoutesInputMetric(self.spsessions[0], self.vr2_g2, self.exp_sn_1)
        self.step.genInfo("exp_metric_1: %s" % exp_metric_1)
        assert_equal(int(exp_metric_1), self.set_med[0])
        # VR3
        sp_import_from_vr3 = self.BGPCli.getImportSubnet(self.spsessions[0], self.vr3_g1)
        self.step.genInfo("sp_import_from_vr3: %s" % sp_import_from_vr3)
        assert_true(self.exp_sn_2 in sp_import_from_vr3)
        # MED
        exp_metric_2 = self.BGPCli.getBGPRoutesInputMetric(self.spsessions[0], self.vr3_g1, self.exp_sn_2)
        self.step.genInfo("exp_metric_2: %s" % exp_metric_2)
        assert_equal(int(exp_metric_2), self.set_med[1])

    def test_TC_111_Source_Protocol_BGP_Set_MED(self):
        self.systemVxoaRouteFilterTemp()