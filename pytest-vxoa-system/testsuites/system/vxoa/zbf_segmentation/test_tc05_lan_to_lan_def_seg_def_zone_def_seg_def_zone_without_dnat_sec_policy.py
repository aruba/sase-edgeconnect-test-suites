import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vrf_zone_datapath_temp import SystemVrfZoneDatapathTemp

pytestmark = [
    pytest.mark.test_vrf_zbf,
    pytest.mark.test_tc05_lan_to_lan_def_seg_def_zone_def_seg_def_zone_without_dnat_sec_policy
]
class TestTc05LanToLanDefSegDefZoneDefSegDefZoneWithDnatSecPolicy(SystemVrfZoneDatapathTemp, TestCase):
    """
    VXOA-56382: Testcase for inter vrf with Default segment Default zone one side and Default segment Default Zone other side with Security policy.
    Features: VRF, ZBF, Firewall, Security policy
    author: Anil Rao
    """

    def init(self):
        self.interfaces_1 = [self.apply_vrf_interface1] #lan0
        self.interfaces_2 = [self.apply_vrf_interface2] #lan1
        self.zones = ["Default"]
        self.vrfs_1 = ["Default"]
        self.vrfs_2 = ["Default"]
        self.src_segment = self.vrfs_1[0]
        self.dst_segment = self.vrfs_2[0]

    def test_tc05_lan_to_lan_def_seg_def_zone_def_seg_def_zone_without_dnat_sec_policy(self):
#        self.add_zones(self.zones)
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces_1, vrfs=self.vrfs_1, zones=[self.zones[0]])
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces_2, vrfs=self.vrfs_2, zones=[self.zones[0]])
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst5, ping=True, tcp_ports=[], udp_ports=[])
        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"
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
            },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'DNAT Rule ID',
             'value': 'None'
            },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'SNAT',
             'value': 'None'
            }]

        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip5, sp=self.sp1, port=0, multiple_details=True, expected_flow_details=expected_flow_details))

        src_zone_id = self.get_zone_id_vrf(segment_name=self.src_segment, zone_name=self.zones[0])
        dst_zone_id = self.get_zone_id_vrf(segment_name=self.dst_segment, zone_name=self.zones[0])
        src_zone = self.zones[0] + " (" + str(src_zone_id) + ")"
        dst_zone = self.zones[0] + " (" + str(dst_zone_id) + ")"
        expected_flow_details = [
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

        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip5, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details))

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.abortTraffic()
            self.resetFlows()
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)