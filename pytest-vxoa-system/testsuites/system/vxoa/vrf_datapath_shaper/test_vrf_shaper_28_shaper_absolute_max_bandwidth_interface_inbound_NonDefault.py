import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_shaper_VRF,
    pytest.mark.test_vrf_shaper_28_shaper_absolute_max_bandwidth_interface_inbound_NonDefault,
    pytest.mark.skip()
]
class Testvrfshaper28shaperabsolutemaxbandwidthinterfaceinboundNonDefault(SystemVxoaVrfShaperTemp, TestCase):
    """
    VXOA-58520: Verify Absolute Max BW with interface shaper. (Inbound Shaper)

    author: Natasha
    """
    def init(self):
        self.protocol = 'tcp'
        # VXOA-47604: Passthrough traffic through wan0 didn't use the interface shaper wan0
        # Zhigang: I suspect it never works for unidirectional traffic like UDP. The default passthrough
        # tunnel traffic depends on return (wan to lan) packet to discover wan interface because we don't
        # do routing in outbound to decide wan interface. If you try tcp traffic, it should work.
        self.direction = 'inbound'
        self.interface = 'wan0'
        self.tc = ['1', '2', '3', '4', '5']
        self.prio = ['1', '2', '3', '4', '5']
        self.max_bw_pc = [100, 100, 10, 80, 50]
        self.max_bw_abs = [3500, 3000, 4000, 2000, 2500]
        self.min_bw_pc = [100, 100, 100, 100, 100]
        self.update_deployment_profile_vrf(self.sps[0], only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface"][1]], vrfs=["Red"], zones=["Default"])
        self.update_deployment_profile_vrf(self.sps[1], only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface"][1]], vrfs=["Red"], zones=["Default"])


    def getExpBW(self):
        bw1 = min(self.max_bw * self.max_bw_pc[0] / 100, self.max_bw_abs[0])  # 3500
        bw2 = min(self.max_bw * self.max_bw_pc[1] / 100, self.max_bw_abs[1])  # 3000
        bw3 = min(self.max_bw * self.max_bw_pc[2] / 100, self.max_bw_abs[2])  # 2000
        bw4 = min(self.max_bw * self.max_bw_pc[3] / 100, self.max_bw_abs[3])  # 2000
        bw5 = min(self.max_bw * self.max_bw_pc[4] / 100, self.max_bw_abs[4])  # 2500

        self.exp_bw = [bw1, bw2, bw3, bw4, bw5]

    def test_vrf_shaper_28_shaper_absolute_max_bandwidth_interface_inbound_NonDefault(self):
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
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sps[0], port='5781',
                                  multiple_details=True, expected_flow_details=expected_flow_details))

        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sps[0], port='1503',
                                  multiple_details=True, expected_flow_details=expected_flow_details))

        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sps[0], port='5631',
                                  multiple_details=True, expected_flow_details=expected_flow_details))

        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sps[0], port='2401',
                                  multiple_details=True, expected_flow_details=expected_flow_details))

        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sps[0], port='6647',
                                  multiple_details=True, expected_flow_details=expected_flow_details))

        self.update_deployment_profile_vrf(self.sps[0], only_vrf_update=True,
                                           interfaces=[self.drive_data["apply_vrf_interface"][1]], vrfs=["Default"],
                                           zones=["Default"])
        self.update_deployment_profile_vrf(self.sps[1], only_vrf_update=True,
                                           interfaces=[self.drive_data["apply_vrf_interface"][1]], vrfs=["Default"],
                                           zones=["Default"])
