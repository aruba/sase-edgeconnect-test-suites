import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vrf_zone_datapath_temp import SystemVrfZoneDatapathTemp

pytestmark = [
    pytest.mark.test_vrf_zbf_selfgen_selfdest,
    pytest.mark.test_tc11_selfdest_to_wan_from_wanem_def_vrf_def_zone
]
class TestTc11SelfdestToWanFromWanemDefVrfDefZone(SystemVrfZoneDatapathTemp, TestCase):
    """
    VXOA-58428: Testcase for Selfdest traffic from wanem to wan0
    author: Anil Rao
    Features: VRF, ZBF, Selfgen, Selfdest, Firewall, Security policy
    """

    def init(self):
        self.zones = ["Default"]
        self.vrfs_sp1 = ["Default"]
        self.src_segment = self.vrfs_sp1[0]
        self.dst_segment = self.vrfs_sp1[0]

    def test_tc11_selfdest_to_wan_from_wanem_def_vrf_def_zone(self):
        self.step.genStep("Verify Selfdest traffic with ping to <wan0_IP> from wanem")
        self.sendallTraffic(src=self.traffic_dst7, src_type='wanem', dst_type='', dst_ip=self.flow_src_ip2, wanem_ip=self.ecva_wanem_eth1)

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

        assert_true(self.verifyFlowDetail(src_ip=self.ecva_wanem_eth1, dst_ip=self.flow_src_ip2, sp=self.sp1, port=0,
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
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)