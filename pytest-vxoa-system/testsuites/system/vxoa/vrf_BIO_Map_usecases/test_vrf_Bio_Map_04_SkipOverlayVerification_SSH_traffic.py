import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.VRF_BIO_MAPS,
    pytest.mark.test_vrf_Bio_Map_04_SkipOverlayVerification_SSH_traffic
]
class Test_vrf_Bio_Map_04_SkipOverlayVerification_SSH_traffic(SystemVrfBioMapUsecasesTemp, TestCase):
    """
    VXOA-56804:
    Verify Overlay and breakout policy for selected segment(RED) in flow for SSH Traffic
    Both BIOs applicable but flow hit the BIO with greater priority.
    author: Natasha
    """

    def init(self):
        self.createBIO_vrf(count=2)
        tgs_name = [self.traffic_src2, self.traffic_dst2]
        self.tgs = createSpecificTgInfos(tgs_name, 'full')
        self.tga = self.tgs[0]  # Traffic Generator A
        self.tgb = self.tgs[1]  # Traffic Generator B

    def test_vrf_Bio_Map_04_SkipOverlayVerification_SSH_traffic(self):
        segId = self.get_segment_id(segment="Red")
        self.step.genStep("Include all overlay created segment Red")
        self.IncludeOverlay(str(segId))
        time.sleep(40)
        self.step.genStep("Fetch Seg Id for Red")
        src_seg = dst_seg ="Red" + " (" + str(self.get_segment_id(segment="Red")) + ")"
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
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port='22',
                                          multiple_details=True, expected_flow_details=expected_flow_details))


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