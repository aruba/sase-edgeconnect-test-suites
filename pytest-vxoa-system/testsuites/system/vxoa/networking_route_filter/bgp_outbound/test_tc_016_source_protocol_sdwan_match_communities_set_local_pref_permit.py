import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.test_tc_016_source_protocol_sdwan_match_communities_set_local_pref_permit
]
class Test_TC_016_Source_Protocol_SDWAN_Match_Communities_Set_Local_Pref_Permit(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: SD-WAN (Local/Static)
    TC-016: Match: SD-WAN Fabric & communities; Set: Local Pref 110; verify.
    author: jhuang
    """
    def init(self):
        self.sp_names = ['sqabgp3-ecva', 'sqabgp3-ecvc']
        self.vr_names = ['sqabgp3-VR2']
        self.match_prefix = self.bgp_on_sp['1']['subnet'][0]
        self.match_comm = self.subnet_shared_matrix['1']['adv_bgp_community'][1]
        self.set_local_pref = 110
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "subshare", "comm_flt": self.match_comm},
                    "set": {"bgp_lcl_pref": self.set_local_pref, "action": "permit"}
                },
                "20": {
                    "self": 20, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "subshare"},
                    "set": {"bgp_lcl_pref": self.set_local_pref, "action": "permit"}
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
        self.step.genStep("You should see this configured prefix in router's show ip route bgp output.")
        output = self.vrs[0]['vr_sess'].execute('sh ip bgp %s' % self.match_prefix, timeout=60)
        self.step.genInfo(output)
        self.step.genStep("And Communities should be: %s" % self.match_comm)
        assert_true(self.match_comm in str(output))
        self.step.genStep("And Local Pref should be: %s" % self.set_local_pref)
        local_pref_str = 'localpref %s' % self.set_local_pref
        assert_true(local_pref_str in str(output))

    def test_TC_016_Source_Protocol_SDWAN_Match_Communities_Set_Local_Pref_Permit(self):
        self.systemVxoaRouteFilterTemp()
