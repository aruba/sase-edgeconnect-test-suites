import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vrf_zone_datapath_temp import SystemVrfZoneDatapathTemp

pytestmark = [
    pytest.mark.test_vrf_zbf_selfgen_selfdest,
    pytest.mark.test_tc15_selfdest_with_def_vrf_blue_vrf_from_tga_to_loopback
]
class TestTc15SelfdestWithDefVrfBlueVrfFromTgaToLoopback(SystemVrfZoneDatapathTemp, TestCase):
    """
    VXOA-58441: Testcase for Selfdest traffic from lan side TG to loopback interface
                1. with Default segment on lan0 interface and loopback interface
                2. with non-default segment on lan0 interface and Default segment on loopback interface
                3. with non-default segment on lan0 interface and non-default segment on loopback interface
                4. with default segment on lan0 interface and non-default segment on loopback interface
                Features: VRF, ZBF, Selfgen, Selfdest, Firewall, Security policy, Loopback
    author: Anil Rao
    """

    def init(self):
        self.interfaces_sp1 = [self.apply_vrf_interface1]  # lan0
        self.zones = ["Default", self.blue_zone]
        self.vrfs_1 = ["Default"]
        self.vrfs_2 = [self.blue_segment]
        self.vrfs_3 = [self.red_segment]
        self.src_segment = self.vrfs_1[0]
        self.dst_segment = self.vrfs_1[0]
        self.label = self.getLabel(self.sp1, interface_type=self.interface_type[0], label_name=self.all_lan_labels[1])

    def test_tc15_selfdest_with_def_vrf_blue_vrf_from_tga_to_loopback(self):
        self.add_zones([self.zones[1]])
        self.step.genStep("Update deployment profile of ECVA with lan0 interface in default segment and default zone")
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=[self.interfaces_sp1[0]], vrfs=self.vrfs_1, zones=[self.zones[0]])
        self.step.genStep("Create loopback interface on ECVA")
        self.addloopback_vrf(sps=[self.sp1], label=self.label, zone=self.zones[0], vrf=self.vrfs_1[0])
        self.step.genStep("Verify Selfdest traffic with ping <loopback_IP> when lan0 interface is in default segment")
        self.sendallTraffic(src=self.traffic_src1, dst_type='', dst_ip=self.loopbackip)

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

        assert_true(self.verifyFlowDetail(src_ip=self.flow_dst_ip1, dst_ip=self.loopbackip, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_segment_flow_details))
        self.abortTraffic(only_source=True)
        self.resetFlows()

        self.step.genStep("Update lan0 interface vrf as blue")
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=[self.interfaces_sp1[0]],
                                           vrfs=self.vrfs_2, zones=[self.zones[1]])
        self.step.genStep("Add DNAT rule")
        self.addIntersegment_DNAT(src_segment=self.vrfs_2[0], dst_segment=self.vrfs_1[0], dst_ip=self.loopback_ip_mask)
        self.step.genStep("Add Security Policy")
        self.addSecurityPolicy_vrf(src_zone=self.zones[1], dst_zone=self.zones[0], src_segment=self.vrfs_2[0],
                                   dst_segment=self.vrfs_1[0], action="allow")

        self.step.genStep("Verify Selfdest traffic with ping <loopback_IP> when lan0 interface is in blue segment")
        self.sendallTraffic(src=self.traffic_src1, dst_type='', dst_ip=self.loopbackip)

        self.src_segment = self.vrfs_2[0]
        self.dst_segment = self.vrfs_1[0]
        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"
        src_zone_id = self.get_zone_id_vrf(segment_name=self.src_segment, zone_name=self.zones[1])
        dst_zone_id = self.get_zone_id_vrf(segment_name=self.dst_segment, zone_name=self.zones[0])
        src_zone = self.zones[1] + " (" + str(src_zone_id) + ")"
        dst_zone = self.zones[0] + " (" + str(dst_zone_id) + ")"
        map_name = self.zones[1] + " to " + self.zones[0] + " (" + str(src_zone_id) + "_" + str(dst_zone_id) + ")"
        if self.beyond9600:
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
                 'sub_section': 'Segments',
                 'flow_field': 'DNAT Rule ID',
                 'value': self.dnat_rule_id[0]
                 },
                {'section': 'General',
                 'sub_section': 'Segments',
                 'flow_field': 'NATed Dest IP',
                 'value': "None"
                 },
                {'section': 'General',
                 'sub_section': 'Security',
                 'flow_field': 'Action',
                 'value': 'Allow'
                 },
                {'section': 'General',
                 'sub_section': 'Security',
                 'flow_field': 'Reason',
                 'value': 'Policy'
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
                 },
                {'section': 'General',
                 'sub_section': 'Security',
                 'flow_field': 'Map Name',
                 'value': map_name
                 },
                {'section': 'General',
                 'sub_section': 'Security',
                 'flow_field': 'Priority in Map',
                 'value': self.dnat_rule_id[0]
                 }]
        else:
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
                 'sub_section': 'Segments',
                 'flow_field': 'DNAT Rule ID',
                 'value': self.dnat_rule_id[0]
                 },
                {'section': 'General',
                 'sub_section': 'Segments',
                 'flow_field': 'NATed Dest IP',
                 'value': self.loopbackip
                 },
                {'section': 'General',
                 'sub_section': 'Security',
                 'flow_field': 'Action',
                 'value': 'Allow'
                 },
                {'section': 'General',
                 'sub_section': 'Security',
                 'flow_field': 'Reason',
                 'value': 'Policy'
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
                 },
                {'section': 'General',
                 'sub_section': 'Security',
                 'flow_field': 'Map Name',
                 'value': map_name
                 },
                {'section': 'General',
                 'sub_section': 'Security',
                 'flow_field': 'Priority in Map',
                 'value': self.dnat_rule_id[0]
                 }]

        assert_true(self.verifyFlowDetail(src_ip=self.flow_dst_ip1, dst_ip=self.loopbackip, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_segment_flow_details))
        self.abortTraffic(only_source=True)
        self.resetFlows()

        self.step.genStep("Update loopback interface vrf as blue and zone as blue")
        self.updateVrfLoopback(sp=self.sp1, interface=self.loopbackint, vrf=self.vrfs_2[0], zone=self.zones[1])
        self.step.genStep("Delete DNAT rule")
        self.deleteIntersegment_DNAT(segment=self.vrfs_2[0])
        self.step.genStep("Delete Security Policy")
        self.addSecurityPolicy_vrf(src_zone=self.zones[1], dst_zone=self.zones[0], src_segment=self.vrfs_2[0],
                                   dst_segment=self.vrfs_1[0], action="deny")

        self.step.genStep("Verify Selfdest traffic with ping <loopback_IP> when lan0 and loopback interface is in blue segment")
        self.sendallTraffic(src=self.traffic_src1, dst_type='', dst_ip=self.loopbackip)

        self.src_segment = self.vrfs_2[0]
        self.dst_segment = self.vrfs_2[0]
        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"
        src_zone_id = self.get_zone_id_vrf(segment_name=self.src_segment, zone_name=self.zones[1])
        dst_zone_id = self.get_zone_id_vrf(segment_name=self.dst_segment, zone_name=self.zones[1])
        src_zone = self.zones[1] + " (" + str(src_zone_id) + ")"
        dst_zone = self.zones[1] + " (" + str(dst_zone_id) + ")"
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

        assert_true(self.verifyFlowDetail(src_ip=self.flow_dst_ip1, dst_ip=self.loopbackip, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_segment_flow_details))
        self.abortTraffic(only_source=True)
        self.resetFlows()

        self.step.genStep("Update lan0 interface vrf as red and blue zone")
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=[self.interfaces_sp1[0]],
                                           vrfs=self.vrfs_3, zones=[self.zones[1]])
        self.step.genStep("Add DNAT rule")
        self.addIntersegment_DNAT(src_segment=self.vrfs_3[0], dst_segment=self.vrfs_2[0], dst_ip=self.loopback_ip_mask)
        self.step.genStep("Add Security Policy")
        self.addSecurityPolicy_vrf(src_zone=self.zones[1], dst_zone=self.zones[1], src_segment=self.vrfs_3[0],
                                   dst_segment=self.vrfs_2[0], action="allow")

        self.step.genStep("Verify Selfdest traffic with ping <loopback_IP> when lan0 interface is in red segment \
                            and loopback is in blue segment")
        self.sendallTraffic(src=self.traffic_src1, dst_type='', dst_ip=self.loopbackip)

        self.src_segment = self.vrfs_3[0]
        self.dst_segment = self.vrfs_2[0]
        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"
        src_zone_id = self.get_zone_id_vrf(segment_name=self.src_segment, zone_name=self.zones[1])
        dst_zone_id = self.get_zone_id_vrf(segment_name=self.dst_segment, zone_name=self.zones[1])
        src_zone = self.zones[1] + " (" + str(src_zone_id) + ")"
        dst_zone = self.zones[1] + " (" + str(dst_zone_id) + ")"
        map_name = self.zones[1] + " to " + self.zones[1] + " (" + str(src_zone_id) + "_" + str(dst_zone_id) + ")"
        if self.beyond9600:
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
                 'sub_section': 'Segments',
                 'flow_field': 'DNAT Rule ID',
                 'value': self.dnat_rule_id[0]
                 },
                {'section': 'General',
                 'sub_section': 'Segments',
                 'flow_field': 'NATed Dest IP',
                 'value': "None"
                 },
                {'section': 'General',
                 'sub_section': 'Security',
                 'flow_field': 'Action',
                 'value': 'Allow'
                 },
                {'section': 'General',
                 'sub_section': 'Security',
                 'flow_field': 'Reason',
                 'value': 'Policy'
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
                 },
                {'section': 'General',
                 'sub_section': 'Security',
                 'flow_field': 'Map Name',
                 'value': map_name
                 },
                {'section': 'General',
                 'sub_section': 'Security',
                 'flow_field': 'Priority in Map',
                 'value': self.dnat_rule_id[0]
                 }]
        else:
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
                 'sub_section': 'Segments',
                 'flow_field': 'DNAT Rule ID',
                 'value': self.dnat_rule_id[0]
                 },
                {'section': 'General',
                 'sub_section': 'Segments',
                 'flow_field': 'NATed Dest IP',
                 'value': self.loopbackip
                 },
                {'section': 'General',
                 'sub_section': 'Security',
                 'flow_field': 'Action',
                 'value': 'Allow'
                 },
                {'section': 'General',
                 'sub_section': 'Security',
                 'flow_field': 'Reason',
                 'value': 'Policy'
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
                 },
                {'section': 'General',
                 'sub_section': 'Security',
                 'flow_field': 'Map Name',
                 'value': map_name
                 },
                {'section': 'General',
                 'sub_section': 'Security',
                 'flow_field': 'Priority in Map',
                 'value': self.dnat_rule_id[0]
                 }]

        assert_true(self.verifyFlowDetail(src_ip=self.flow_dst_ip1, dst_ip=self.loopbackip, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_segment_flow_details))
        self.abortTraffic(only_source=True)
        self.resetFlows()

        self.step.genStep("Update lan0 interface vrf as default and zone as default")
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=[self.interfaces_sp1[0]],
                                           vrfs=self.vrfs_1, zones=[self.zones[0]])
        self.step.genStep("Delete DNAT rule")
        self.deleteIntersegment_DNAT(segment=self.vrfs_3[0])
        self.step.genStep("Add DNAT rule")
        self.addIntersegment_DNAT(src_segment=self.vrfs_1[0], dst_segment=self.vrfs_2[0], dst_ip=self.loopback_ip_mask)
        self.step.genStep("Delete Security Policy")
        self.addSecurityPolicy_vrf(src_zone=self.zones[1], dst_zone=self.zones[1], src_segment=self.vrfs_3[0],
                                   dst_segment=self.vrfs_2[0], action="deny")
        self.step.genStep("Add Security Policy")
        self.addSecurityPolicy_vrf(src_zone=self.zones[0], dst_zone=self.zones[1], src_segment=self.vrfs_1[0],
                                   dst_segment=self.vrfs_2[0], action="allow")

        self.step.genStep("Verify Selfdest traffic with ping <loopback_IP> when lan0 interface is in default segment \
                                    and loopback is in blue segment")
        self.sendallTraffic(src=self.traffic_src1, dst_type='', dst_ip=self.loopbackip)

        self.src_segment = self.vrfs_1[0]
        self.dst_segment = self.vrfs_2[0]
        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"
        src_zone_id = self.get_zone_id_vrf(segment_name=self.src_segment, zone_name=self.zones[0])
        dst_zone_id = self.get_zone_id_vrf(segment_name=self.dst_segment, zone_name=self.zones[1])
        src_zone = self.zones[0] + " (" + str(src_zone_id) + ")"
        dst_zone = self.zones[1] + " (" + str(dst_zone_id) + ")"
        map_name = self.zones[0] + " to " + self.zones[1] + " (" + str(src_zone_id) + "_" + str(dst_zone_id) + ")"
        if self.beyond9600:
            natted_ip = {'section': 'General',
                         'sub_section': 'Segments',
                         'flow_field': 'NATed Dest IP',
                         'value': "None"
                         }
        else:
            natted_ip = {'section': 'General',
                         'sub_section': 'Segments',
                         'flow_field': 'NATed Dest IP',
                         'value': self.loopbackip
                         }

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
                 'sub_section': 'Segments',
                 'flow_field': 'DNAT Rule ID',
                 'value': self.dnat_rule_id[0]
                 },
                natted_ip,
                {'section': 'General',
                 'sub_section': 'Security',
                 'flow_field': 'Action',
                 'value': 'Allow'
                 },
                {'section': 'General',
                 'sub_section': 'Security',
                 'flow_field': 'Reason',
                 'value': 'Policy'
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
                 },
                {'section': 'General',
                 'sub_section': 'Security',
                 'flow_field': 'Map Name',
                 'value': map_name
                 },
                {'section': 'General',
                 'sub_section': 'Security',
                 'flow_field': 'Priority in Map',
                 'value': self.dnat_rule_id[0]
                 }]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_dst_ip1, dst_ip=self.loopbackip, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_segment_flow_details))

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.abortTraffic(only_source=True)
            self.resetFlows()
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            self.step.genStep("Delete DNAT rule")
            self.deleteIntersegment_DNAT(segment=self.vrfs_1[0])
            self.step.genStep("Delete Security Policy")
            self.addSecurityPolicy_vrf(src_zone=self.zones[0], dst_zone=self.zones[1], src_segment=self.vrfs_1[0],
                                       dst_segment=self.vrfs_2[0], action="deny")
            self.deleteLoopback(sp=self.sp1, interfaces=[self.loopbackint])
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)