import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.VRF_PassThroughTunnels,
    pytest.mark.test_05_InternetTraffic_HA_NonDefaultSeg
]
class Test05InternetTrafficHANonDefaultSeg(SystemVrfPassThroughTunnelTemp,TestCase):

    """
    VXOA-57559-
    author: Natasha
    Send Internet traffic from TGA to <redacted-ip> through non-default Seg
    Verify flow : Seg - src: Red dst: Default
                  Traffic Takes pass through tunnel
                  ecva is selected as Master
    """

    def before(self):
        self.step.genStep("Set seg. to Red for appliance ecva")

        # self.step.genStep("Add RED zone")
        # zone = {
        #     "1": {
        #         "name": "Red"
        #     }
        # }
        # postGmsRestSession(GmsRestURL.ZONES,zone)
        # time.sleep(20)

        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface"][0]], vrfs=["Red"], zones=["Default"])
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True,
                                           interfaces=[self.drive_data["apply_vrf_interface"][0]], vrfs=["Red"],
                                           zones=["Default"])

        self.step.genStep("Add DNAT rule")
        self.addIntersegment_DNAT(src_segment="Red", dst_segment="Default", dst_ip=(lab_credentials.get('ip_0385')))
        time.sleep(30)
        self.addIntersegment_DNAT(src_segment="Default", dst_segment="Red", dst_ip=self.tb_params['TGA1-ETH1'])
        time.sleep(30)
        self.step.genStep("Add FWZ rule")
        self.addSecurityPolicy_vrf(src_zone="Red", dst_zone=self.drive_data['all_zones'][0],
                                   src_segment="Red", dst_segment="Default", action="allow")
        time.sleep(30)
        self.addSecurityPolicy_vrf(src_zone=self.drive_data['all_zones'][0], dst_zone='Red',
                                   src_segment="Default", dst_segment="Red", action="allow")
        time.sleep(30)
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


    def test_05_InternetTraffic_HA_NonDefaultSeg(self):
        self.before()
        self.step.genStep("Fetch Seg Id for Red")
        dst_seg = "Default" + " (" + str(self.get_segment_id(segment="Default")) + ")"
        src_seg = "Red" + " (" + str(self.get_segment_id(segment="Red")) + ")"
        self.step.genStep("Reset flows before sending Traffic")
        self.resetFlows()
        tgs_name = [self.traffic_src1]
        self.step.genStep(("Send Traffic,ping from tga to " + lab_credentials.get('ip_0385')))
        self.tgs = createSpecificTgInfos(tgs_name, 'full')
        self.tga = self.tgs[0]
        self.tga['tgsess'].execute(("ping " + lab_credentials.get('ip_0385')))

        self.step.genStep("Expected flow")
        self.pt_name = "Passthrough_INET1_%s" % "Testol01"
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
        time.sleep(60)
        assert_true(self.verifyFlowDetail(src_ip=self.tb_params['TGA1-ETH1'], dst_ip=(lab_credentials.get('ip_0385')), sp=self.sp1, port='0', multiple_details=True, expected_flow_details=expected_flow_details))



    def tearDown(self):
        try:
            self.step.genStep("Abort Traffic")
            self.tga['tgsess'].execute("killall -9 ping")

            self.step.genStep("ReSet seg. to Default for appliance ecva")
            self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True,
                                               interfaces=[self.drive_data["apply_vrf_interface"][0]], vrfs=["Default"],
                                               zones=["Default"])
            self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True,
                                               interfaces=[self.drive_data["apply_vrf_interface"][0]], vrfs=["Default"],
                                               zones=["Default"])

            self.step.genStep("Delete DNAT rule")
            self.deleteIntersegment_DNAT(segment="Default")
            time.sleep(30)
            self.deleteIntersegment_DNAT(segment="Red")
            time.sleep(30)
            self.step.genStep("Reset FWZ rule")
            self.addSecurityPolicy_vrf(src_zone="Red", dst_zone=self.drive_data['all_zones'][0],
                                       src_segment="Red", dst_segment="Default", action="deny")
            time.sleep(30)
            self.addSecurityPolicy_vrf(src_zone=self.drive_data['all_zones'][0], dst_zone='Red',
                                       src_segment="Default", dst_segment="Red", action="deny")
            time.sleep(30)
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.resetFlows()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)