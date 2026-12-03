import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_shaper_VRF,
    pytest.mark.test_vrf_shaper_17_shaper_change_max_bw_100m_min_bw_pc_10_min_bw_abs_8000_DefSeg
]
class Testvrfshaper17shaperchangemaxbw100mminbwpc10minbwabs8000DefSeg(SystemVxoaVrfShaperTemp, TestCase):
    """
    VXOA-58509: Change system BW = 100M, TC1 % Min BW  = 10, Abs = 8000, verify TC1 min BW is getting Max of TC1 min % BW and abs min b/w.
    Default Seg
    author: Natasha
    """
    def init(self):
        self.max_bw = 100000
        self.tc = ['1', '2', '3', '4', '5']
        self.prio = ['1', '2', '3', '4', '5']
        self.min_bw_pc = [10, None, None, None, None, None]
        self.min_bw_abs = [8000, None, None, None, None, None]
        self.gmsrest.removeApplyOverlay()

    def getExpBW(self):
        self.exp_bw = [max(self.max_bw * self.min_bw_pc[0] / 100, self.min_bw_abs[0])]

    def test_vrf_shaper_17_shaper_change_max_bw_100m_min_bw_pc_10_min_bw_abs_8000_DefSeg(self):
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