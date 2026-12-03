import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vrf_zone_datapath_temp import SystemVrfZoneDatapathTemp

pytestmark = [
    pytest.mark.test_vrf_zbf_selfgen_selfdest,
    pytest.mark.test_tc01_selfgen_def_vrf_blue_vrf
]
class TestTc01SelfgenDefVrfBlueVrf(SystemVrfZoneDatapathTemp, TestCase):
    """
    VXOA-58424: Testcase for Selfgen traffic to lan side TG with Default segment and Non-default segment scenario
    Features: VRF, ZBF, Selfgen, Selfdest, Firewall, Security policy
    author: Anil Rao
    """

    def init(self):
        self.interfaces_1 = [self.apply_vrf_interface1] #lan0
        self.zones = ["Default"]
        self.vrfs_1 = ["Default"]
        self.vrfs_2 = [self.blue_segment]
        self.src_segment = self.vrfs_1[0]
        self.dst_segment = self.vrfs_1[0]

    def test_tc01_selfgen_def_vrf_blue_vrf(self):
        self.step.genStep("Verify Selfgen traffic with ping <dest_IP> when lan0 interface is in default segment")
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces_1, vrfs=self.vrfs_1, zones=[self.zones[0]])
        self.sendallTraffic(src=self.sp1, dst=self.traffic_dst4, src_ip=self.flow_src_ip1, src_type='sp', ping_sp=True, ping=False)

        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"

        src_zone_id = self.get_zone_id_vrf(segment_name=self.src_segment, zone_name=self.zones[0])
        dst_zone_id = self.get_zone_id_vrf(segment_name=self.dst_segment, zone_name=self.zones[0])
        src_zone = self.zones[0] + " (" + str(src_zone_id) + ")"
        dst_zone = self.zones[0] + " (" + str(dst_zone_id) + ")"

        expected_segment_flow_details = [
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': src_seg
            },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': dst_seg
            },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': 'Allow'
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Reason',
             'value': 'Implicit Policy'
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Source Zone',
             'value': src_zone
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Dest Zone',
             'value': dst_zone
             }]

        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0, multiple_details=True, expected_flow_details=expected_segment_flow_details))
        self.abortSpTraffic(src=self.sp1, only_source=True)
        self.resetFlows()

        self.step.genStep("Verify Selfgen traffic with ping -I <lan0_src_IP> <dest_IP> when lan0 interface is in default segment")
        self.sendallTraffic(src=self.sp1, dst=self.traffic_dst4, src_ip=self.flow_src_ip1, src_type='sp',
                            ping_int=self.flow_src_ip1, ping_sp=True, ping=False)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_segment_flow_details))
        self.abortSpTraffic(src=self.sp1, only_source=True)
        self.resetFlows()

        self.step.genStep("Verify Selfgen traffic with ping -I <lan0_intf> <dest_IP> when lan0 interface is in default segment")
        self.sendallTraffic(src=self.sp1, dst=self.traffic_dst4, src_ip=self.flow_src_ip1, src_type='sp',
                            ping_int=self.apply_vrf_interface1, ping_sp=True, ping=False)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_segment_flow_details))
        self.abortSpTraffic(src=self.sp1, only_source=True)
        self.resetFlows()

        self.step.genStep("Verify Selfgen traffic with ping -I <wan0_src_IP> <dest_IP> when lan0 interface is in default segment")
        self.sendallTraffic(src=self.sp1, dst=self.traffic_dst4, src_ip=self.flow_src_ip2, src_type='sp',
                            ping_int=self.flow_src_ip2, ping_sp=True, ping=False)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip2, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_segment_flow_details))
        self.abortSpTraffic(src=self.sp1, only_source=True)
        self.resetFlows()

        self.step.genStep("Verify Selfgen traffic with ping -I <wan0_intf> <dest_IP> when lan0 interface is in default segment")

        expected_in_out_bound_ratio = [
            {'section': 'General',
             'sub_section': 'Stats',
             'flow_field': 'Outbound Ratio',
             'value': '1.00'
             },
            {'section': 'General',
             'sub_section': 'Stats',
             'flow_field': 'Inbound Ratio',
             'value': ''
             }]
        self.sendallTraffic(src=self.sp1, dst=self.traffic_dst4, src_ip=self.flow_src_ip2, src_type='sp',
                            ping_int=self.apply_vrf_interface2, ping_sp=True, ping=False)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip2, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_in_out_bound_ratio))
        self.abortSpTraffic(src=self.sp1, only_source=True)
        self.resetFlows()

        self.step.genStep("Verify Selfgen traffic with ping -I <lan0_src_IP> <dest_IP> -seg when lan0 interface is in blue segment")
        self.src_segment = self.vrfs_2[0]
        self.dst_segment = self.vrfs_2[0]
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces_1, vrfs=self.vrfs_2, zones=[self.zones[0]])

        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"

        src_zone_id = self.get_zone_id_vrf(segment_name=self.src_segment, zone_name=self.zones[0])
        dst_zone_id = self.get_zone_id_vrf(segment_name=self.dst_segment, zone_name=self.zones[0])
        src_zone = self.zones[0] + " (" + str(src_zone_id) + ")"
        dst_zone = self.zones[0] + " (" + str(dst_zone_id) + ")"

        expected_segment_flow_details = [
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': src_seg
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': dst_seg
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': 'Allow'
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Reason',
             'value': 'Implicit Policy'
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Source Zone',
             'value': src_zone
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Dest Zone',
             'value': dst_zone
             }]

        self.sendallTraffic(src=self.sp1, dst=self.traffic_dst4, src_ip=self.flow_src_ip1, src_type='sp',
                            ping_int=self.flow_src_ip1, ping_sp=True, ping=False, seg=self.src_segment)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_segment_flow_details))
        self.abortSpTraffic(src=self.sp1, only_source=True)
        self.resetFlows()

        self.step.genStep(
            "Verify Selfgen traffic with ping -I <lan0_intf> <dest_IP> -seg when lan0 interface is in blue segment")
        self.sendallTraffic(src=self.sp1, dst=self.traffic_dst4, src_ip=self.flow_src_ip1, src_type='sp',
                            ping_int=self.apply_vrf_interface1, ping_sp=True, ping=False, seg=self.src_segment)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_segment_flow_details))
        self.abortSpTraffic(src=self.sp1, only_source=True)
        self.resetFlows()

        self.step.genStep(
            "Verify Selfgen traffic with ping -I <wan0_src_IP> <dest_IP> -seg when lan0 interface is in blue segment")
        self.sendallTraffic(src=self.sp1, dst=self.traffic_dst4, src_ip=self.flow_src_ip2, src_type='sp',
                            ping_int=self.flow_src_ip2, ping_sp=True, ping=False, seg=self.src_segment)
        assert_true(self.verifyFlowsCount(0, ports=['0'], protocol="icmp", sp=self.sp1, src_ip=self.flow_src_ip2, dst_ip=self.flow_dst_ip1))
        self.abortSpTraffic(src=self.sp1, only_source=True)
        self.resetFlows()

        self.step.genStep(
            "Verify Selfgen traffic with ping -I <wan0_intf> <dest_IP> -seg when lan0 interface is in blue segment")

        self.sendallTraffic(src=self.sp1, dst=self.traffic_dst4, src_ip=self.flow_src_ip2, src_type='sp',
                            ping_int=self.apply_vrf_interface2, ping_sp=True, ping=False, seg=self.src_segment)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip2, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_in_out_bound_ratio))
        self.abortSpTraffic(src=self.sp1, only_source=True)
        self.resetFlows()

        self.step.genStep("Verify Selfgen traffic with ping <dest_IP> when lan0 interface is changed back to default segment")
        self.src_segment = self.vrfs_1[0]
        self.dst_segment = self.vrfs_1[0]
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces_1,
                                           vrfs=self.vrfs_1, zones=[self.zones[0]])

        self.sendallTraffic(src=self.sp1, dst=self.traffic_dst4, src_ip=self.flow_src_ip1, src_type='sp', ping_sp=True,
                            ping=False)

        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"
        src_zone_id = self.get_zone_id_vrf(segment_name=self.src_segment, zone_name=self.zones[0])
        dst_zone_id = self.get_zone_id_vrf(segment_name=self.dst_segment, zone_name=self.zones[0])
        src_zone = self.zones[0] + " (" + str(src_zone_id) + ")"
        dst_zone = self.zones[0] + " (" + str(dst_zone_id) + ")"

        expected_segment_flow_details = [
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': src_seg
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': dst_seg
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': 'Allow'
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Reason',
             'value': 'Implicit Policy'
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Source Zone',
             'value': src_zone
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Dest Zone',
             'value': dst_zone
             }]

        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_segment_flow_details))

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.abortSpTraffic(src=self.sp1, only_source=True)
            self.resetFlows()
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)