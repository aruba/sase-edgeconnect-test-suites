import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import time

pytestmark = [
    pytest.mark.systemtest_vxoa_61799,
    pytest.mark.bgp_nfr,
    pytest.mark.systemtest_bgp_enhancements,
    pytest.mark.test_05_vxoa_62144_verify_bgp_inbound_rtmap_with_set_communities_append
]
class test_05_vxoa_62144_verify_bgp_inbound_rtmap_with_set_communities_append(SystemVxoaBGPvrf, TestCase):
    """
    VXOA-62144 Set Multiple communities in advertised and received routes using BGP set communities action

    Configure inbound routemap with set action community(append)  and verify the received route community tag
     in the appliance.
    author: sselvarajan
    """
    def init(self):
        self.appliance = ApMgmGlobals.getApplianceByIndex('b')
        self.appliance_id = self.sps.index(self.appliance)
        self.vr_names = ['VR4', 'VR5']
        self.tg_names = []
        self.nh_vr4 = self.tb_params['tgb2-eth1']
        self.nh_vr5 = self.tb_params['VR6-G1']
        self.cmd_vr4 = ("ip route " + lab_credentials.get('ip_1481') + " 255.255.255.0 {}").format(self.nh_vr4)
        self.cmd_vr5 = ("ip route " + lab_credentials.get('ip_1573') + " 255.255.255.0 {}").format(self.nh_vr5)
        self.default_rtmap = "default_rtmap_in"
        self.red_rtmap = "red_rtmap_in"
        self.vr4_community = "111:101 112:102 113:103"
        self.vr5_community = "221:101 222:102 223:103"
        self.default_community = "100:200,101:201,102:202,103:203,104:204,105:205"
        self.red_community = "400:200,401:201,402:202,403:203,404:204,405:205"
        self.exp_def_comm = self.default_community
        self.exp_red_comm = (",".join(self.vr5_community.split(' '))) + ',' + self.red_community
        for i in self.vr4_community.split(' '): self.exp_def_comm = self.exp_def_comm + ',' + i
        self.vr4_rtmap_config = ["route-map map1 permit 10", "set community {}".format(self.vr4_community),
                                 "exit"]
        self.vr4_bgp_config = ["router bgp 200", "neighbor {} send-community".format(self.tb_params["ecvb-lan1"]),
                               "neighbor {} route-map map1 out".format(self.tb_params["ecvb-lan1"]),
                               'exit', 'exit']
        self.clear_vr4_bgp_config = ["router bgp 200",
                                     "no neighbor {} send-community".format(self.tb_params["ecvb-lan1"]),
                                     "no neighbor {} route-map map1 "
                                     "out".format(self.tb_params["ecvb-lan1"]),
                                     'exit', 'exit']
        self.vr5_rtmap_config = ["route-map map1 permit 10", "set community {}".format(self.vr5_community),
                                 "exit"]
        self.vr5_bgp_config = ["router bgp 300", "neighbor {} send-community".format(self.tb_params["ecvb-lan2"]),
                               "neighbor {} route-map map1 out".format(self.tb_params["ecvb-lan2"]),
                               'exit', 'exit']
        self.clear_vr5_bgp_config = ["router bgp 300",
                                     "no neighbor {} send-community".format(self.tb_params["ecvb-lan2"]),
                                     "no neighbor {} route-map map1 out".format(self.tb_params["ecvb-lan2"]),
                                     'exit', 'exit']
        self.bgp_ecva_vr4 = {"remote_as": 200, 'n_ip': self.tb_params['VR4-G1'],
                             'type': 'branch', 'rtmap_inbound': self.default_rtmap,
                             'rtmap_outbound': 'default_rtmap_bgp_outbound_br'}
        self.bgp_ecva_vr5_red = {"remote_as": 300, 'n_ip': self.tb_params['VR5-G1'],
                                 'type': 'branch', 'rtmap_inbound': self.red_rtmap,
                                 'rtmap_outbound': 'default_rtmap_bgp_outbound_br'}
        self.bgp_config_default = {'asn': '100', 'rtr_id': (lab_credentials.get('ip_0013'))}
        self.bgp_config_red = {'asn': '100', 'rtr_id': (lab_credentials.get('ip_2386'))}
        self.rtmap_default_in = {self.default_rtmap: {
                "map_type": "bgp-inbound",
                "prio": {
                    "10": {
                        "set": {
                            "bgp_community": self.default_community,
                            "bgp_comm_action": "append",
                            "action": "permit"
                        },
                        "match": {
                            "src_proto": "bgp"
                        },
                        "comment": "",
                        "gms_marked": 'false',
                        "enabled": 'true'
                    }
                }}}
        self.rtmap_red_in = {self.red_rtmap: {
            "map_type": "bgp-inbound",
            "prio": {
                "10": {
                    "set": {
                        "bgp_community": self.red_community,
                        "bgp_comm_action": "append",
                        "action": "permit"
                    },
                    "match": {
                        "src_proto": "bgp"
                    },
                    "comment": "",
                    "gms_marked": 'false',
                    "enabled": 'true'
                }
            }}}


    def test_05_vxoa_62144_verify_bgp_inbound_rtmap_with_set_communities_append(self):
        self.DefaultSeg_id = self.get_segment_id(segment="Default")
        self.RedSeg_id = self.get_segment_id(segment=self.all_segments[1])
        self.step.genStep("Configure route-map to send community {} in vr4- Default Segment".format(self.vr4_community))
        self.ConfigVR(self.vr4_rtmap_config, VR=self.vrs[0])
        self.ConfigVR(self.vr4_bgp_config, VR=self.vrs[0])
        self.step.genStep("Configure route-map to send community {} in vr5- "
                          "NonDefault Segment".format(self.vr5_community))
        self.ConfigVR(self.vr5_rtmap_config, VR=self.vrs[1])
        self.ConfigVR(self.vr5_bgp_config, VR=self.vrs[1])

        self.step.genStep("Configure bgp inbound route-map with 6 community values set for the default segment")
        self.BGPCli.configBGPInboundRouteMap(self.appliance_id, self.rtmap_default_in)
        self.step.genStep("Configure bgp inbound route-map with 6 community values set for the non-default segment")
        self.BGPCli.configBGPInboundRouteMap(self.appliance_id, self.rtmap_red_in)
        self.step.genStep("set the route-map {} for the bgp neighbor in default segment".format(self.default_rtmap))
        self.ConfigBGPNeighbour(self.appliance, **self.bgp_ecva_vr4)
        assert_true(self.ValidateBGPStatus(self.tb_params['VR4-G1'], appliance=self.spsessions[1], retry=20))
        self.step.genStep("set the route-map {} for the bgp neighbor in non-default segment".format(self.red_rtmap))
        self.ConfigBGPNeighbour(self.appliance, vrfname='Red', **self.bgp_ecva_vr5_red)
        assert_true(self.ValidateBGPStatus(self.tb_params['VR5-G1'], appliance=self.spsessions[1], vrf_name='Red',
                                           retry=20))
        self.step.genStep("Configure a static route on vr4: Default Segment")
        self.add_static_route_in_vr(self.vrs[0], self.cmd_vr4)
        time.sleep(60)
        self.step.genStep("Verify the community value {} in the appliance for the prefix "
                          (lab_credentials.get('ip_1481') + "/24").format(self.exp_def_comm))
        assert_true(self.BGPCli.verifyRouteMatchBGPCommunities(self.spsessions[1], sn_proto='bgp',
                                                               sn_str=(lab_credentials.get('ip_1481') + "/24"),
                                                               rt_exp_comm=self.exp_def_comm))
        self.step.genStep("Configure a static route on vr5: non-default Segment")
        self.add_static_route_in_vr(self.vrs[1], self.cmd_vr5)
        time.sleep(60)
        self.step.genStep("Verify the community value {} in the appliance for the prefix "
                          (lab_credentials.get('ip_1573') + "/24").format(self.exp_red_comm))
        assert_true(self.BGPCli.verifyRouteMatchBGPCommunities(self.spsessions[1], sn_proto='bgp',
                                                               sn_str=(lab_credentials.get('ip_1573') + "/24"),
                                                               rt_exp_comm=self.exp_red_comm))

    def tearDown(self):
        self.step.genStep("TEST_05_Teardown Started")
        self.step.genStep("Delete the static routes in VR")
        self.add_static_route_in_vr(self.vrs[0], self.cmd_vr4, delete=True)
        self.add_static_route_in_vr(self.vrs[1], self.cmd_vr5, delete=True)
        self.step.genStep("Delete the BGP inbound route-map {}".format(self.default_rtmap))
        self.delete_BGPInboundRouteMap(self.appliance_id)
        self.step.genStep("Delete routemap in VRs")
        self.ConfigVR(self.clear_vr4_bgp_config, VR=self.vrs[0])
        self.ConfigVR(['no route-map map1'], VR=self.vrs[0])
        self.ConfigVR(self.clear_vr5_bgp_config, VR=self.vrs[1])
        self.ConfigVR(['no route-map map1'], VR=self.vrs[1])
        self.step.genStep("TEST_05_Teardown Ended")
