import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.test_tc_107_source_protocol_sdwan_bgp_match_prefix_communities_set_med_community
]
class Test_TC_107_Source_Protocol_SDWAN_BGP_Match_Prefix_Communities_Set_MED_Community(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: SD-WAN (BGP);
    TC-107: Match: Source protocol: SD-WAN(BGP), configure prefix, configure communities;
            Set: Permit, MED, BGP communities;
            Verify BGP learned routes that matches prefix & communities are redistributed to peer with set parameters.
    author: jhuang
    """
    def init(self):
        self.sp_names = ['sqabgp3-ecva', 'sqabgp3-ecvc']
        self.vr_names = ['sqabgp3-VR2', 'sqabgp3-VR3', 'sqabgp3-VR4', 'sqabgp3-VR8', 'sqabgp3-VR9']
        # Match
        self.match_prefix_1 = (lab_credentials.get('ip_0272') + "/24|" + lab_credentials.get('ip_0275') + "/24|" + lab_credentials.get('ip_0280') + "/24|" + lab_credentials.get('ip_0283') + "/24|" + lab_credentials.get('ip_0285') + "/24")
        self.match_prefix_2 = (lab_credentials.get('ip_0273') + "/24|" + lab_credentials.get('ip_0277') + "/24|" + lab_credentials.get('ip_0282') + "/24|" + lab_credentials.get('ip_0284') + "/24|" + lab_credentials.get('ip_0286') + "/24")
        self.match_comm = str(self.bgp_on_vr['3']['route-map'][0][1]).replace(' ', '|')
        # set MED
        self.set_med_1 = 33
        self.set_med_2 = 44
        # set Community
        self.set_comm_1 = '19:91'
        self.set_comm_2 = '2929:9292'
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "ss-bgp", "prefix": self.match_prefix_1, "comm_flt": self.match_comm},
                    "set": {"bgp_med": self.set_med_1, "bgp_community": self.set_comm_1, "action": "permit"}
                }
            }
        }
        self.rtmap_bgp_out['0']['bgp_103_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "ss-bgp", "prefix": self.match_prefix_2, "comm_flt": self.match_comm},
                    "set": {"bgp_med": self.set_med_2, "bgp_community": self.set_comm_2, "action": "permit"}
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
        self.step.genStep("Verify BGP learned routes that matches prefix & communities are redistributed to peer with set parameters.")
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
        # VR2 MED and Community
        out_1 = self.vrs[0]['vr_sess'].execute('sh ip bgp %s' % self.match_prefix_1.split('|')[0])
        self.step.genInfo(out_1)
        assert_true(str("metric %s" % self.set_med_1) in str(out_1))
        assert_true(str(self.set_comm_1) in str(out_1))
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
        # VR3 MED and Community
        out_2 = self.vrs[1]['vr_sess'].execute('sh ip bgp %s' % self.match_prefix_2.split('|')[0])
        self.step.genInfo(out_2)
        assert_true(str("metric %s" % self.set_med_2) in str(out_2))
        assert_true(str(self.set_comm_2) in str(out_2))

    def test_TC_107_Source_Protocol_SDWAN_BGP_Match_Prefix_Communities_Set_MED_Community(self):
        self.systemVxoaRouteFilterTemp()
