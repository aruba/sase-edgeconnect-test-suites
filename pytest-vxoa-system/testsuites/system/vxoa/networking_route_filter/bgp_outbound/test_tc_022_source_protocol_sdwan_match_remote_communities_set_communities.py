import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.networking_route_filter,
    pytest.mark.bgp_outbound,
    pytest.mark.networking_route_filter_mini_reg,
    pytest.mark.test_tc_022_source_protocol_sdwan_match_remote_communities_set_communities
]
class Test_TC_022_Source_Protocol_SDWAN_Match_Remote_Communities_Set_Communities(SystemVxoaRouteFilterTemp, TestCase):
    """
    BGP Outbound Route-map; Source-protocol: SD-WAN (Local/Static)
    TC-022: Match: SD-WAN Fabric & communities (use one of the remote tagged community); Set: communities; verify
    author: jhuang
    """
    def init(self):
        self.sp_names = ['sqabgp3-ecva', 'sqabgp3-ecvc']
        self.vr_names = ['sqabgp3-VR2', 'sqabgp3-VR3']
        self.match_prefix = self.bgp_on_sp['1']['subnet'][0]
        self.match_comm = '666:777'
        self.set_comm = '2020:7971'
        self.rtmap_bgp_out['0']['bgp_102_out']['prio']['40'] = {
            "self": 40,
            "comment": "",
            "enabled": True,
            "gms_marked": False,
            "match": {
                "src_proto": "subshare", "comm_flt": self.match_comm
            },
            "set": {
                "bgp_community": self.set_comm, "action": "permit"
            }
        }

        # enable advertised bgp communities
        self.subnet_shared_matrix['1']['adv_bgp_community'][0] = 'enable'
        self.subnet_shared_matrix['1']['adv_bgp_community'][1] = '444:555,666:777,888:999'

        # expected tagged communities
        self.exp_tag_comm = str(self.subnet_shared_matrix['1']['adv_bgp_community'][1]).replace(',', ' ')

    def setupTestScenarios(self):
        self.step.genStep("Config BGP Outbound Route-Map on appliance: %s" % self.sp_names[0])
        self.BGPCli.configBGPOutboundRouteMap(0, self.rtmap_bgp_out['0'])

        self.step.genStep("Enable advertised bgp communities on appliance: %s" % self.sp_names[1])
        self.spsessions[1].execute('system auto-subnet add-lcl-communities')
        adv_bgp_comm = self.subnet_shared_matrix['1']['adv_bgp_community'][1]
        self.spsessions[1].execute('system auto-subnet local-communities %s' % adv_bgp_comm)

    def verifyBGPRedistribution(self):
        self.step.genStep("You should see this configured prefix in SP1 contain communities: %s" % self.match_comm)
        # LRN_SPS,<redacted-ip>,LRN_BGP/BR
        cmd_1 = "sc sh subnet learned | grep 'LRN_SPS,%s' | grep %s | wc -l" % (self.ecvc_wan0, self.match_prefix)
        cmd_2 = "sc sh subnet learned | grep 'LRN_SPS,%s' | grep %s" % (self.ecvc_wan0, self.match_prefix)
        output_1 = 0
        output_2 = ''
        applianceCliToShell(self.spsessions[0])
        for num in range(1, 21):
            output_1 = self.spsessions[0].execute(cmd_1, timeout=60)
            if int(output_1) >= 1:
                output_2 = self.spsessions[0].execute(cmd_2, timeout=60)
                break
            else:
                time.sleep(10)
        applianceShellToCli(self.spsessions[0])
        assert_true(int(output_1) >= 1)

        row_1 = output_2.splitlines()[0]
        rows = [_f for _f in row_1.strip().replace(' ,', ',').split() if _f]
        self.step.genInfo(rows)
        assert_true(str(self.match_comm).replace(' ', ',') in rows[4])

        # remote Local/Static to VR2
        self.step.genStep("You should see this configured prefix in VR2 contain communities: %s" % self.set_comm)
        output = self.vrs[0]['vr_sess'].execute('sh ip bgp %s' % self.match_prefix, timeout=60)
        self.step.genInfo(output)
        assert_true(self.set_comm in str(output))

        # remote BGP to VR2
        self.step.genStep("You should see this configured prefix in VR2 contain communities: %s" % self.set_comm)
        output = self.vrs[0]['vr_sess'].execute('sh ip bgp %s' % self.bgp_on_vr['3']['subnet'][0], timeout=60)
        self.step.genInfo(output)
        assert_true(self.set_comm not in str(output))
        assert_true(self.exp_tag_comm in str(output))

        # remote OSPF to VR2
        self.step.genStep("You should see this configured prefix in VR2 contain communities: %s" % self.set_comm)
        output = self.vrs[0]['vr_sess'].execute('sh ip bgp %s' % self.ospf_on_vr['4']['subnet'][0], timeout=60)
        self.step.genInfo(output)
        assert_true(self.set_comm not in str(output))
        assert_true(self.exp_tag_comm in str(output))

    def test_TC_022_Source_Protocol_SDWAN_Match_Remote_Communities_Set_Communities(self):
        self.systemVxoaRouteFilterTemp()
