import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.networking_vrrp_vrf_extended,
    pytest.mark.test_vrrp_tc_00_setup
]
class testVrrpTc00Setup(SystemVxoaVRFTemp, TestCase):
    """
    VXOA-:
    Initial setup required to run VRRP on VRF.
    This setup test file hase to run only for VRF based vrrp cases.
    Red segment on Appliance A lan0
    Green seg on appliance B lan0
    Green seg on appliance C lan0
    Add Dnat rule and FWZ security to allow traffic from Red to Green.
    author: Pavan
    """
    def setUp(self):
        self.vrf_init()
        self.default_list = ["Default", "Default", "Default", "Default"]
        # AppA lan0 -Red, AppB lan0 -Green, AppC lan0 -Green
        self.segs = [self.all_segments[0],self.all_segments[0], self.all_segments[1], self.all_segments[1]]
        self.ifaces = self.drive_data['lan_ifaces']
        self.wan_int = self.drive_data['dep_interfaces']
        self.tgs_ip_to_add_dnat_rule = self.drive_data["tgs_ip"]

    def test_vrrp_tc_00_setup(self):
        self.add_segments(self.all_segments)
        segments = self.get_segments()
        self.step.genInfo("Available segments: %s" % segments)
        assert_true(all(seg in [seg_details['name'] for seg_details in segments] for seg in self.all_segments), "Unable to find added segments")
        #configire Deployment  page of 3 appliances.
        for app_index in range(4):
            self.update_deployment_profile_vrf(self.sps[app_index], label_update=True, zone_update=True,
                                               interfaces=[self.ifaces[app_index]],
                                               vrfs=[self.segs[app_index]], zones=[self.default_list[app_index]],
                                               labels=[self.all_lan_labels[0]])

        time.sleep(120)
        self.step.genStep("Update Labels in deployment profile")
        for i in range(4):
            self.update_deployment_profile_vrf(self.sps[i], label_update=True, zone_update=False,
                                               interfaces=[self.wan_int[0]],
                                               labels=[self.all_wan_labels[0]])
        time.sleep(120)
        #Add Dnat rule :Red - Green, Green - Red
        self.addIntersegment_DNAT(self.all_segments[0], self.all_segments[1], self.tgs_ip_to_add_dnat_rule[1], priority="20001")
        self.addIntersegment_DNAT(self.all_segments[1], self.all_segments[0], self.tgs_ip_to_add_dnat_rule[0], priority="20002")
        # Add security policy.: Default FWZ Red to Default FWZ Green and vice versa
        self.addSecurityPolicy_vrf(policy=None, src_zone=self.default_list[0], dst_zone=self.default_list[1],
                                   src_segment=self.all_segments[0], dst_segment=self.all_segments[1], priority='20001')
        self.addSecurityPolicy_vrf(policy=None, src_zone=self.default_list[0], dst_zone=self.default_list[1],
                                   src_segment=self.all_segments[1], dst_segment=self.all_segments[0], priority='20002')
        self.enableSubnetSharing_vrf(self.sps)
        self.createBIO()
        self.applyBIO()
