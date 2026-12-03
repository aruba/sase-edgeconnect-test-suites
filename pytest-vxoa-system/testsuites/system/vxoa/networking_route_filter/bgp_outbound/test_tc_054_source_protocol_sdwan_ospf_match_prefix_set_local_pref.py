import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.test_tc_054_source_protocol_sdwan_ospf_match_prefix_set_local_pref
]
class Test_TC_054_Source_Protocol_SDWAN_OSPF_Match_Prefix_Set_Local_Pref(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: SD-WAN (OSPF);
    TC-054: Match: SD-WAN (OSPF),Prefix; Set: Local Pref; verify.
    author: jhuang
    """
    def init(self):
        # Initialize settings
        self.init_subnet_sharing = 1
        self.init_bgp = 1
        self.init_ospf = 1
        self.init_tunnel = 1
        self.init_teardown = 0
        self.match_prefix = "%s/24" % self.ospf_on_vr['4']['subnet'][0]
        self.set_local_pref = 110
        self.exp_local_pref = 'localpref %s' % self.set_local_pref
        self.def_local_pref = 'localpref 100'
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "ss-ospf", "prefix": self.match_prefix},
                    "set": {"bgp_lcl_pref": self.set_local_pref, "action": "permit"}
                }
            }
        }
        self.rtmap_bgp_out['0']['bgp_103_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "ss-ospf", "prefix": self.match_prefix},
                    "set": {"bgp_lcl_pref": self.set_local_pref, "action": "permit"}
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
        self.step.genStep("Verify appliance redistributes matched SD-WAN(OSPF) routes with configured Local Pref.")
        # VR2
        sp_adv_to_vr2 = self.BGPCli.filterSubnetTablesByOutboundRules(0, self.spsessions[0], self.vr2_g2)
        self.step.genInfo("sp_adv_to_vr2: %s" % sp_adv_to_vr2)
        vr2_learned = self.vrs[0]['vr_sess'].execute('sh ip bgp neighbors %s routes | tee /append -' % self.ecva_wan1)
        self.step.genInfo("vr2_learned: %s" % vr2_learned)
        vr2_connected = self.vrs[0]['vr_sess'].execute('sh ip route connected | tee /append -')
        self.step.genInfo("vr2_connected: %s" % vr2_connected)
        for subnet in sp_adv_to_vr2:
            assert_true(subnet in vr2_learned or subnet in vr2_connected)
        # Local Pref
        output = self.vrs[0]['vr_sess'].execute('sh ip bgp %s' % self.match_prefix, timeout=60)
        self.step.genInfo(output)
        assert_true('Network not in table' not in str(output))
        self.step.genStep("And VR2 Local Pref should be: %s" % self.set_local_pref)
        assert_true(self.exp_local_pref in str(output))
        # VR3
        sp_adv_to_vr3 = self.BGPCli.filterSubnetTablesByOutboundRules(0, self.spsessions[0], self.vr3_g1)
        self.step.genInfo("sp_adv_to_vr3: %s" % sp_adv_to_vr3)
        vr3_learned = self.vrs[1]['vr_sess'].execute('sh ip bgp neighbors %s routes | tee /append -' % self.ecva_lan0)
        self.step.genInfo("vr3_learned: %s" % vr3_learned)
        vr3_connected = self.vrs[1]['vr_sess'].execute('sh ip route connected | tee /append -')
        self.step.genInfo("vr3_connected: %s" % vr3_connected)
        for subnet in sp_adv_to_vr3:
            assert_true(subnet in vr3_learned or subnet in vr3_connected)
        # Local Pref
        output2 = self.vrs[1]['vr_sess'].execute('sh ip bgp %s' % self.match_prefix, timeout=60)
        self.step.genInfo(output2)
        assert_true('Network not in table' not in str(output2))
        self.step.genStep("And VR3 Local Pref should be: %s" % self.def_local_pref)
        assert_true(self.exp_local_pref not in str(output2))
        assert_true(self.def_local_pref in str(output2))

    def test_TC_054_Source_Protocol_SDWAN_OSPF_Match_Prefix_Set_Local_Pref(self):
        self.systemVxoaRouteFilterTemp()
