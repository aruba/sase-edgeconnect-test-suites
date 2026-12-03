import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.test_tc_061_source_protocol_sdwan_ospf_match_prefixes_change_communities
]
class Test_TC_061_Source_Protocol_SDWAN_OSPF_Match_Prefixes_Change_Communities(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: SD-WAN (OSPF);
    TC-061: Match: SD-WAN (OSPF),Prefixes; Set: communities to 31:33; verify.
    author: jhuang
    """
    def init(self):
        self.sp_names = ['sqabgp3-ecva', 'sqabgp3-ecvc']
        self.vr_names = ['sqabgp3-VR2', 'sqabgp3-VR3', 'sqabgp3-VR4', 'sqabgp3-VR8', 'sqabgp3-VR9']
        # You can have up to 20 prefixes with pipe symbol:
        # (<redacted-ip>/24|<redacted-ip>/24|<redacted-ip>/24|<redacted-ip>/24|<redacted-ip>/24|<redacted-ip>/24|<redacted-ip>/24|<redacted-ip>/24)
        # and it works as OR.
        self.match_prefix_1 = (lab_credentials.get('ip_0387') + "/24|" + lab_credentials.get('ip_0390') + "/24|" + lab_credentials.get('ip_0392') + "/24|" + lab_credentials.get('ip_0396') + "/24|" + lab_credentials.get('ip_0399') + "/24")
        self.match_prefix_2 = (lab_credentials.get('ip_0388') + "/24|" + lab_credentials.get('ip_0391') + "/24|" + lab_credentials.get('ip_0394') + "/24|" + lab_credentials.get('ip_0397') + "/24|" + lab_credentials.get('ip_0400') + "/24")
        # change communities
        self.new_comm_1 = '31:33'
        self.new_comm_2 = '41:43'
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "ss-ospf", "prefix": self.match_prefix_1},
                    "set": {"bgp_community": self.new_comm_1, "action": "permit"}
                }
            }
        }
        self.rtmap_bgp_out['0']['bgp_103_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "ss-ospf", "prefix": self.match_prefix_2},
                    "set": {"bgp_community": self.new_comm_2, "action": "permit"}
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
        self.step.genStep("Verify appliance should redistribute all matched SD-WAN(OSPF) routes with new communities.")
        # VR2
        sp_adv_to_vr2 = self.BGPCli.filterSubnetTablesByOutboundRules(0, self.spsessions[0], self.vr2_g2)
        self.step.genInfo("sp_adv_to_vr2: %s" % sp_adv_to_vr2)
        vr2_learned = self.vrs[0]['vr_sess'].execute('sh ip bgp neighbors %s routes | tee /append -' % self.ecva_wan1)
        self.step.genInfo("vr2_learned: %s" % vr2_learned)
        for subnet in sp_adv_to_vr2:
            assert_true(subnet in vr2_learned)
        self.step.genStep("Check VR2 the Commmunities value should be: %s" % self.new_comm_1)
        output = self.vrs[0]['vr_sess'].execute('sh ip bgp %s' % sp_adv_to_vr2[0], timeout=60)
        self.step.genInfo(output)
        assert_true(self.new_comm_1 in str(output))
        # VR3
        sp_adv_to_vr3 = self.BGPCli.filterSubnetTablesByOutboundRules(0, self.spsessions[0], self.vr3_g1)
        self.step.genInfo("sp_adv_to_vr3: %s" % sp_adv_to_vr3)
        vr3_learned = self.vrs[1]['vr_sess'].execute('sh ip bgp neighbors %s routes | tee /append -' % self.ecva_lan0)
        self.step.genInfo("vr3_learned: %s" % vr3_learned)
        for subnet in sp_adv_to_vr3:
            assert_true(subnet in vr3_learned)
        self.step.genStep("Check VR3 the Communities value should be: %s" % self.new_comm_2)
        output = self.vrs[1]['vr_sess'].execute('sh ip bgp %s' % sp_adv_to_vr3[0], timeout=60)
        self.step.genInfo(output)
        assert_true(self.new_comm_2 in str(output))

    def test_TC_061_Source_Protocol_SDWAN_OSPF_Match_Prefixes_Change_Communities(self):
        self.systemVxoaRouteFilterTemp()
