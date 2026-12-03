import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.VRF_BIO_MAPS,
    pytest.mark.test_vrf_Bio_Map_06_OverlayVerification_forSegBlue
]
class Test_vrf_Bio_Map_06_OverlayVerification_forSegBlue(SystemVrfBioMapUsecasesTemp, TestCase):
    """
    VXOA-56564:
    Verify flow details when traffic sent on blue seg with overlay (Priority 1) is included which is skipped for Red Seg
    author: Natasha
    """

    def init(self):
        tgs_name = [self.traffic_src1, self.traffic_dst1]
        self.tgs = createSpecificTgInfos(tgs_name, 'full')
        self.tga = self.tgs[0]  # Traffic Generator TGA2
        self.tgb = self.tgs[1]  # Traffic Generator TGB2

    def test_vrf_Bio_Map_06_OverlayVerification_forSegBlue(self):
        bioID = self.createBIO_vrf(count=2)
        segId = [self.get_segment_id(segment="Red"),self.get_segment_id(segment="Blue")]
        self.step.genStep("Skip overlay with prio 1 for segment Red")
        self.skipOverlay(str(segId[0]), bioID[0])
        time.sleep(60)
        self.step.genStep("Fetch segment ID for Blue seg")
        src_seg = dst_seg ="Blue" + " (" + str(self.get_segment_id(segment="Blue")) + ")"
        self.step.genStep("Send Traffic,ssh from tga to tgb")
        self.tga['tgsess'].execute("sshpass -p %s ssh root@%s" % (lab_credentials.get('root_password'), self.tgb["datapath_ip"]))
        self.step.genStep(" Expected Flow ")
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
             'value': '20002 (ACL: 1000)'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Overlay',
             'value': 'Testol01'
             }
        ]
        time.sleep(50)
        self.step.genStep("Verifying flows")
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip2, dst_ip=self.flow_dst_ip2, sp=self.sp1, port='22',
                                          multiple_details=True, expected_flow_details=expected_flow_details))
        self.IncludeOverlay(str(segId[0]))
        time.sleep(60)

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.step.genStep("Abort Traffic")
            self.tga['tgsess'].execute("exit")
            self.resetFlows()
            for tg in self.tgs:
                tg.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)