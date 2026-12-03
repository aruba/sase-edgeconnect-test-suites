import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.VRF_PassThroughTunnels,
    pytest.mark.test_02_nonInternetTraffic_HA_DefaultToNonDefaultSeg
]
class Test02nonInternetTrafficHADefaultToNonDefaultSeg(SystemVrfPassThroughTunnelTemp,TestCase):
    """
    VXOA-57556-
    author: Natasha
    Send Non-Internet traffic from TGA to TGB through non-default Seg
    Verify flow : Seg - non-Default (Src-Default Dst-Red)
                  Traffic Takes overlay
                  ecva is selected as Master
    Note: Run test_00_aa_vrf_passthrough_usecases_setup before running this TC indiviually
          for initial setup.
    """
    def before(self):
        self.step.genStep("Update appliance (ecvc) segment to Red")
        self.update_deployment_profile_vrf(self.sp3, only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface"][0]], vrfs=["Red"], zones=["Default"])

        self.step.genStep("Add DNAT rule")
        self.addIntersegment_DNAT(src_segment="Default", dst_segment="Red", dst_ip=self.tb_params['TGC1-ETH1'])
        time.sleep(30)
        self.addIntersegment_DNAT(src_segment="Red", dst_segment="Default", dst_ip=self.tb_params['TGA1-ETH1'])
        time.sleep(30)
        self.step.genStep("Add FWZ rule")
        self.addSecurityPolicy_vrf(src_zone=self.drive_data['all_zones'][0], dst_zone=self.drive_data['all_zones'][0],
                                   src_segment="Default", dst_segment="Red", action="allow")
        time.sleep(30)
        self.addSecurityPolicy_vrf(src_zone=self.drive_data['all_zones'][0], dst_zone=self.drive_data['all_zones'][0],
                                   src_segment="Red", dst_segment="Default", action="allow")
        time.sleep(30)



    def test_02_nonInternetTraffic_HA_DefaultToNonDefaultSeg(self):
        self.before()
        self.step.genStep("Fetch seg ID for Red and Default")
        src_seg = "Default" + " (" + str(self.get_segment_id(segment="Default")) + ")"
        dst_seg = "Red" + " (" + str(self.get_segment_id(segment="Red")) + ")"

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
        assert_true(
            self.verifyFlowDetail(src_ip=self.tb_params['TGA1-ETH1'], dst_ip=self.tb_params['TGC1-ETH1'], sp=self.sp1,
                                  port='0', multiple_details=True, expected_flow_details=expected_flow_details))


    def tearDown(self):
        try:
            self.step.genStep("abort traffic flows")
            self.abortTraffic()

            self.step.genStep("Update appliance (ecvb) segment to Default")
            self.update_deployment_profile_vrf(self.sp3, only_vrf_update=True,
                                               interfaces=[self.drive_data["apply_vrf_interface"][0]], vrfs=["Default"],
                                               zones=["Default"])

            self.step.genStep("Reset DNAT rule")
            self.deleteIntersegment_DNAT(segment="Default")
            time.sleep(30)
            self.deleteIntersegment_DNAT(segment="Red")
            time.sleep(30)
            self.step.genStep("Reset FWZ rule")
            self.addSecurityPolicy_vrf(src_zone=self.drive_data['all_zones'][0],
                                       dst_zone=self.drive_data['all_zones'][0],
                                       src_segment="Red", dst_segment="Default", action="deny")
            time.sleep(30)
            self.addSecurityPolicy_vrf(src_zone=self.drive_data['all_zones'][0],
                                       dst_zone=self.drive_data['all_zones'][0],
                                       src_segment="Default", dst_segment="Red", action="deny")
            time.sleep(30)

            self.step.genInfo("Restore settings as part of Tear down process.")
            self.abortTraffic()
            self.resetFlows()
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
