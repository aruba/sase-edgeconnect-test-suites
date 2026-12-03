import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.test_tc_066_source_protocol_sdwan_ospf_match_tags_change_med
]
class Test_TC_066_Source_Protocol_SDWAN_OSPF_Match_Tags_Change_MED(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: SD-WAN (OSPF);
    TC-066: Match: SD-WAN (OSPF,Tags; Set: change MED to 42;
            Verify routes with defined tag are redistributed to this peer with this MED.
    author: jhuang
    """
    def init(self):
        self.sp_names = ['sqabgp3-ecva', 'sqabgp3-ecvc']
        self.vr_names = ['sqabgp3-VR2', 'sqabgp3-VR3', 'sqabgp3-VR4', 'sqabgp3-VR8', 'sqabgp3-VR9']
        # same as the one in self.ospf_on_vr['4']['redistribute'][0][2]
        self.match_tags_8491 = '8491'
        # same as the one in self.ospf_on_vr['4']['redistribute'][1][2]
        self.match_tags_8492 = '8492'
        # change MED to 42
        self.new_med = 42
        self.exp_med = 'metric %s' % self.new_med
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "ss-ospf", "ospf_tag": self.match_tags_8491},
                    "set": {"bgp_med": self.new_med, "action": "permit"}
                }
            }
        }
        self.rtmap_bgp_out['0']['bgp_103_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "ss-ospf", "ospf_tag": self.match_tags_8492},
                    "set": {"bgp_med": self.new_med, "action": "permit"}
                }
            }
        }

    def setupTestScenarios(self):
        # Change MED
        self.step.genStep('Change MED to be: %s' % self.new_med)
        self.step.genStep("Config BGP Outbound Route-Map on appliance: %s" % self.sp_names[0])
        self.BGPCli.configBGPOutboundRouteMap(0, self.rtmap_bgp_out['0'])

        self.step.genStep("Re-assign the BGP Outbound Route-Map for two bgp peers on %s" % self.sp_names[0])
        self.spsessions[0].execute('bgp neighbor %s route-map bgp_102_out outbound' % self.vr2_g2)
        self.spsessions[0].execute('bgp neighbor %s route-map bgp_103_out outbound' % self.vr3_g1)
        time.sleep(30)

    def verifyBGPRedistribution(self):
        self.step.genStep("Verify appliance redistributes routes with new configured MED")
        # VR2
        sp_adv_to_vr2 = self.BGPCli.filterSubnetTablesByOutboundRules(0, self.spsessions[0], self.vr2_g2)
        self.step.genInfo("sp_adv_to_vr2: %s" % sp_adv_to_vr2)
        vr2_learned = self.vrs[0]['vr_sess'].execute('sh ip bgp neighbors %s routes | tee /append -' % self.ecva_wan1)
        self.step.genInfo("vr2_learned: %s" % vr2_learned)
        vr2_connected = self.vrs[0]['vr_sess'].execute('sh ip route connected | tee /append -')
        self.step.genInfo("vr2_connected: %s" % vr2_connected)
        for subnet in sp_adv_to_vr2:
            sub_prefix = str(subnet).split('/')[0]
            assert_true(sub_prefix in vr2_learned or sub_prefix in vr2_connected)
        out_2 = self.vrs[0]['vr_sess'].execute('sh ip bgp %s' % sp_adv_to_vr2[-1])
        assert_true(self.exp_med in str(out_2))
        # VR3
        sp_adv_to_vr3 = self.BGPCli.filterSubnetTablesByOutboundRules(0, self.spsessions[0], self.vr3_g1)
        self.step.genInfo("sp_adv_to_vr3: %s" % sp_adv_to_vr3)
        vr3_learned = self.vrs[1]['vr_sess'].execute('sh ip bgp neighbors %s routes | tee /append -' % self.ecva_lan0)
        self.step.genInfo("vr3_learned: %s" % vr3_learned)
        vr3_connected = self.vrs[1]['vr_sess'].execute('sh ip route connected | tee /append -')
        self.step.genInfo("vr3_connected: %s" % vr3_connected)
        for subnet in sp_adv_to_vr3:
            sub_prefix = str(subnet).split('/')[0]
            assert_true(sub_prefix in vr3_learned or sub_prefix in vr3_connected)
        out_3 = self.vrs[1]['vr_sess'].execute('sh ip bgp %s' % sp_adv_to_vr3[-1])
        assert_true(self.exp_med in str(out_3))

    def test_TC_066_Source_Protocol_SDWAN_OSPF_Match_Tags_Change_MED(self):
        self.systemVxoaRouteFilterTemp()
