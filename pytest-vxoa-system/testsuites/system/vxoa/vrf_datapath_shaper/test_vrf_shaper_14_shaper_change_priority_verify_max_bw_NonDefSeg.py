import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_shaper_VRF,
    pytest.mark.test_vrf_shaper_14_shaper_change_priority_verify_max_bw_NonDefSeg
]
class Testvrfshaper14shaperchangepriorityverifymaxbwNonDefSeg(SystemVxoaVrfShaperTemp, TestCase):
    """
    VXOA-58506: Change priority of TC2 = 1 and TC1 = 2, verify max BW on TC1 and TC2.

    author: Natasha
    """
    def init(self):
        self.tc = ['1', '2', '3', '4', '5']
        self.prio = ['5', '2', '3', '4', '1']
        self.max_bw_pc = [100, 100, 20, 80, 50]
        self.max_bw_abs = [1000, 5000, 5000, 2000, 12000]
        self.min_bw_pc = [100, 100, 100, 100, 100]
        self.update_deployment_profile_vrf(self.sps[0], only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface"][1]], vrfs=["Red"], zones=["Default"])
        self.update_deployment_profile_vrf(self.sps[1], only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface"][1]], vrfs=["Red"], zones=["Default"])


    def getExpBW(self):
        bw5 = min(self.max_bw * self.max_bw_pc[4] / 100, self.max_bw_abs[4])  # 10000
        bw2 = min(self.max_bw * self.max_bw_pc[1] / 100, self.max_bw_abs[1])  # 5000
        bw3 = min(self.max_bw * self.max_bw_pc[2] / 100, self.max_bw_abs[2])  # 4000
        bw4 = self.max_bw - bw5 - bw2 - bw3 # 1000
        bw1 = 0

        self.exp_bw = [bw1, bw2, bw3, bw4, bw5]

    def test_vrf_shaper_14_shaper_change_priority_verify_max_bw_NonDefSeg(self):
        self.systemVxoaVrfShaperTemp()
        src_seg = dst_seg = "Red" + " (" + str(self.get_segment_id(segment="Red")) + ")"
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
