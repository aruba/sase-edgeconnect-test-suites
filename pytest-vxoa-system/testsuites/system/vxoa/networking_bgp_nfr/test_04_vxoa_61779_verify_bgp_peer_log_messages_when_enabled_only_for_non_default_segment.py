import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import time
import re
import copy

pytestmark = [
    pytest.mark.systemtest_vxoa_61779,
    pytest.mark.bgp_nfr,
    pytest.mark.systemtest_bgp_enhancements,
    pytest.mark.test_04_vxoa_61779_verify_bgp_peer_log_messages_when_enabled_only_for_non_default_segment
]
class test_04_vxoa_61779_verify_bgp_peer_log_messages_when_enabled_only_for_non_default_segment(SystemVxoaBGPvrf, TestCase):
    '''
    VXOA-61779 New UI changes for BGP and OSPF Pages

    Verify BGP update messages on the appliance /var/log/messages when Log BGP messages disabled for default segment,
     enabled for non-default segment.
    author: sselvarajan
    '''
    def init(self):
        self.appliance = ApMgmGlobals.getApplianceByIndex('b')
        self.appliance_config = {'asn': '100', 'rtr_id': (lab_credentials.get('ip_0013'))}
        self.bgp_config_red = {'asn': '100', 'rtr_id': (lab_credentials.get('ip_2386'))}
        self.vr_names = ['VR4', 'VR5']
        self.tg_names = []
        self.nh_vr4 = self.tb_params['tgb2-eth1']
        self.nh_vr5 = self.tb_params['VR6-G1']
        self.cmd_vr4 = ("ip route " + lab_credentials.get('ip_1481') + " 255.255.255.0 {}").format(self.nh_vr4)
        self.cmd_vr5 = ("ip route " + lab_credentials.get('ip_1573') + " 255.255.255.0 {}").format(self.nh_vr5)

    def test_04_vxoa_61779_verify_bgp_peer_log_messages_when_enabled_only_for_non_default_segment(self):
        self.DefaultSeg_id = self.get_segment_id(segment="Default")
        self.RedSeg_id = self.get_segment_id(segment=self.all_segments[1])
        self.step.genStep("Disable Log BGP update messages for Default Segment")
        self.appliance_config['log_nbr_msgs'] = 'false'
        self.configbgp(self.appliance, **self.appliance_config)
        self.step.genStep("Enable Log BGP update messages for Red Segment")
        self.bgp_config_red['log_nbr_msgs'] = 'true'
        self.configbgp(self.appliance, 'Red', **self.bgp_config_red)
        time.sleep(60)
        self.step.genStep("Configure a static route on vr3: Default Segment")
        self.add_static_route_in_vr(self.vrs[0], self.cmd_vr4)
        self.step.genStep("Verify no BGP update message in log for default segment")
        self.verify_bgp_update_messages(self.spsessions[1], negative=True)
        self.step.genStep("Configure a static route on vr4: non-default Segment(Red)")
        self.add_static_route_in_vr(self.vrs[1], self.cmd_vr5)
        time.sleep(60)
        data = self.BgpNeighbour(self.spsessions[1], ID=self.RedSeg_id)
        self.step.genStep("Verify BGP update message in log for non-default segment")
        self.verify_bgp_update_messages(self.spsessions[1], peer=data[self.tb_params['VR5-G1']]['Router ID'],
                                        as_path=300, nhop=self.tb_params['VR5-G1'], prefix=(lab_credentials.get('ip_1573') + "/24"))

    def tearDown(self):
        self.step.genStep("TEST_04_Teardown Started")
        self.step.genStep("Delete the static routes in VR")
        self.add_static_route_in_vr(self.vrs[0], self.cmd_vr4, delete=True)
        self.add_static_route_in_vr(self.vrs[1], self.cmd_vr5, delete=True)
        self.step.genStep("Enable Log BGP update messages for default segment")
        self.appliance_config['log_nbr_msgs'] = 'true'
        self.configbgp(self.appliance, **self.appliance_config)
        self.step.genStep("TEST_04_Teardown Ended")
