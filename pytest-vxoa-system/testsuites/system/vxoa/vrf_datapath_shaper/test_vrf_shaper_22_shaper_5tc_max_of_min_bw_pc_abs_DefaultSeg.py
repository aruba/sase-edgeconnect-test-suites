import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_shaper_VRF,
    pytest.mark.test_vrf_shaper_22_shaper_5tc_max_of_min_bw_pc_abs_DefaultSeg
]
class Testvrfshaper22shaper5tcmaxofminbwpcabsDefaultSeg(SystemVxoaVrfShaperTemp, TestCase):
    """
    VXOA-58514: Run traffic on 5 traffic classes and verify each TC is getting min BW based on max of % min bw and abs min bw.

    author: Natasha
    """
    def init(self):
        self.tc = ['1', '2', '3', '4', '5']
        self.prio = ['1', '2', '3', '4', '5']
        self.min_bw_pc = [10, 20, 30, 20, 50]
        self.min_bw_abs = [5000, 5000, 5000, 2000, 5000]

    def getExpBW(self):
        bw1 = max(self.max_bw * self.min_bw_pc[0] / 100, self.min_bw_abs[0]) #5000
        bw2 = max(self.max_bw * self.min_bw_pc[1] / 100, self.min_bw_abs[1]) #5000
        bw3 = max(self.max_bw * self.min_bw_pc[2] / 100, self.min_bw_abs[2]) #6000
        bw4 = max(self.max_bw * self.min_bw_pc[3] / 100, self.min_bw_abs[3]) #4000
        bw5 = self.max_bw - bw1 - bw2 - bw3 - bw4 #0

        self.exp_bw = [bw1, bw2, bw3, bw4, bw5]

    def test_vrf_shaper_22_shaper_5tc_max_of_min_bw_pc_abs_DefaultSeg(self):
        self.systemVxoaVrfShaperTemp()
        dst_seg = src_seg = "Default" + " (" + str(self.get_segment_id(segment="Default")) + ")"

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
