import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.test_tc_043_source_protocol_ospf_match_prefixes_set_as_path_max_10
]
class Test_TC_043_Source_Protocol_OSPF_Match_Prefixes_Set_AS_Path_Max_10(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: OSPF;
    TC-043: Match: OSPF,Prefixes; Set: AS Path prepend to 10 (max); verify.
    author: jhuang
    """
    def init(self):
        self.sp_names = ['sqabgp3-ecva', 'sqabgp3-ecvc']
        self.vr_names = ['sqabgp3-VR2', 'sqabgp3-VR3', 'sqabgp3-VR4']
        self.subnet_prefix = [(lab_credentials.get('ip_2718') + '/24'), (lab_credentials.get('ip_0108') + '/24'), (lab_credentials.get('ip_0114') + '/24'), (lab_credentials.get('ip_0115') + '/24'), (lab_credentials.get('ip_0125') + '/24')]
        self.match_prefix = (lab_credentials.get('ip_2718') + "/24|" + lab_credentials.get('ip_0107') + "/20")
        self.set_as_path = 10
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "ospf", "prefix": self.match_prefix},
                    "set": {"bgp_asn_prepend_cnt": self.set_as_path, "action": "permit"}
                }
            }
        }
        self.rtmap_bgp_out['0']['bgp_103_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "ospf", "prefix": self.match_prefix},
                    "set": {"bgp_asn_prepend_cnt": self.set_as_path, "action": "permit"}
                }
            }
        }

    def before(self):
        self.step.genStep("VR4 config static ip routes: %s" % self.subnet_prefix)
        self.vrs[2]['vr_sess'].execute("", timeout=120)
        self.vrs[2]['vr_sess'].execute("conf t")
        for subnet in self.subnet_prefix:
            self.vrs[2]['vr_sess'].execute(("ip route %s 255.255.255.0 %s") % (subnet.split('/')[0], self.vr1_g2))
        self.vrs[2]['vr_sess'].execute("end")
        self.vrs[2]['vr_sess'].execute("write")
        time.sleep(5)
        out2 = self.vrs[2]['vr_sess'].execute("sh run | i ip route")
        self.step.genInfo(out2)

    def after(self):
        self.step.genStep("VR4 remove static ip routes: %s" % self.subnet_prefix)
        self.vrs[2]['vr_sess'].execute("", timeout=120)
        self.vrs[2]['vr_sess'].execute("conf t")
        for subnet in self.subnet_prefix:
            self.vrs[2]['vr_sess'].execute(("no ip route %s 255.255.255.0 %s") % (subnet.split('/')[0], self.vr1_g2))
        self.vrs[2]['vr_sess'].execute("end")
        self.vrs[2]['vr_sess'].execute("write")
        time.sleep(5)
        out2 = self.vrs[2]['vr_sess'].execute("sh run | i ip route")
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
        for subnet in sp_adv_to_vr2:
            assert_true(subnet in vr2_learned)
        # AS Path
        self.step.genStep("For inbound iBGP routes should not appended with ASN")
        vr_s_0 = self.vrs[0]['vr_sess']
        pr_a_s = self.bgp_on_vr['0']['neighbor'][0][1]
        ret1 = verifyRouteAppendedWithASN(vr_s_0, self.ecva_wan1, pr_a_s, self.set_as_path, 'iBGP')
        assert_true(ret1)
        # VR3
        sp_adv_to_vr3 = self.BGPCli.filterSubnetTablesByOutboundRules(0, self.spsessions[0], self.vr3_g1)
        self.step.genInfo("sp_adv_to_vr3: %s" % sp_adv_to_vr3)
        vr3_learned = self.vrs[1]['vr_sess'].execute('sh ip bgp neighbors %s routes | tee /append -' % self.ecva_lan0)
        self.step.genInfo("vr3_learned: %s" % vr3_learned)
        for subnet in sp_adv_to_vr3:
            assert_true(subnet in vr3_learned)
        # AS Path
        self.step.genStep("For inbound eBGP routes should be appended with ASN")
        vr_s_1 = self.vrs[1]['vr_sess']
        pr_a_s = self.bgp_on_vr['1']['neighbor'][0][1]
        ret2 = verifyRouteAppendedWithASN(vr_s_1, self.ecva_lan0, pr_a_s, self.set_as_path, 'eBGP')
        assert_true(ret2)

    def test_TC_043_Source_Protocol_OSPF_Match_Prefixes_Set_AS_Path_Max_10(self):
        self.systemVxoaRouteFilterTemp()
