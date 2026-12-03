import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.VRF_PassThroughTunnels,
    pytest.mark.test_08_nonInternetTraffic_HA_NonDefaultSeg_ChangeMaster
]
class Test08nonInternetTrafficHANonDefaultSegChangeMaster(SystemVrfPassThroughTunnelTemp,TestCase):
    """
    VXOA-57562-
    author: Natasha
    Change master from ecva to ecvb
    Send Non-Internet traffic from TGA to TGB through non-defaultSeg
    Verify flow : Seg - src: Red dst: Red
                  Traffic Takes overlay tunnel
                  ecvb is selected as Master
    Note: Run test_00_aa_vrf_passthrough_usecases_setup before running this TC indiviually
          for initial setup.
    """
    def before(self):
        self.step.genStep("Change seg to Red for ecva,ecvb and ecvc ")
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True,
                                           interfaces=[self.drive_data["apply_vrf_interface"][0]], vrfs=["Red"],
                                           zones=["Default"])
        self.update_deployment_profile_vrf(self.sp3, only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface"][0]], vrfs=["Red"], zones=["Default"])
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface"][0]], vrfs=["Red"], zones=["Default"])

        self.step.genStep('Configure VRRP on appliance with spb as master.')
        vrrp_cmds_spa = [("interface lan0 vrrp 50 ip " + lab_credentials.get('ip_0700')),
                       "interface lan0 vrrp 50 admin up",
                       "interface lan0 vrrp 50 priority 118"]
        for cmd in vrrp_cmds_spa:
            self.spsessions[0].execute(cmd)
        vrrp_cmds_spb = [("interface lan0 vrrp 50 ip " + lab_credentials.get('ip_0700')),
                         "interface lan0 vrrp 50 admin up",
                         "interface lan0 vrrp 50 priority 128"
                         ]
        for cmd in vrrp_cmds_spb:
            self.spsessions[1].execute(cmd)

    def test_08_nonInternetTraffic_HA_NonDefaultSeg_ChangeMaster(self):
        self.before()
        self.step.genStep("Fetch Seg Id for Red")
        src_seg = dst_seg ="Red" + " (" + str(self.get_segment_id(segment="Red")) + ")"
        self.step.genStep("Reset flows before sending Traffic")
        self.resetFlows()
        self.step.genStep("Send Traffic,ssh from tga to tgb")
        self.sendallTraffic(src_ip=self.tb_params['TGA1-ETH1'], dst_ip=self.tb_params['TGC1-ETH1'],
                            src=self.traffic_src1, dst=self.traffic_dst1, ping=True, tcp_ports=[], udp_ports=[])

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
             }
        ]
        self.step.genStep("Verifying flows")
        time.sleep(10)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp3, port='0', multiple_details=True, expected_flow_details=expected_flow_details))

    def tearDown(self):
        try:
            self.step.genStep("Abort Traffic")
            self.abortTraffic()
            self.step.genStep("Reset seg to Default for ecvb and ecvc ,ecva")
            self.update_deployment_profile_vrf(self.sp3, only_vrf_update=True,
                                               interfaces=[self.drive_data["apply_vrf_interface"][0]], vrfs=["Default"],
                                               zones=["Default"])
            self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True,
                                               interfaces=[self.drive_data["apply_vrf_interface"][0]], vrfs=["Default"],
                                               zones=["Default"])
            self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True,
                                               interfaces=[self.drive_data["apply_vrf_interface"][0]], vrfs=["Default"],
                                               zones=["Default"])
            time.sleep(30)

            self.step.genStep('Configure VRRP on appliance with spa as master.')
            vrrp_cmds_spa = [("interface lan0 vrrp 50 ip " + lab_credentials.get('ip_0700')),
                             "interface lan0 vrrp 50 admin up",
                             "interface lan0 vrrp 50 priority 128"]
            for cmd in vrrp_cmds_spa:
                self.spsessions[0].execute(cmd)
            vrrp_cmds_spb = [("interface lan0 vrrp 50 ip " + lab_credentials.get('ip_0700')),
                             "interface lan0 vrrp 50 admin up",
                             "interface lan0 vrrp 50 priority 118"
                             ]
            for cmd in vrrp_cmds_spb:
                self.spsessions[1].execute(cmd)

            self.step.genInfo("Restore settings as part of Tear down process.")
            self.resetFlows()
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
