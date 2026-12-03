import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.test_tc_055_source_protocol_sdwan_ospf_match_prefix_set_permit
]
class Test_TC_055_Source_Protocol_SDWAN_OSPF_Match_Prefix_Set_Permit(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: SD-WAN (OSPF);
    TC-055: Match: SD-WAN (OSPF),Prefix:to some other prefix; Set: permit;
            Verify only defined remote OSPF routes are redistributed, and rest deny.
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
        self.unmatch_prefix = "%s/24" % self.ospf_on_vr['4']['subnet'][0]
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "ss-ospf", "prefix": self.match_prefix_1},
                    "set": {"action": "permit"}
                }
            }
        }
        self.rtmap_bgp_out['0']['bgp_103_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "ss-ospf", "prefix": self.match_prefix_2},
                    "set": {"action": "permit"}
                }
            }
        }

    def before(self):
        self.step.genStep(("VR9 config static ip routes: " + lab_credentials.get('ip_0386') + "/24 to " + lab_credentials.get('ip_0401') + "/24"))
        self.vrs[4]['vr_sess'].execute("", timeout=120)
        self.vrs[4]['vr_sess'].execute("conf t")
        for num in range(0, 21):
            self.vrs[4]['vr_sess'].execute(("ip route 9.0.%s.0 255.255.255.0 %s") % (num, self.vr7_g2))
        self.vrs[4]['vr_sess'].execute("end")
        self.vrs[4]['vr_sess'].execute("write")
        time.sleep(5)
        out9 = self.vrs[4]['vr_sess'].execute("sh run | i ip route 9.0.")
        self.step.genInfo(out9)

    def setupTestScenarios(self):
        self.step.genStep("Config BGP Outbound Route-Map on appliance: %s" % self.sp_names[0])
        self.BGPCli.configBGPOutboundRouteMap(0, self.rtmap_bgp_out['0'])

        self.step.genStep("Re-assign the BGP Outbound Route-Map for two bgp peers on %s" % self.sp_names[0])
        self.spsessions[0].execute('bgp neighbor %s route-map bgp_102_out outbound' % self.vr2_g2)
        self.spsessions[0].execute('bgp neighbor %s route-map bgp_103_out outbound' % self.vr3_g1)
        time.sleep(30)

    def verifyBGPRedistribution(self):
        self.step.genStep("Verify only defined remote OSPF routes are redistributed, and rest deny.")
        # VR2
        sp_adv_to_vr2 = self.BGPCli.filterSubnetTablesByOutboundRules(0, self.spsessions[0], self.vr2_g2)
        self.step.genInfo("sp_adv_to_vr2: %s" % sp_adv_to_vr2)
        vr2_learned = self.vrs[0]['vr_sess'].execute('sh ip bgp neighbors %s routes | tee /append -' % self.ecva_wan1)
        self.step.genInfo("vr2_learned: %s" % vr2_learned)
        for subnet in self.match_prefix_1.split('|'):
            assert_true(subnet in sp_adv_to_vr2)
            assert_true(subnet in vr2_learned)
        assert_true(self.unmatch_prefix not in sp_adv_to_vr2)
        assert_true(self.unmatch_prefix not in vr2_learned)
        # VR3
        sp_adv_to_vr3 = self.BGPCli.filterSubnetTablesByOutboundRules(0, self.spsessions[0], self.vr3_g1)
        self.step.genInfo("sp_adv_to_vr3: %s" % sp_adv_to_vr3)
        vr3_learned = self.vrs[1]['vr_sess'].execute('sh ip bgp neighbors %s routes | tee /append -' % self.ecva_lan0)
        self.step.genInfo("vr3_learned: %s" % vr3_learned)
        for subnet in self.match_prefix_2.split('|'):
            assert_true(subnet in sp_adv_to_vr3)
            assert_true(subnet in vr3_learned)
        assert_true(self.unmatch_prefix not in sp_adv_to_vr3)
        assert_true(self.unmatch_prefix not in vr3_learned)

    def test_TC_055_Source_Protocol_SDWAN_OSPF_Match_Prefix_Set_Permit(self):
        self.systemVxoaRouteFilterTemp()
