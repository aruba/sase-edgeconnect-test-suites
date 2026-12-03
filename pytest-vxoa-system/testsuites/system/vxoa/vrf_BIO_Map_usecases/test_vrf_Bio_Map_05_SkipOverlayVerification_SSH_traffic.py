import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.VRF_BIO_MAPS,
    pytest.mark.test_vrf_Bio_Map_05_SkipOverlayVerification_SSH_traffic
]
class Test_vrf_Bio_Map_05_SkipOverlayVerification_SSH_traffic(SystemVrfBioMapUsecasesTemp, TestCase):
    """
    VXOA-56805:
    Verify Overlay and breakout policy for selected segment(RED) in flow
    BIO on prio 1 and 2 match criteria is not satisfied ,so goes on bio with prio 3rd
    author: Natasha
    """

    def init(self):
        tgs_name = [self.traffic_src2, self.traffic_dst2]
        self.tgs = createSpecificTgInfos(tgs_name, 'full')
        self.tga = self.tgs[0]  # Traffic Generator A
        self.tgb = self.tgs[1]  # Traffic Generator B

    def test_vrf_Bio_Map_05_SkipOverlayVerification_SSH_traffic(self):
        BIOdetails=[]
        self.porto = ['icmp','udp','tcp']
        for i in range(3):
            ol = "Testol0"+"%s" % i
            self.step.genStep("Add a new overlay '%s' in GMS Business Intent Overlays page." % ol)
            data = {'name': ol,
                                  'wanPorts': {"primary": ['1', '2'], "backup": []},
                                  'boostTraffic': True,
                                  'overlayFallbackOption': '1',
                                  'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                                     "localBreakout": {"primary": ["2"], "backup": []}},
                                  'match': {
                                      "overlayAcl": "{\"data\":{\"Overlay_%s\":{\"entry\":{\"10\":{\"protocol\":\"%s\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}" % (
                        ol, self.porto[i])}}

            self.step.genStep("Add a new overlay '%s' in GMS Business Intent Overlays page." % ol)
            BIOdetails.append(data)
        self.createBIO_vrf(BIOdetail=BIOdetails,count=3)
        time.sleep(40)
        self.step.genStep("Send Traffic,ssh from tga to tgb")
        self.tga['tgsess'].execute("sshpass -p %s ssh root@%s" % (lab_credentials.get('root_password'), self.tgb["datapath_ip"]))
        src_seg = dst_seg = "Red" + " (" + str(self.get_segment_id(segment="Red")) + ")"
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
             'value': '20005 (ACL: 10)'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Overlay',
             'value': 'Testol02'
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