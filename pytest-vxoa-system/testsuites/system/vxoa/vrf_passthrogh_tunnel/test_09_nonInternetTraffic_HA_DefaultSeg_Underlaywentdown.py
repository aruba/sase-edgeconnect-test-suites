import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.VRF_PassThroughTunnels,
    pytest.mark.test_09_nonInternetTraffic_HA_DefaultSeg_Underlaywentdown
]
class Test09nonInternetTrafficHADefaultSegUnderlaywentdown(SystemVrfPassThroughTunnelTemp,TestCase):
    """
    VXOA-57563-
    author: Natasha
    Send Non-Internet traffic from TGA to TGC through default Seg
    Verify flow : Seg - Default
                  underlay went down on appliance ECVA and ECVB both as they are in HA
                  Traffic Takes pass through
                  ecva is selected as Master
    """
    def before(self):
        if self.beyond920:
            self.WAN_routing=('Passthrough_MPLS1_Testol01 (' + lab_credentials.get('ip_0697') + ',wan0)')
        else:
            self.WAN_routing=('Passthrough_MPLS1_Testol01 (nexthop_' + lab_credentials.get('ip_0697') + '_wan0-236541309022022)')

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



    def test_09_nonInternetTraffic_HA_DefaultSeg_Underlaywentdown(self):
        self.before()

        self.step.genStep("ecvc make underlay down")
        self.spsessions[2].execute("interface tunnel %s admin %s" % ("to_SQA-AUTO18-ECVA_Testol01", 'down'))
        self.spsessions[2].execute("interface tunnel %s admin %s" % ("to_SQA-AUTO18-ECVB_Testol01", 'down'))

        self.step.genStep("Reset flows before sending Traffic")
        time.sleep(30)
        self.resetFlows()

        self.step.genStep("Send non-internet traffic from tga to tgb")
        self.sendallTraffic(src_ip=self.tb_params['TGA1-ETH1'], dst_ip=self.tb_params['TGC1-ETH1'],
                            src=self.traffic_src1, dst=self.traffic_dst1, ping=True, tcp_ports=[], udp_ports=[])

        self.step.genStep("Expected flow")
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': 'Default (0)'
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': 'Default (0)'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Overlay',
             'value': 'Testol01'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'WAN routing',
             'value': ('Passthrough_MPLS1_Testol01 (' + lab_credentials.get('ip_0697') + ',wan0)')
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'Passthrough_MPLS1_Testol01'
             }

        ]
        self.step.genStep("Verifying flows")
        time.sleep(60)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port='0', multiple_details=True, expected_flow_details=expected_flow_details))

    def tearDown(self):
        try:
            self.step.genStep("ecvc make underlay up")
            self.spsessions[2].execute("interface tunnel %s admin %s" % ("to_SQA-AUTO18-ECVB_Testol01", 'up'))
            self.spsessions[2].execute("interface tunnel %s admin %s" % ("to_SQA-AUTO18-ECVA_Testol01", 'up'))
            self.step.genStep("Abort Traffic")
            self.abortTraffic()

            self.step.genInfo("Restore settings as part of Tear down process.")
            self.resetFlows()
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)



