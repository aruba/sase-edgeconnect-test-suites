import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_shaper_VRF,
    pytest.mark.test_vrf_shaper_19_shaper_change_max_bw_20m_max_bw_pc_50_max_bw_abs_2000_DefToNonDefSeg
]
class Testvrfshaper19shaperchangemaxbw20mmaxbwpc50maxbwabs2000DefToNonDefSeg(SystemVxoaVrfShaperTemp, TestCase):
    """
    VXOA-58511: System BW = 20M, TC1 % Max BW  = 50, Abs = 2000, verify TC1 max BW is getting Min of TC1 max % BW and abs max b/w.
    Default to Non-Default
    author: NatashaT
    """
    def init(self):
        self.tc = ['1', '2', '3', '4', '5']
        self.prio = ['1', '2', '3', '4', '5']
        self.max_bw_pc = [50, None, None, None, None, None]
        self.max_bw_abs = [2000, None, None, None, None, None]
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
        self.gmsrest.removeApplyOverlay()

    def getExpBW(self):
        self.exp_bw = [min(self.max_bw * self.max_bw_pc[0] / 100, self.max_bw_abs[0])]

    def test_vrf_shaper_19_shaper_change_max_bw_20m_max_bw_pc_50_max_bw_abs_2000_DefToNonDefSeg(self):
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