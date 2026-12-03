import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.test_tc_075_source_protocol_bgp_set_as_path
]
class Test_TC_075_Source_Protocol_BGP_Set_AS_Path(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: BGP;
    TC-075: Match: Source Protocol:BGP; set: ASN Prepend Count (max 10); verify.
    author: jhuang
    """
    def init(self):
        self.sp_names = ['sqabgp3-ecva']
        self.vr_names = ['sqabgp3-VR2', 'sqabgp3-VR3']
        # set AS Path
        self.set_as_path = 10
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "bgp"},
                    "set": {"bgp_asn_prepend_cnt": self.set_as_path, "action": "permit"}
                }
            }
        }
        self.rtmap_bgp_out['0']['bgp_103_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "bgp"},
                    "set": {"bgp_asn_prepend_cnt": self.set_as_path, "action": "permit"}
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
        self.step.genStep("Verify appliance redistributes all BGP routes with AS Path prepend max 10")

        self.step.genStep("For inbound iBGP routes should not appended with ASN")
        vr_s_0 = self.vrs[0]['vr_sess']
        pr_a_s = self.bgp_on_vr['0']['neighbor'][0][1]
        ret1 = verifyRouteAppendedWithASN(vr_s_0, self.ecva_wan1, pr_a_s, self.set_as_path, 'iBGP')
        assert_true(ret1)

        self.step.genStep("For inbound eBGP routes should be appended with ASN")
        vr_s_1 = self.vrs[1]['vr_sess']
        pr_a_s = self.bgp_on_vr['1']['neighbor'][0][1]
        ret2 = verifyRouteAppendedWithASN(vr_s_1, self.ecva_lan0, pr_a_s, self.set_as_path, 'eBGP')
        assert_true(ret2)

    def test_TC_075_Source_Protocol_BGP_Set_AS_PATH(self):
        self.systemVxoaRouteFilterTemp()
