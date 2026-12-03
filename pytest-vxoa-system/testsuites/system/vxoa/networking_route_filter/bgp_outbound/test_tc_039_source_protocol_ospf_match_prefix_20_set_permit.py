import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.test_tc_039_source_protocol_ospf_match_prefix_20_set_permit
]
class Test_TC_039_Source_Protocol_OSPF_Match_Prefix_20_Set_Permit(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: OSPF;
    TC-039: Match: OSPF, Prefix: <redacted-ip>/20; Set; Permit;
            Verify this rule applies to routes <redacted-ip>/24 to <redacted-ip>/24.
    author: jhuang
    """
    def init(self):
        self.sp_names = ['sqabgp3-ecva', 'sqabgp3-ecvc']
        self.vr_names = ['sqabgp3-VR2', 'sqabgp3-VR3', 'sqabgp3-VR4']
        self.match_prefix = (lab_credentials.get('ip_0107') + "/20")
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "ospf", "prefix": self.match_prefix},
                    "set": {"action": "permit"}
                }
            }
        }
        self.rtmap_bgp_out['0']['bgp_103_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "ospf", "prefix": self.match_prefix},
                    "set": {"action": "permit"}
                }
            }
        }

    def before(self):
        self.step.genStep(("VR4 config static ip routes: " + lab_credentials.get('ip_0107') + "/24 to " + lab_credentials.get('ip_0116') + "/24"))
        self.vrs[2]['vr_sess'].execute("", timeout=120)
        self.vrs[2]['vr_sess'].execute("conf t")
        for num in range(0, 21):
            self.vrs[2]['vr_sess'].execute(("ip route 2.0.%s.0 255.255.255.0 %s") % (num, self.vr1_g2))
        self.vrs[2]['vr_sess'].execute("end")
        self.vrs[2]['vr_sess'].execute("write")
        time.sleep(5)
        out2 = self.vrs[2]['vr_sess'].execute("sh run | i ip route 2.0.")
        self.step.genInfo(out2)

    def after(self):
        self.step.genStep(("VR4 remove static ip routes: " + lab_credentials.get('ip_0107') + "/24 to " + lab_credentials.get('ip_0116') + "/24"))
        self.vrs[2]['vr_sess'].execute("", timeout=120)
        self.vrs[2]['vr_sess'].execute("conf t")
        for num in range(0, 21):
            self.vrs[2]['vr_sess'].execute(("no ip route 2.0.%s.0 255.255.255.0") % num)
        self.vrs[2]['vr_sess'].execute("end")
        self.vrs[2]['vr_sess'].execute("write")
        time.sleep(5)
        out2 = self.vrs[2]['vr_sess'].execute("sh run | i ip route 2.0.")
        self.step.genInfo(out2)

    def setupTestScenarios(self):
        self.step.genStep("Config BGP Outbound Route-Map on appliance: %s" % self.sp_names[0])
        self.BGPCli.configBGPOutboundRouteMap(0, self.rtmap_bgp_out['0'])

        self.step.genStep("Re-assign the BGP Outbound Route-Map for two bgp peers on %s" % self.sp_names[0])
        self.spsessions[0].execute('bgp neighbor %s route-map bgp_102_out outbound' % self.vr2_g2)
        self.spsessions[0].execute('bgp neighbor %s route-map bgp_103_out outbound' % self.vr3_g1)
        time.sleep(30)

    def verifyBGPRedistribution(self):
        self.step.genStep("Verify appliance should redistribute all matched OSPF routes.")
        # VR2
        sp_adv_to_vr2 = self.BGPCli.filterSubnetTablesByOutboundRules(0, self.spsessions[0], self.vr2_g2)
        self.step.genInfo("sp_adv_to_vr2: %s" % sp_adv_to_vr2)
        vr2_learned = self.vrs[0]['vr_sess'].execute('sh ip bgp neighbors %s routes | tee /append -' % self.ecva_wan1)
        self.step.genInfo("vr2_learned: %s" % vr2_learned)
        for num in range(0, 21):
            exp_route = '2.0.%s.0/24' % num
            if num <= 15:
                assert_true(exp_route in sp_adv_to_vr2)
                assert_true(exp_route in vr2_learned)
            else:
                assert_true(exp_route not in sp_adv_to_vr2)
                assert_true(exp_route not in vr2_learned)
        # VR3
        sp_adv_to_vr3 = self.BGPCli.filterSubnetTablesByOutboundRules(0, self.spsessions[0], self.vr3_g1)
        self.step.genInfo("sp_adv_to_vr3: %s" % sp_adv_to_vr3)
        vr3_learned = self.vrs[1]['vr_sess'].execute('sh ip bgp neighbors %s routes | tee /append -' % self.ecva_lan0)
        self.step.genInfo("vr3_learned: %s" % vr3_learned)
        for num in range(0, 21):
            exp_route = '2.0.%s.0/24' % num
            if num <= 15:
                assert_true(exp_route in sp_adv_to_vr3)
                assert_true(exp_route in vr3_learned)
            else:
                assert_true(exp_route not in sp_adv_to_vr3)
                assert_true(exp_route not in vr3_learned)

    def test_TC_039_Source_Protocol_OSPF_Match_Prefix_20_Set_Permit(self):
        self.systemVxoaRouteFilterTemp()
