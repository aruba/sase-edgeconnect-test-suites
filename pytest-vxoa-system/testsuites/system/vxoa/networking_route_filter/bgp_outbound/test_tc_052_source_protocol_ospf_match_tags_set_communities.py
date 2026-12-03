import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.test_tc_052_source_protocol_ospf_match_tags_set_communities
]
class Test_TC_051_Source_Protocol_OSPF_Match_Tags_Set_Communities(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: Local/Static:
    TC-052: Match: Tags (ospf routes); Set: communities; verify.
    author: jhuang
    """
    def init(self):
        self.sp_names = ['sqabgp3-ecva', 'sqabgp3-ecvc']
        self.vr_names = ['sqabgp3-VR2', 'sqabgp3-VR3', 'sqabgp3-VR4']
        # same as the one in self.ospf_on_vr['2']['redistribute'][0][2]
        self.match_tags_8241 = '8241'
        # same as the one in self.ospf_on_vr['2']['redistribute'][1][2]
        self.match_tags_8242 = '8242'
        # set communities to be '1234:5678'
        self.set_comm = '1234:5678'
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "ospf", "ospf_tag": self.match_tags_8241},
                    "set": {"bgp_community": self.set_comm, "action": "permit"}
                }
            }
        }
        self.rtmap_bgp_out['0']['bgp_103_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "ospf", "ospf_tag": self.match_tags_8242},
                    "set": {"bgp_community": self.set_comm, "action": "permit"}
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
        self.step.genStep("Verify appliance redistributes route with configured communities")
        # VR2
        sp_adv_to_vr2 = self.BGPCli.filterSubnetTablesByOutboundRules(0, self.spsessions[0], self.vr2_g2)
        self.step.genInfo("sp_adv_to_vr2: %s" % sp_adv_to_vr2)
        vr2_learned = self.vrs[0]['vr_sess'].execute('sh ip bgp neighbors %s routes | tee /append -' % self.ecva_wan1)
        self.step.genInfo("vr2_learned: %s" % vr2_learned)
        vr2_connected = self.vrs[0]['vr_sess'].execute('sh ip route connected | tee /append -')
        self.step.genInfo("vr2_connected: %s" % vr2_connected)
        for subnet in sp_adv_to_vr2:
            assert_true(subnet in vr2_learned or subnet in vr2_connected)
        # Communities
        self.step.genStep("Check VR2 the Commmunities value should be: %s" % self.set_comm)
        output = self.vrs[0]['vr_sess'].execute('sh ip bgp %s' % sp_adv_to_vr2[0], timeout=60)
        self.step.genInfo(output)
        assert_true(self.set_comm in str(output))
        # VR3
        sp_adv_to_vr3 = self.BGPCli.filterSubnetTablesByOutboundRules(0, self.spsessions[0], self.vr3_g1)
        self.step.genInfo("sp_adv_to_vr3: %s" % sp_adv_to_vr3)
        vr3_learned = self.vrs[1]['vr_sess'].execute('sh ip bgp neighbors %s routes | tee /append -' % self.ecva_lan0)
        self.step.genInfo("vr3_learned: %s" % vr3_learned)
        vr3_connected = self.vrs[1]['vr_sess'].execute('sh ip route connected | tee /append -')
        self.step.genInfo("vr3_connected: %s" % vr3_connected)
        for subnet in sp_adv_to_vr3:
            assert_true(subnet in vr3_learned or subnet in vr3_connected)
        # Communities
        self.step.genStep("Check VR3 the Communities value should be: %s" % self.set_comm)
        output = self.vrs[1]['vr_sess'].execute('sh ip bgp %s' % sp_adv_to_vr3[0], timeout=60)
        self.step.genInfo(output)
        assert_true(self.set_comm in str(output))

    def test_TC_052_Source_Protocol_OSPF_Match_Tags_Set_Communities(self):
        self.systemVxoaRouteFilterTemp()
