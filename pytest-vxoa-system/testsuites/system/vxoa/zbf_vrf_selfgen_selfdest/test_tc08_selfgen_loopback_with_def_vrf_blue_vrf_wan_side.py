import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vrf_zone_datapath_temp import SystemVrfZoneDatapathTemp

pytestmark = [
    pytest.mark.test_vrf_zbf_selfgen_selfdest,
    pytest.mark.test_tc08_selfgen_loopback_with_def_vrf_blue_vrf_wan_side
]
class TestTc08SelfgenLoopbackWithDefVrfBlueVrfWanSide(SystemVrfZoneDatapathTemp, TestCase):
    """
    VXOA-58436: Testcase for Selfgen traffic from loopback interface to wan side TG
                1. with Default segment on both loopback and lan0 interface
                2. with non-default segment on loopback and Default segment on lan0 interface
                Features: VRF, ZBF, Selfgen, Selfdest, Firewall, Security policy, Loopback
    author: Anil Rao
    """

    def init(self):
        self.interfaces_sp2 = [self.apply_vrf_interface1]  # lan0
        self.zones = ["Default"]
        self.vrfs_1 = ["Default"]
        self.vrfs_2 = [self.blue_segment]
        self.src_segment = self.vrfs_1[0]
        self.dst_segment = self.vrfs_1[0]
        self.label = self.getLabel(self.sp1, interface_type=self.interface_type[0], label_name=self.all_lan_labels[1])

    def test_tc08_selfgen_loopback_with_def_vrf_blue_vrf_wan_side(self):
        self.step.genStep("Create loopback interface on ECVA")
        self.addloopback_vrf(sps=[self.sp1], label=self.label, zone=self.zones[0], vrf=self.vrfs_1[0])
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interfaces_sp2, vrfs=self.vrfs_1, zones=[self.zones[0]])
        self.step.genStep("Enable subnet sharing between appliances")
        self.enableSubnetSharing_vrf(self.sps)
        self.step.genStep("Create BIO and apply it to appliances")
        self.createBIO_vrf()
        self.applyBIO(BIO=self.Catchall, sps=[self.sp1, self.sp2])
        self.step.genInfo("Waiting for BIO to be applied")
        time.sleep(60)

        self.step.genStep("Verify Selfgen traffic with ping -I <lo_IP> <dest_IP> when l0 interface is in default segment")
        self.sendallTraffic(src=self.sp1, dst=self.traffic_dst1, src_ip=self.loopbackip, src_type='sp',
                            ping_int=self.loopbackip, ping_sp=True, ping=False)

        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"
        src_zone_id = self.get_zone_id_vrf(segment_name=self.src_segment, zone_name=self.zones[0])
        dst_zone_id = self.get_zone_id_vrf(segment_name=self.dst_segment, zone_name=self.zones[0])
        src_zone = self.zones[0] + " (" + str(src_zone_id) + ")"
        dst_zone = self.zones[0] + " (" + str(dst_zone_id) + ")"
        expected_segment_flow_details_sp1 = [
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

        expected_segment_flow_details_sp2 = [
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
             'value': 'Allowed by peer'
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

        assert_true(self.verifyFlowDetail(src_ip=self.loopbackip, dst_ip=self.flow_dst_ip2, sp=self.sp1, port=0, multiple_details=True, expected_flow_details=expected_segment_flow_details_sp1))
        assert_true(self.verifyFlowDetail(src_ip=self.loopbackip, dst_ip=self.flow_dst_ip2, sp=self.sp2, port=0,
                                          multiple_details=True, expected_flow_details=expected_segment_flow_details_sp2))
        self.abortSpTraffic(src=self.sp1, only_source=True)
        self.resetFlows()

        self.step.genStep("Update loopback interface vrf as blue")
        self.updateVrfLoopback(sp=self.sp1, interface=self.loopbackint, vrf=self.vrfs_2[0], zone=self.zones[0])
        self.step.genStep("Add DNAT rule")
        self.addIntersegment_DNAT(src_segment=self.vrfs_2[0], dst_segment=self.vrfs_1[0], dst_ip=self.dnat_dest_ip1)
        self.step.genStep("Add Security Policy")
        self.addSecurityPolicy_vrf(src_zone=self.zones[0], dst_zone=self.zones[0], src_segment=self.vrfs_2[0],
                                   dst_segment=self.vrfs_1[0], action="allow")

        self.step.genStep("Verify Selfgen traffic with ping -I <l0_IP> <dest_IP> -seg option when l0 interface is in blue segment")
        self.sendallTraffic(src=self.sp1, dst=self.traffic_dst1, src_ip=self.loopbackip, src_type='sp',
                            ping_int=self.loopbackip, seg=self.vrfs_2[0], ping_sp=True, ping=False)

        self.src_segment = self.vrfs_2[0]
        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"
        src_zone_id = self.get_zone_id_vrf(segment_name=self.src_segment, zone_name=self.zones[0])
        dst_zone_id = self.get_zone_id_vrf(segment_name=self.dst_segment, zone_name=self.zones[0])
        src_zone = self.zones[0] + " (" + str(src_zone_id) + ")"
        dst_zone = self.zones[0] + " (" + str(dst_zone_id) + ")"
        map_name = self.zones[0] + " to " + self.zones[0] + " (" + str(src_zone_id) + "_" + str(dst_zone_id) + ")"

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
                         'value': self.flow_dst_ip2
                         }

        expected_segment_flow_details_sp1 = [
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

        expected_segment_flow_details_sp2 = [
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
             'flow_field': 'NATed Source IP',
             'value': self.snat_ip[0]
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': 'Allow'
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Reason',
             'value': 'Allowed by peer'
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

        assert_true(self.verifyFlowDetail(src_ip=self.loopbackip, dst_ip=self.flow_dst_ip2, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_segment_flow_details_sp1))
        assert_true(self.verifyFlowDetail(src_ip=self.loopbackip, dst_ip=self.flow_dst_ip2, sp=self.sp2, port=0,
                                multiple_details=True, expected_flow_details=expected_segment_flow_details_sp2))

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.abortSpTraffic(src=self.sp1, only_source=True)
            self.resetFlows()
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            self.addSecurityPolicy_vrf(src_zone=self.zones[0], dst_zone=self.zones[0], src_segment=self.vrfs_2[0],
                                       dst_segment=self.vrfs_1[0], action="deny")
            self.deleteIntersegment_DNAT(segment=self.vrfs_2[0])
            self.gmsrest.removeApplyOverlay()
            self.deleteLoopback(sp=self.sp1, interfaces=[self.loopbackint])
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)