import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import time

pytestmark = [
    pytest.mark.systemtest_vxoa_61799,
    pytest.mark.bgp_nfr,
    pytest.mark.systemtest_bgp_enhancements,
    pytest.mark.test_03_vxoa_61779_verify_bgp_peer_log_messages_when_disabled_for_default_and_non_default_segments
]
class test_03_vxoa_61779_verify_bgp_peer_log_messages_when_disabled_for_default_and_non_default_segments(SystemVxoaBGPvrf, TestCase):
    '''
    (NFR-594) VXOA-54944:Need route advertisement loop detection
    Verify BGP peer log messages are not seen in the appliance when "BGP peer log" is disabled.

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

    def test_03_vxoa_61779_verify_bgp_peer_log_messages_when_disabled_for_default_and_non_default_segments(self):
        self.DefaultSeg_id = self.get_segment_id(segment="Default")
        self.RedSeg_id = self.get_segment_id(segment=self.all_segments[1])
        self.BlueSeg_id = self.get_segment_id(segment=self.all_segments[0])
        self.step.genStep("Disable Log BGP update messages for Default Segment")
        self.appliance_config['log_nbr_msgs'] = 'false'
        self.configbgp(self.appliance, **self.appliance_config)
        time.sleep(60)
        self.step.genStep("Disable Log BGP update messages for non-Default Segment")
        self.bgp_config_red['log_nbr_msgs'] = 'false'
        self.configbgp(self.appliance, **self.bgp_config_red)
        time.sleep(60)
        self.step.genStep("Configure a static route on vr3, vr4: Default and non-default Segments")
        self.add_static_route_in_vr(self.vrs[0], self.cmd_vr4)
        self.add_static_route_in_vr(self.vrs[1], self.cmd_vr5)
        time.sleep(60)
        self.step.genStep("Verify no BGP update message in log for both default and non_default segments")
        self.verify_bgp_update_messages(self.spsessions[1], negative=True)

    def tearDown(self):
        self.step.genStep("delete the static routes in VR")
        self.add_static_route_in_vr(self.vrs[0], self.cmd_vr4, delete=True)
        self.add_static_route_in_vr(self.vrs[1], self.cmd_vr5, delete=True)
        self.step.genStep("Enable Log BGP update messages for default segment")
        self.appliance_config['log_nbr_msgs'] = 'true'
        self.configbgp(self.appliance, **self.appliance_config)
        self.step.genStep("Enable Log BGP update messages for non-default segment")
        self.bgp_config_red['log_nbr_msgs'] = 'true'
        self.configbgp(self.appliance, **self.bgp_config_red)
