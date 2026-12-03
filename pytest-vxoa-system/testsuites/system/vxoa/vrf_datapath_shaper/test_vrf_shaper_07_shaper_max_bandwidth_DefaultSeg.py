import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_shaper_VRF,
    pytest.mark.test_vrf_shaper_07_shaper_max_bandwidth_DefaultSeg
]
class Testvrfshaper07shapermaxbandwidthDefaultSeg(SystemVxoaVrfShaperTemp, TestCase):
    """
    VXOA-58499: Verify shaper max bandwidth Default

    author: Natasha
    """
    def init(self):
        self.min_bw_pc = [20, 20]
        self.ew_pc = [59, 10]
        self.max_bw_pc = [30, 100]
    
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
        
    def test_vrf_shaper_07_shaper_max_bandwidth_DefaultSeg(self):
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