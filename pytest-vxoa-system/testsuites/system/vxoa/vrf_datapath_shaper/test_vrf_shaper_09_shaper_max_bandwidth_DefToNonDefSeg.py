import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_shaper_VRF,
    pytest.mark.test_vrf_shaper_09_shaper_max_bandwidth_DefToNonDefSeg
]
class Testvrfshaper09shapermaxbandwidthDefToNonDefSeg(SystemVxoaVrfShaperTemp, TestCase):
    """
    VXOA-58501: Verify shaper max bandwidth Default to Non-Default

    author: Natasha
    """
    def init(self):
        self.min_bw_pc = [20, 20]
        self.ew_pc = [59, 10]
        self.max_bw_pc = [30, 100]
        self.update_deployment_profile_vrf(self.sps[0], only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface"][1]], vrfs=["Default"], zones=["Default"])
        self.update_deployment_profile_vrf(self.sps[1], only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface"][1]], vrfs=["Red"], zones=["Default"])
        self.step.genStep("Add DNAT rule")
        self.addIntersegment_DNAT(src_segment="Default", dst_segment="Red", dst_ip=self.flow_dst_ip1)
        time.sleep(30)
        self.addIntersegment_DNAT(src_segment="Red", dst_segment="Default", dst_ip=self.flow_src_ip1)
        time.sleep(30)
        self.step.genStep("Add FWZ rule")
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default",
                                   src_segment="Default", dst_segment="Red", action="allow")
        time.sleep(30)
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default",
                                   src_segment="Red", dst_segment="Default", action="allow")
        time.sleep(30)

    def getExpBW(self):
        self.exp_bw1 = self.max_bw * self.min_bw_pc[0] / 100
        self.exp_bw2 = self.max_bw * self.min_bw_pc[1] / 100
        left_bw = self.max_bw - self.exp_bw1 - self.exp_bw2
        if (self.exp_bw1 + left_bw * self.ew_pc[0] / (self.ew_pc[0] + self.ew_pc[1])) > self.max_bw * self.max_bw_pc[0] / 100:
            self.exp_bw1 = self.max_bw * self.max_bw_pc[0] / 100
            self.exp_bw2 = self.max_bw - self.exp_bw1
        else:
            self.exp_bw1 = self.exp_bw1 + left_bw * self.ew_pc[0] / (self.ew_pc[0] + self.ew_pc[1])
            self.exp_bw2 = self.max_bw - self.exp_bw1
        self.exp_bw = [self.exp_bw1, self.exp_bw2]
        
    def test_vrf_shaper_09_shaper_max_bandwidth_DefToNonDefSeg(self):
        self.systemVxoaVrfShaperTemp()
        src_seg = "Default" + " (" + str(self.get_segment_id(segment="Default")) + ")"
        dst_seg = "Red" + " (" + str(self.get_segment_id(segment="Red")) + ")"

        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': src_seg
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': dst_seg
             }
        ]
        time.sleep(30)
        self.step.genStep("Verifying flows")
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sps[0], port='5781',
                                          multiple_details=True, expected_flow_details=expected_flow_details))

        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sps[0], port='1503',
                                          multiple_details=True, expected_flow_details=expected_flow_details))

        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sps[0], port='5631',
                                          multiple_details=True, expected_flow_details=expected_flow_details))

        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sps[0], port='2401',
                                          multiple_details=True, expected_flow_details=expected_flow_details))

        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sps[0], port='6647',
                                          multiple_details=True, expected_flow_details=expected_flow_details))

        self.update_deployment_profile_vrf(self.sps[0], only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface"][1]], vrfs=["Default"], zones=["Default"])
        self.update_deployment_profile_vrf(self.sps[1], only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface"][1]], vrfs=["Default"], zones=["Default"])

        self.step.genStep("Reset DNAT rule")
        self.deleteIntersegment_DNAT(segment="Default")
        time.sleep(30)
        self.deleteIntersegment_DNAT(segment="Red")
        time.sleep(30)
        self.step.genStep("Reset FWZ rule")
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default",
                                   src_segment="Red", dst_segment="Default", action="deny")
        time.sleep(30)
        self.addSecurityPolicy_vrf(src_zone=self.drive_data['all_zones'][0], dst_zone=self.drive_data['all_zones'][0],
                                   src_segment="Default", dst_segment="Red", action="deny")
        time.sleep(30)