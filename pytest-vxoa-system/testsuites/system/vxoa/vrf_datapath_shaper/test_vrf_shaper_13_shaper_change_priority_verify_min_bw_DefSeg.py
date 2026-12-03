import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_shaper_VRF,
    pytest.mark.test_vrf_shaper_13_shaper_change_priority_verify_min_bw_DefSeg
]
class Testvrfshaper13shaperchangepriorityverifyminbwDefSeg(SystemVxoaVrfShaperTemp, TestCase):
    """
    VXOA-58505: Change priority of TC2 = 1 and TC1 = 2, verify min BW on TC1 and TC2.
           for default Seg

    author: Natasha
    """
    def init(self):
        self.tc = ['1', '2', '3', '4', '5']
        self.prio = ['5', '2', '3', '4', '1']
        self.min_bw_pc = [10, 20, 30, 20, 50]
        self.min_bw_abs = [5000, 5000, 5000, 2000, 5000]

    def getExpBW(self):
        bw5 = max(self.max_bw * self.min_bw_pc[4] / 100, self.min_bw_abs[4])  # 10000
        bw2 = max(self.max_bw * self.min_bw_pc[1] / 100, self.min_bw_abs[1])  # 5000
        bw3 = self.max_bw - bw5 - bw2  # 5000
        bw4 = 0  # 0
        bw1 = 0  # 0

        self.exp_bw = [bw1, bw2, bw3, bw4, bw5]

    def test_vrf_shaper_13_shaper_change_priority_verify_min_bw_DefSeg(self):
        self.systemVxoaVrfShaperTemp()
        src_seg = dst_seg = "Default" + " (" + str(self.get_segment_id(segment="Default")) + ")"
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