import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.test_tc_020_source_protocol_sdwan_match_communities_set_as_path
]
class Test_TC_020_Source_Protocol_SDWAN_Match_Communities_Set_AS_Path(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: SD-WAN (Local/Static)
    TC-020: Match: SD-WAN Fabric & communities; Set: AS Path prepend count; verify.
    author: jhuang
    """
    def init(self):
        self.sp_names = ['sqabgp3-ecva', 'sqabgp3-ecvc']
        self.vr_names = ['sqabgp3-VR2', 'sqabgp3-VR3']
        self.match_prefix = self.bgp_on_sp['1']['subnet'][0]
        self.match_comm = self.subnet_shared_matrix['1']['adv_bgp_community'][1]
        self.set_as_path = 5
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "subshare", "comm_flt": self.match_comm},
                    "set": {"bgp_asn_prepend_cnt": self.set_as_path, "action": "permit"}
                },
                "20": {
                    "self": 20, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "subshare"},
                    "set": {"bgp_asn_prepend_cnt": self.set_as_path, "action": "permit"}
                }
            }
        }
        self.rtmap_bgp_out['0']['bgp_103_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "subshare", "comm_flt": self.match_comm},
                    "set": {"bgp_asn_prepend_cnt": self.set_as_path, "action": "permit"}
                },
                "20": {
                    "self": 20, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "subshare"},
                    "set": {"bgp_asn_prepend_cnt": self.set_as_path, "action": "permit"}
                }
            }
        }

        # enable advertised bgp communities
        self.subnet_shared_matrix['1']['adv_bgp_community'][0] = 'enable'

    def setupTestScenarios(self):
        self.step.genStep("Config BGP Outbound Route-Map on appliance: %s" % self.sp_names[0])
        self.BGPCli.configBGPOutboundRouteMap(0, self.rtmap_bgp_out['0'])

        self.step.genStep("Enable advertised bgp communities on appliance: %s" % self.sp_names[1])
        self.spsessions[1].execute('system auto-subnet add-lcl-communities')

    def verifyBGPRedistribution(self):
        self.step.genStep("For inbound iBGP routes should not appended with ASN")
        vr_s_0 = self.vrs[0]['vr_sess']
        pr_a_s = self.bgp_on_vr['0']['neighbor'][0][1]
        ret1 = verifyRouteAppendedWithASN(vr_s_0, self.ecva_wan1, pr_a_s, self.set_as_path, 'iBGP')
        assert_true(ret1)

        self.step.genStep("You should see this configured prefix in VR2 show ip route bgp output.")
        out_1 = self.vrs[0]['vr_sess'].execute('sh ip bgp %s' % self.match_prefix, timeout=60)
        self.step.genInfo(out_1)
        self.step.genStep("And Communities should be: %s" % self.match_comm)
        assert_true(self.match_comm in str(out_1))

        self.step.genStep("For inbound eBGP routes should be appended with ASN")
        vr_s_1 = self.vrs[1]['vr_sess']
        pr_a_s = self.bgp_on_vr['1']['neighbor'][0][1]
        ret2 = verifyRouteAppendedWithASN(vr_s_1, self.ecva_lan0, pr_a_s, self.set_as_path, 'eBGP')
        assert_true(ret2)

        self.step.genStep("You should see this configured prefix in VR3 show ip route bgp output.")
        out_2 = self.vrs[1]['vr_sess'].execute('sh ip bgp %s' % self.match_prefix, timeout=60)
        self.step.genInfo(out_2)
        self.step.genStep("And Communities should be: %s" % self.match_comm)
        assert_true(self.match_comm in str(out_2))

    def test_TC_020_Source_Protocol_SDWAN_Match_Communities_Set_AS_Path(self):
        self.systemVxoaRouteFilterTemp()
