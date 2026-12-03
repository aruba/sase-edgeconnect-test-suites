import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import time

pytestmark = [
    pytest.mark.systemtest_vxoa_61799,
    pytest.mark.bgp_nfr,
    pytest.mark.systemtest_bgp_enhancements,
    pytest.mark.test_01_vxoa_61779_verify_bgp_peer_log_messages_in_both_default_and_non_default_segments
]
class test_01_vxoa_61779_verify_bgp_peer_log_messages_in_both_default_and_non_default_segments(SystemVxoaBGPvrf, TestCase):
    """
    VXOA-61779 New UI changes for BGP and OSPF Pages

    Verify BGP update messages in the appliance /var/log/messages when Log BGP messages enabled on both default and
     non-default segments.

    author: sselvarajan
    """
    def init(self):
        self.appliance = ApMgmGlobals.getApplianceByIndex('b')
        self.vr_names = ['VR4', 'VR5']
        self.tg_names = []
        # self.nh_vr3 = self.tb_params['site1-tg3-eth1']
        # self.nh_vr4 = self.tb_params['site1-tg4-eth1']
        self.nh_vr4 = self.tb_params['tgb2-eth1']
        self.nh_vr5 = self.tb_params['VR6-G1']
        self.cmd_vr4 = ("ip route " + lab_credentials.get('ip_1481') + " 255.255.255.0 {}").format(self.nh_vr4)
        self.cmd_vr5 = ("ip route " + lab_credentials.get('ip_1573') + " 255.255.255.0 {}").format(self.nh_vr5)

    def test_01_vxoa_61779_verify_bgp_peer_log_messages_in_both_default_and_non_default_segments(self):
        self.DefaultSeg_id = self.get_segment_id(segment="Default")
        self.RedSeg_id = self.get_segment_id(segment=self.all_segments[1])
        self.BlueSeg_id = self.get_segment_id(segment=self.all_segments[0])
        self.step.genStep("Configure a static route on vr4: Default Segment")
        self.add_static_route_in_vr(self.vrs[0], self.cmd_vr4)
        time.sleep(60)
        data = self.BgpNeighbour(self.spsessions[1])
        self.step.genStep("Verify BGP update message in log for default segment")
        self.verify_bgp_update_messages(self.spsessions[1], peer=data[self.tb_params['VR4-G1']]['Router ID'],
                                        as_path=200, nhop=self.tb_params['VR4-G1'], prefix=(lab_credentials.get('ip_1481') + "/24"))

        self.step.genStep("Configure a static route on vr5: non-default Segment(Red)")
        self.add_static_route_in_vr(self.vrs[1], self.cmd_vr5)
        time.sleep(60)
        data = self.BgpNeighbour(self.spsessions[1], ID=self.RedSeg_id)
        self.step.genStep("Verify BGP update message in log for non-default segment")
        self.verify_bgp_update_messages(self.spsessions[1], peer=data[self.tb_params['VR5-G1']]['Router ID'],
                                        as_path=300, nhop=self.tb_params['VR5-G1'], prefix=(lab_credentials.get('ip_1573') + "/24"))

    def tearDown(self):
        self.step.genStep("delete the static routes in VR")
        self.add_static_route_in_vr(self.vrs[0], self.cmd_vr4, delete=True)
        self.add_static_route_in_vr(self.vrs[1], self.cmd_vr5, delete=True)
