import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.VRF_BIO_MAPS,
    pytest.mark.test_vrf_Bio_Map_11_OverlayVerification_PolicyDrop
]
class Test_vrf_Bio_Map_11_OverlayVerification_PolicyDrop(SystemVrfBioMapUsecasesTemp, TestCase):
    """
    VXOA-56569:
    Verify Overlay and breakout policy for selected segment(RED) in flow for policy drop.
    author: Natasha
    """

    def init(self):
        self.wanem = self.drive_data['WANEM'][0]
        tgs_name=[self.traffic_src2]
        self.tgs = createSpecificTgInfos(tgs_name, 'full')
        self.tga = self.tgs[0]  # Traffic Generator TGA2


    def test_vrf_Bio_Map_11_OverlayVerification_PolicyDrop(self):
        self.step.genStep(" Add DNAT Rule ")
        self.addIntersegment_DNAT(src_segment="Red", dst_segment="Default", dst_ip=self.wanem)
        time.sleep(30)
        self.step.genStep(" Add FW Rule ")
        self.addSecurityPolicy_vrf(src_zone='BIO_zone', dst_zone="Default", src_segment="Red", dst_segment="Default", action="allow")
        time.sleep(30)
        BIOdetails=[]
        self.porto = ['icmp']
        for i in range(1):
            ol = overlay = "Testol0"+"%s" % i
            self.step.genStep("Add a new overlay '%s' in GMS Business Intent Overlays page." % ol)
            data = {'name': ol,
                                  'wanPorts': {"primary": ['1', '2'], "backup": []},
                                  'boostTraffic': True,
                                  'overlayFallbackOption': '3',
                                  'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                                     "localBreakout": {"primary": ["2"], "backup": []}},
                                  'match': {
                                      "overlayAcl": "{\"data\":{\"Overlay_%s\":{\"entry\":{\"10\":{\"protocol\":\"%s\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}" % (
                        ol, self.porto[i])}}

            BIOdetails.append(data)
        self.createBIO_vrf(BIOdetail=BIOdetails,count=1)
        time.sleep(30)
        self.step.genStep(" Fetch Segment ID ")
        src_seg = "Red" + " (" + str(self.get_segment_id(segment="Red")) + ")"
        dst_seg = "Default" + " (" + str(self.get_segment_id(segment="Default")) + ")"
        self.step.genStep("Send Traffic, Ping from TGA to WANEM for Red Seg")
        self.tga['tgsess'].execute("ping -I %s %s" % (self.tga["datapath_ip"] ,self.wanem))
        self.step.genStep("Expected FLow")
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
             'value': '20001 (ACL: 10)'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'WAN routing',
             'value': 'Policy Drop' # On 9.4.3 Value is "Policy Drop" instead in "Policy drop"
             }
        ]
        time.sleep(50)
        self.step.genStep("Verify flow")
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.wanem, sp=self.sp1, port='0',
                                          multiple_details=True, expected_flow_details=expected_flow_details))

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.step.genStep("Abort Traffic")
            self.tga['tgsess'].execute("exit")
            self.resetFlows()
            for tg in self.tgs:
                tg.close()
            self.addSecurityPolicy_vrf(src_zone=self.drive_data['all_zones'][0],
                                       dst_zone=self.drive_data['all_zones'][2], src_segment="Red",
                                       dst_segment="Blue", action="deny")
            self.deleteIntersegment_DNAT(segment="Red")
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)