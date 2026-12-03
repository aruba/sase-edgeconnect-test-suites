import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.VRF_PassThroughTunnels,
    pytest.mark.test_06_nonInternetTraffic_HA_DefaultSeg_ChangeMaster
]
class Test06nonInternetTrafficHADefaultSegChangeMaster(SystemVrfPassThroughTunnelTemp,TestCase):
    """
    VXOA-57560-
    author: Natasha
    Change master from ecva to ecvb
    Send Non-Internet traffic from TGA to TGB through default Seg
    Verify flow : Seg - src: Default dst: Default
                  Traffic Takes overlay tunnel
                  ecvc is selected as Master
    Note: Run test_00_aa_vrf_passthrough_usecases_setup before running this TC indiviually
          for initial setup.

    """
    def before(self):
        self.step.genStep('Configure VRRP on appliance with spb as master.')
        vrrp_cmds_spa = [("interface lan0 vrrp 50 ip " + lab_credentials.get('ip_0700')),
                       "interface lan0 vrrp 50 admin up",
                       "interface lan0 vrrp 50 priority 118"]
        for cmd in vrrp_cmds_spa:
            self.spsessions[0].execute(cmd)
        vrrp_cmds_spb = [("interface lan0 vrrp 50 ip " + lab_credentials.get('ip_0700')),
                         "interface lan0 vrrp 50 admin up",
                         "interface lan0 vrrp 50 priority 128"]
        for cmd in vrrp_cmds_spb:
            self.spsessions[1].execute(cmd)



    def test_06_nonInternetTraffic_HA_DefaultSeg_ChangeMaster(self):
        self.before()
        self.step.genStep("Reset flows before sending Traffic")
        self.resetFlows()
        self.step.genStep("Send Traffic,ping from tga to tgb")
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
             }
        ]
        self.step.genStep("Verifying flows")
        time.sleep(3)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp3, port='0', multiple_details=True, expected_flow_details=expected_flow_details))

    def tearDown(self):
        try:
            self.step.genStep("Abort Traffic")
            self.abortTraffic()

            self.step.genStep('Configure VRRP on appliance with spa as master.')
            vrrp_cmds_spa = [("interface lan0 vrrp 50 ip " + lab_credentials.get('ip_0700')),
                             "interface lan0 vrrp 50 admin up",
                             "interface lan0 vrrp 50 priority 118"]
            for cmd in vrrp_cmds_spa:
                self.spsessions[0].execute(cmd)
            vrrp_cmds_spb = [("interface lan0 vrrp 50 ip " + lab_credentials.get('ip_0700')),
                             "interface lan0 vrrp 50 admin up",
                             "interface lan0 vrrp 50 priority 128"]
            for cmd in vrrp_cmds_spb:
                self.spsessions[1].execute(cmd)

            self.step.genInfo("Restore settings as part of Tear down process.")
            self.resetFlows()
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
