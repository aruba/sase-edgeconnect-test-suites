import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.VRF_PassThroughTunnels,
    pytest.mark.test_04_InternetTraffic_HA_DefaultSeg
]
class Test04InternetTrafficHADefaultSeg(SystemVrfPassThroughTunnelTemp,TestCase):
    """
    VXOA-57558-
    author: Natasha
    Send Internet traffic from TGA to <redacted-ip> through default Seg
    Verify flow : Seg - Default
                  Traffic Takes pass through tunnel
                  ecva is selected as Master
    """
    def before(self):
        self.tgs_name = [self.traffic_src1]
        self.pt_name = "Passthrough_INET1_%s" % "Testol01"
        self.step.genStep('Configure VRRP on appliance on spa and spb.')
        vrrp_cmds_spa = [("interface lan0 vrrp 50 ip " + lab_credentials.get('ip_0700')),
                       "interface lan0 vrrp 50 admin up",
                       "interface lan0 vrrp 50 priority 128"]
        for cmd in vrrp_cmds_spa:
            self.spsessions[0].execute(cmd)
        vrrp_cmds_spb = [("interface lan0 vrrp 50 ip " + lab_credentials.get('ip_0700')),
                         "interface lan0 vrrp 50 admin up",
                         "interface lan0 vrrp 50 priority 118"]
        for cmd in vrrp_cmds_spb:
            self.spsessions[1].execute(cmd)



    def test_04_InternetTraffic_HA_DefaultSeg(self):
        self.before()

        self.step.genStep("Fetch Seg Id for Default")
        src_seg = dst_seg ="Default" + " (" + str(self.get_segment_id(segment="Default")) + ")"

        self.step.genStep(("Send Traffic,ssh from tga to " + lab_credentials.get('ip_0385')))
        self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.tga = self.tgs[0]

        self.step.genStep("Reset flows before sending Traffic")
        self.resetFlows()

        self.step.genStep(("Send Traffic,ssh from tga to " + lab_credentials.get('ip_0385')))
        self.tga['tgsess'].execute(("ping " + lab_credentials.get('ip_0385')))

        self.step.genStep("Expected flow")
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value':src_seg
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': dst_seg
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Overlay',
             'value': 'Testol01'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': self.pt_name
             }
        ]
        self.step.genStep("Verifying flows")
        time.sleep(10)
        assert_true(self.verifyFlowDetail(src_ip=self.tb_params['TGA1-ETH1'], dst_ip=(lab_credentials.get('ip_0385')), sp=self.sp1, port='0', multiple_details=True, expected_flow_details=expected_flow_details))



    def tearDown(self):
        try:
            self.step.genStep("Abort Traffic")
            self.tga['tgsess'].execute("killall -9 ping")
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.resetFlows()
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)