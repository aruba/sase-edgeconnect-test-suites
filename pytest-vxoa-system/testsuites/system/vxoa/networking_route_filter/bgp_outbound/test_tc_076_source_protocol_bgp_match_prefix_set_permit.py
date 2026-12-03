import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.test_tc_076_source_protocol_bgp_match_prefix_set_permit
]
class Test_TC_076_Source_Protocol_BGP_Match_Prefix_Set_Permit(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: BGP;
    TC-076: Match: Source Protocol:BGP, Prefix; Set: Permit;
            Verify only matching prefix routes are redistributed to this peer.
    author: jhuang
    """
    def init(self):
        self.sp_names = ['sqabgp3-ecva']
        self.vr_names = ['sqabgp3-VR2', 'sqabgp3-VR3']
        # You can have up to 20 prefixes with pipe symbol: (<redacted-ip>/24|<redacted-ip>/24|...|<redacted-ip>/24) and it works as OR.
        self.match_prefix_1 = (lab_credentials.get('ip_0127') + "/24|" + lab_credentials.get('ip_0128') + "/24|" + lab_credentials.get('ip_0129') + "/24|" + lab_credentials.get('ip_0130') + "/24|" + lab_credentials.get('ip_0131') + "/24")
        self.match_prefix_2 = (lab_credentials.get('ip_0109') + "/24|" + lab_credentials.get('ip_0110') + "/24|" + lab_credentials.get('ip_0111') + "/24|" + lab_credentials.get('ip_0112') + "/24|" + lab_credentials.get('ip_0113') + "/24")
        self.exp_bgp_route_1 = "%s/32" % self.bgp_on_vr['1']['subnet'][0]
        self.exp_bgp_route_2 = "%s/32" % self.bgp_on_vr['0']['subnet'][0]
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "bgp", "prefix": self.match_prefix_1},
                    "set": {"action": "permit"}
                }
            }
        }
        self.rtmap_bgp_out['0']['bgp_103_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "bgp", "prefix": self.match_prefix_2},
                    "set": {"action": "permit"}
                }
            }
        }

    def before(self):
        self.step.genStep(("VR2 config static ip routes: " + lab_credentials.get('ip_0107') + "/24 to " + lab_credentials.get('ip_0116') + "/24"))
        self.vrs[0]['vr_sess'].execute("", timeout=120)
        self.vrs[0]['vr_sess'].execute("conf t")
        for num in range(0, 21):
            self.vrs[0]['vr_sess'].execute(("ip route 2.0.%s.0 255.255.255.0 %s") % (num, self.vr4_g1))
        self.vrs[0]['vr_sess'].execute("end")
        self.vrs[0]['vr_sess'].execute("write")
        time.sleep(5)
        out2 = self.vrs[0]['vr_sess'].execute("sh run | i ip route 2.0.")
        self.step.genInfo(out2)

        self.step.genStep(("VR3 config static ip routes: " + lab_credentials.get('ip_0126') + "/24 to " + lab_credentials.get('ip_0132') + "/24"))
        self.vrs[1]['vr_sess'].execute("", timeout=120)
        self.vrs[1]['vr_sess'].execute("conf t")
        for num in range(0, 21):
            self.vrs[1]['vr_sess'].execute(("ip route 3.0.%s.0 255.255.255.0 %s") % (num, self.vr1_g2))
        self.vrs[1]['vr_sess'].execute("end")
        self.vrs[1]['vr_sess'].execute("write")
        time.sleep(5)
        out3 = self.vrs[1]['vr_sess'].execute("sh run | i ip route 3.0.")
        self.step.genInfo(out3)

    def setupTestScenarios(self):
        self.step.genStep("Config BGP Outbound Route-Map on appliance: %s" % self.sp_names[0])
        self.BGPCli.configBGPOutboundRouteMap(0, self.rtmap_bgp_out['0'])

        self.step.genStep("Re-assign the BGP Outbound Route-Map for two bgp peers on %s" % self.sp_names[0])
        self.spsessions[0].execute('bgp neighbor %s route-map bgp_102_out outbound' % self.vr2_g2)
        self.spsessions[0].execute('bgp neighbor %s route-map bgp_103_out outbound' % self.vr3_g1)
        self.spsessions[0].execute('bgp disable')
        time.sleep(5)
        self.spsessions[0].execute('bgp enable')
        time.sleep(30)

    def verifyBGPRedistribution(self):
        self.step.genStep("Verify only matching prefix routes are redistributed to this peer.")
        # VR2
        sp_adv_to_vr2 = self.BGPCli.filterSubnetTablesByOutboundRules(0, self.spsessions[0], self.vr2_g2)
        self.step.genInfo("sp_adv_to_vr2: %s" % sp_adv_to_vr2)
        vr2_learned = self.vrs[0]['vr_sess'].execute('sh ip bgp neighbors %s routes | tee /append -' % self.ecva_wan1)
        self.step.genInfo("vr2_learned: %s" % vr2_learned)
        for subnet in self.match_prefix_1.split('|'):
            assert_true(subnet in sp_adv_to_vr2)
            assert_true(subnet in vr2_learned)
        assert_true(self.exp_bgp_route_1 not in sp_adv_to_vr2)
        assert_true(self.exp_bgp_route_1 not in vr2_learned)
        # VR3
        sp_adv_to_vr3 = self.BGPCli.filterSubnetTablesByOutboundRules(0, self.spsessions[0], self.vr3_g1)
        self.step.genInfo("sp_adv_to_vr3: %s" % sp_adv_to_vr3)
        vr3_learned = self.vrs[1]['vr_sess'].execute('sh ip bgp neighbors %s routes | tee /append -' % self.ecva_lan0)
        self.step.genInfo("vr3_learned: %s" % vr3_learned)
        for subnet in self.match_prefix_2.split('|'):
            assert_true(subnet in sp_adv_to_vr3)
            assert_true(subnet in vr3_learned)
        assert_true(self.exp_bgp_route_2 not in sp_adv_to_vr3)
        assert_true(self.exp_bgp_route_2 not in vr3_learned)

    def test_TC_076_Source_Protocol_BGP_Match_Prefix_Set_Permit(self):
        self.systemVxoaRouteFilterTemp()
