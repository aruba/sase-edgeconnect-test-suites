import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.test_tc_023_source_protocol_sdwan_match_communities_set_nexthop
]
class Test_TC_023_Source_Protocol_SDWAN_Match_Communities_Set_NextHop(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: SD-WAN (Local/Static)
    TC-023: Match: SD-WAN Fabric & communities; Set: Next hop; verify.
    author: jhuang
    """
    def init(self):
        self.sp_names = ['sqabgp3-ecva', 'sqabgp3-ecvc']
        self.vr_names = ['sqabgp3-VR2', 'sqabgp3-VR3']
        self.match_prefix = self.bgp_on_sp['1']['subnet'][0]
        self.match_comm = self.subnet_shared_matrix['1']['adv_bgp_community'][1]
        # set nexthop
        self.set_nh_1 = (lab_credentials.get('ip_1249'))
        self.rtmap_bgp_out['0']['bgp_102_out'] = {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "self": 10, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "subshare", "comm_flt": self.match_comm},
                    "set": {"nhop_addr": self.set_nh_1, "action": "permit"}
                },
                "20": {
                    "self": 20, "comment": "", "enabled": True, "gms_marked": False,
                    "match": {"src_proto": "subshare"},
                    "set": {"nhop_addr": self.set_nh_1, "action": "permit"}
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
        self.step.genStep("Verify appliance redistributes route with configured IP")

        self.step.genStep("Check VR the next-hop value should be: %s" % self.set_nh_1)
        cmd_1 = 'sh ip bgp neighbors %s routes | include %s' % (self.ecva_wan1, self.match_prefix)
        output = self.vrs[0]['vr_sess'].execute(cmd_1)
        self.step.genInfo(output)
        assert_true(self.set_nh_1 in str(output))

    def test_TC_023_Source_Protocol_SDWAN_Match_Communities_Set_NextHop(self):
        self.systemVxoaRouteFilterTemp()
