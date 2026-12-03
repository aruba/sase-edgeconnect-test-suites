import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import time
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_62144,
    pytest.mark.bgp_nfr,
    pytest.mark.systemtest_bgp_enhancements,
    pytest.mark.test_08_vxoa_62144_verify_bgp_outbound_rtmap_with_set_community_append
]
class test_08_vxoa_62144_verify_bgp_outbound_rtmap_with_set_community_append(SystemVxoaBGPvrf, TestCase):
    """
    VXOA-62144 Set Multiple communities in advertised and received routes using BGP set communities action

    Configure outbound routemap with set action community(add)  and verify the advertised routes
    community tag in the BGP peer.
    author: sselvarajan
    """
    def init(self):
        self.appliance = ApMgmGlobals.getApplianceByIndex('b')
        self.appliance_id = self.sps.index(self.appliance)
        self.vr_names = ['VR4', 'VR5']
        self.tg_names = []
        self.default_rtmap = "default_rtmap_out"
        self.red_rtmap = "red_rtmap_out"
        self.default_community = "100:200,101:201,102:202,103:203,104:204,105:205"
        self.red_community = "400:200,401:201,402:202,403:203,404:204,405:205"
        self.default_static = (lab_credentials.get('ip_2629') + "/24")
        self.red_static = (lab_credentials.get('ip_2620') + "/24")
        self.bgp_ecva_vr4 = {"remote_as": 200, 'n_ip': self.tb_params['VR4-G1'],
                             'type': 'branch', 'rtmap_inbound': 'default_rtmap_bgp_inbound_br',
                             'rtmap_outbound': self.default_rtmap}
        self.bgp_ecva_vr5_red = {"remote_as": 300, 'n_ip': self.tb_params['VR5-G1'],
                                 'type': 'branch', 'rtmap_inbound': 'default_rtmap_bgp_inbound_br',
                                 'rtmap_outbound': self.red_rtmap}
        self.bgp_config_default = {'asn': '100', 'rtr_id': (lab_credentials.get('ip_0013'))}
        self.bgp_config_red = {'asn': '100', 'rtr_id': (lab_credentials.get('ip_2386'))}
        self.sp2_default_community = "601:101,602:102,603:103"
        self.sp2_red_community = "701:101,702:102,703:103"
        self.rtmap_default_out = {self.default_rtmap: {
                "map_type": "bgp-outbound",
                "prio": {
                    "10": {
                        "set": {
                            "bgp_community": self.default_community,
                            "bgp_comm_action": "append",
                            "action": "permit"
                        },
                        "match": {
                            "src_proto": "subshare"
                        },
                        "comment": "",
                        "gms_marked": 'false',
                        "enabled": 'true'
                    }
                }}}
        self.rtmap_red_out = {self.red_rtmap: {
            "map_type": "bgp-outbound",
            "prio": {
                "10": {
                    "set": {
                        "bgp_community": self.red_community,
                        "bgp_comm_action": "append",
                        "action": "permit"
                    },
                    "match": {
                        "src_proto": "subshare"
                    },
                    "comment": "",
                    "gms_marked": 'false',
                    "enabled": 'true'
                }
            }}}


    def test_08_vxoa_62144_verify_bgp_outbound_rtmap_with_set_community_append(self):
        default_nw = re.sub(r"\.\d+$", ".0/24", self.getIntfIP(sess=self.spsessions[0], intf="lan0", cli_type='spcli'))
        red_nw = re.sub(r"\.\d+$", ".0/24", self.getIntfIP(sess=self.spsessions[0], intf="lan1", cli_type='spcli'))
        self.DefaultSeg_id = self.get_segment_id(segment="Default")
        self.RedSeg_id = self.get_segment_id(segment=self.all_segments[1])
        self.exp_default_comm = self.default_community + ',' + self.sp2_default_community
        self.exp_red_comm = self.red_community + ',' + self.sp2_red_community
        self.step.genStep("Configure bgp outbound route-map with 6 community values set for the default segment")
        self.BGPCli.configBGPOutboundRouteMap(self.appliance_id, self.rtmap_default_out)
        self.step.genStep("Configure bgp outbound route-map with 6 community values set for the non-default segment")
        self.BGPCli.configBGPOutboundRouteMap(self.appliance_id, self.rtmap_red_out)
        self.step.genStep("set the route-map {} for the bgp neighbor in default segment".format(self.default_rtmap))
        self.ConfigBGPNeighbour(self.appliance, **self.bgp_ecva_vr4)
        assert_true(self.ValidateBGPStatus(self.tb_params['VR4-G1'], appliance=self.spsessions[1], retry=20))
        self.step.genStep("set the route-map {} for the bgp neighbor in non-default segment".format(self.red_rtmap))
        self.ConfigBGPNeighbour(self.appliance, vrfname='Red', **self.bgp_ecva_vr5_red)
        assert_true(self.ValidateBGPStatus(self.tb_params['VR5-G1'], appliance=self.spsessions[1], vrf_name='Red',
                                           retry=20))
        time.sleep(100)
        self.step.genStep("Verify prefix and community value in {} for default segment".format(self.vrs[0]['name']))
        default_vr_data = self.getVrBgpRoutes(self.vrs[0]['vr_sess'], full_details=True, community=True)
        self.step.genStep("Actual routes default segment: {}".format(default_vr_data))
        assert_true(len([x for x in default_vr_data if
                         x['prefix'] == default_nw and
                         x['community'] == str(self.exp_default_comm.replace(',', " "))]) != 0)
        self.step.genStep("Verify prefix and community value in {} for Red segment".format(self.vrs[1]['name']))
        red_vr_data = self.getVrBgpRoutes(self.vrs[1]['vr_sess'], full_details=True, community=True)
        self.step.genStep("Actual routes Red segment: {}".format(red_vr_data))
        assert_true(len([x for x in red_vr_data if
                         x['prefix'] == red_nw and x['community'] == str(self.exp_red_comm.replace(',', " "))]) != 0)

    def tearDown(self):
        self.step.genStep("TEST_08_Teardown Started")
        self.step.genStep("Delete the BGP outbound route-map {}".format(self.default_rtmap))
        self.delete_BGPOutboundRouteMap(self.appliance_id)
        self.step.genStep("TEST_08_Teardown Ended")
