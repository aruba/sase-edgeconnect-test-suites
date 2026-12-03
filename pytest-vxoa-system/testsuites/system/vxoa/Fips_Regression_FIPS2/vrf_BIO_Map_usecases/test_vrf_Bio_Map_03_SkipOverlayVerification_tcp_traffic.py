import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.FIPS_Regression_VRF_FIPS2,
    pytest.mark.test_vrf_Bio_Map_03_SkipOverlayVerification_tcp_traffic_FIPS2
]
class Test_vrf_Bio_Map_03_SkipOverlayVerification_tcp_traffic_FIPS2(SystemVrfBioMapUsecasesTemp, TestCase):
    """
    VXOA-56563:
    Verify Skipped Overlay and breakout policy for selected segment(RED) in flow
    author: Natasha
    """

    def init(self):
        self.bioID = self.createBIO_vrf(count=2)

    def setUp(self):
        self.vrf_init()
        #'''
        self.sps = ApMgmGlobals.getallAppliance()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.traffic_src1 = self.drive_data['traffic_src'][0]
        self.traffic_dst1 = self.drive_data['traffic_dst'][0]
        self.flow_src_ip1 = self.drive_data['flow_src_ip'][0]
        self.flow_dst_ip1 = self.drive_data['flow_dst_ip'][0]
        self.init()
        self.skip_errors = True
        self.step.genInfo("Completed Initial setup")
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface"][1]], vrfs=["Red"], zones=["BIO_zone"])
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface_tlan"][1]], vrfs=["Red"], zones=["BIO_zone"])

    def test_vrf_Bio_Map_03_SkipOverlayVerification_tcp_traffic_FIPS2(self):
        segId = self.get_segment_id(segment="Red")
        self.step.genStep("Skip overlay with Prio. 1 for segment Red")
        self.skipOverlay(str(segId),self.bioID[0])
        time.sleep(40)
        self.step.genStep("Send Traffic")
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, ping=False, tcp_ports=['5060'], udp_ports=[])
        self.step.genStep("Fetch Seg Id for Red")
        src_seg = "Red" + " (" + str(self.get_segment_id(segment="Red")) + ")"
        dst_seg = src_seg
        self.step.genStep("Expected flow")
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
             'sub_section': 'Route',
             'flow_field': 'Priority in Map (ACL)',
             'value': '20003 (ACL: 1000)'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'SrcVRF-specific overlays skipped as per policy',
             'value': 'Testol01'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Overlay',
             'value': 'Testol02'
             }
        ]
        time.sleep(50)
        self.step.genStep("Verifying flows")
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port='5060',
                                          multiple_details=True, expected_flow_details=expected_flow_details))
        self.IncludeOverlay(str(segId))
        time.sleep(50)

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.step.genStep("Abort Traffic")
            self.abortTraffic()
            self.resetFlows()
            self.traffic_src_sess.close()
            self.traffic_dst_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)