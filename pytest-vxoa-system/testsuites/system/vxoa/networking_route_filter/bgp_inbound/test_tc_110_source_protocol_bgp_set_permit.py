import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_inbound,
    pytest.mark.test_tc_110_source_protocol_bgp_set_local_pref
]
class Test_TC_110_Source_Protocol_BGP_Set_Local_Pref(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Inbound Route-map; Source-protocol:BGP;
    TC-110: Match: BGP; Set: permit, local perf;
            Verify all BGP learned routes are installed with configured local pref.
    author: jhuang
    """
    def init(self):
        self.sp_names = ['sqabgp3-ecva']
        self.vr_names = ['sqabgp3-VR2', 'sqabgp3-VR3']
        # TG
        self.tg_names = ['site3-tg1']
        self.set_local_pref = [
            '1234',
            '5678'
        ]
        self.exp_sn_1 = "%s/32" % self.bgp_on_vr['0']['subnet'][0]
        self.exp_sn_2 = "%s/32" % self.bgp_on_vr['1']['subnet'][0]
        self.rtmap_bgp_in['0']['bgp_102_in'] = {
            "map_type": "bgp-inbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "bgp"},
                    "set": {"bgp_lcl_pref": self.set_local_pref[0], "action": "permit"}
                }
            }
        }
        self.rtmap_bgp_in['0']['bgp_103_in'] = {
            "map_type": "bgp-inbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "bgp"},
                    "set": {"bgp_lcl_pref": self.set_local_pref[1], "action": "permit"}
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
        self.step.genStep("Verify all bgp learned bgp routes are installed.")
        # VR2
        sp_import_from_vr2 = self.BGPCli.getImportSubnet(self.spsessions[0], self.vr2_g2)
        self.step.genInfo("sp_import_from_vr2: %s" % sp_import_from_vr2)
        assert_true(self.exp_sn_1 in sp_import_from_vr2)
        # Local Pref
        self.step.genStep("VR2(iBGP) will see the Local Pref is %s" % self.set_local_pref[1])
        out_2 = self.vrs[0]['vr_sess'].execute('sh ip bgp %s' % self.exp_sn_2)
        self.step.genInfo(out_2)
        assert_true(str('localpref %s' % self.set_local_pref[1]) in str(out_2))
        # VR3
        sp_import_from_vr3 = self.BGPCli.getImportSubnet(self.spsessions[0], self.vr3_g1)
        self.step.genInfo("sp_import_from_vr3: %s" % sp_import_from_vr3)
        assert_true(self.exp_sn_2 in sp_import_from_vr3)
        # Local Pref
        self.step.genStep("VR3(eBGP) will see the Local Pref is 100")
        out_3 = self.vrs[1]['vr_sess'].execute('sh ip bgp %s' % self.exp_sn_1)
        self.step.genInfo(out_3)
        assert_true('localpref 100' in str(out_3))

    def test_TC_110_Source_Protocol_BGP_Set_Local_Pref(self):
        self.systemVxoaRouteFilterTemp()