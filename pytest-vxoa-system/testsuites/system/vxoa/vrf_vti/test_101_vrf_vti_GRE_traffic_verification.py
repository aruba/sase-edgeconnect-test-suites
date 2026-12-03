import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_vti_temp import SystemVxoaVRFVTITemp


pytestmark = [
    pytest.mark.systemtest_vrf_vti,
    pytest.mark.vrf_vti_gre,
    pytest.mark.test_vrf_vti_gre_traffic_verification
]
class TestVRFVTIGRETrafficVerification(SystemVxoaVRFVTITemp,TestCase):
    """
    VXOA-59748: Testcase for vrf vti GRE traffic verification.VRF,VTI,GRE,BGP,Routing
    author: Nithya Veluswamy
    """

    def test_101_vrf_vti_gre_traffic_verification(self):
        
        self.step.genStep("########## Change Lan0 VRF on ECVB from Default to Red ############")

        self.update_deployment_profile_vrf(sp=self.sps[1], only_vrf_update=True, interfaces=["lan0"], vrfs=[self.Non_Def_vrf_names[0]])

        self.dst_sess2.execute("killall -9 ping")

        self.spsessions[0].execute("active-flows reset-all")
        self.spsessions[1].execute("active-flows reset-all")

        time.sleep(20)

        self.step.genStep("########## Verify Traffic from Red LAN Segment TG to Red LAN VTI TG same appliance #########")
        
        self.sendallTraffic(src=self.traffic_dst2, dst=self.traffic_dst1,ping=True, src_type='tg', dst_type='tg')

        Red_id = self.get_segment_id(self.Non_Def_vrf_names[0])

        value = self.Non_Def_vrf_names[0] + ' (' + str(Red_id)+ ')'

        self.step.genStep("value %s" % (value))

        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': value
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': value
             },
            {'section' : 'General',
             'sub_section' : 'Route',
             'flow_field':'LAN Rx Action',
             'value': "GRE_VR4",
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'LAN Tx Action',
             'value': "GRE_VR4",
             }
        ]


        assert_true(
            self.verifyFlowDetail(src_ip=self.tg_ip[4], dst_ip=self.tg_ip[3], expected_flow_details=
            expected_flow_details, sp=self.sps[1],port='0',multiple_details=True),"Intra Segment Red LAN to Red VTI Same appliance Traffic Failed")

        self.dst_sess2.execute("killall -9 ping")

        self.spsessions[0].execute("active-flows reset-all")
        self.spsessions[1].execute("active-flows reset-all")

        self.step.genStep("######## Verify Traffic From Red LAN VTI to Red WAN VTI TG over SDWAN ########")

        self.sendallTraffic(src=self.traffic_dst2, dst=self.traffic_src2, ping=True, src_type='tg', dst_type='tg')

        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': value
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': value
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Overlay',
             'value': "Catchall",
             }
        ]

        assert_true(
            self.verifyFlowDetail(src_ip=self.tg_ip[4], dst_ip=self.tg_ip[1], expected_flow_details=
            expected_flow_details, port='0',sp=self.sps[1], multiple_details=True), "Intra Segment Red LAN to Red WAN VTI Over SDWAN Traffic Failed")

        self.step.genStep("########## Change Lan0 VRF on ECVA from Default to Blue ##########")

        self.update_deployment_profile_vrf(sp=self.sps[0], only_vrf_update=True, interfaces=["lan0"],
                                           vrfs=[self.Non_Def_vrf_names[1]])

        self.dst_sess3.execute("killall -9 ping")

        self.spsessions[0].execute("active-flows reset-all")
        self.spsessions[1].execute("active-flows reset-all")

        time.sleep(20)

        self.step.genStep("######### Verify Traffic from Blue LAN VTI to Blue LAN Segment Over SDWAN ##########")

        self.sendallTraffic(src=self.traffic_dst3, dst=self.traffic_src1, ping=True, src_type='tg', dst_type='tg')

        Blue_id = self.get_segment_id(self.Non_Def_vrf_names[1])

        value = self.Non_Def_vrf_names[1] + ' (' + str(Blue_id) + ')'

        self.step.genStep("value %s" % (value))

        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': value
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': value
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Overlay',
             'value': "Catchall",
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': "to_nveluswamy-ecvb_Catchall",
             }
        ]

        assert_true(
            self.verifyFlowDetail(src_ip=self.tg_ip[5], dst_ip=self.tg_ip[0], expected_flow_details=
            expected_flow_details,port='0', sp=self.sps[0], multiple_details=True), "Intra Segment Blue LAN VTI to Blue WAN VTI Over SDWAN Traffic Failed")

        self.step.genStep("########## Change Lan0 VRF on ECVA from Blue to Default ##########")

        #Change ECVA Lan0 Segment to Default

        self.update_deployment_profile_vrf(sp=self.sps[1], only_vrf_update=True, interfaces=["lan0"], vrfs=["Default"])

        self.dst_sess1.execute("killall -9 ping")

        self.spsessions[0].execute("active-flows reset-all")
        self.spsessions[1].execute("active-flows reset-all")

        time.sleep(20)

        self.step.genStep("########## Default LAN VTI to Default LAN Segment OverSDWAN #########")
        
        #Default LAN VTI to Default LAN Segment OverSDWAN

        self.sendallTraffic(src=self.traffic_dst1, dst=self.traffic_src3, ping=True, src_type='tg', dst_type='tg')

        Def_id = self.get_segment_id("Default")

        value = "Default" + ' (' + str(Def_id) + ')'

        self.step.genStep("value %s" % (value))

        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': value
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': value
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Overlay',
             'value': "Catchall",
             }
        ]

        assert_true(
            self.verifyFlowDetail(src_ip=self.tg_ip[3], dst_ip=self.tg_ip[2], expected_flow_details=
            expected_flow_details, port='0',sp=self.sps[1], multiple_details=True), "Intra Segment Default LAN VTI to Default LAN Over SDWAN")

        # # TE-1322 BGP flipping after adding new segment.

        self.add_segments(segments=["White"])
        self.step.genStep("try:1->wait for 90 secs and check BGP status wan and lan side")
        assert_true(self.ValidateBGPStatus(Nbr_IP=self.vti_ip_vr[1], appliance=self.spsessions[0], vrf_name='Default',
                                           exp_state='Established'))
        assert_true(self.ValidateBGPStatus(Nbr_IP=self.vti_ip_vr[0], appliance=self.spsessions[0],
                                           vrf_name=self.Non_Def_vrf_names[0],
                                           exp_state='Established'))
        assert_true(self.ValidateBGPStatus(Nbr_IP=self.vti_ip_vr[2], appliance=self.spsessions[1],
                                           vrf_name=self.Non_Def_vrf_names[0],
                                           exp_state='Established'))

        self.step.genStep("try:2->wait for 90 secs and check BGP status on wan and lan side")
        time.sleep(90)
        assert_true(self.ValidateBGPStatus(Nbr_IP=self.vti_ip_vr[1], appliance=self.spsessions[0], vrf_name='Default',
                                           exp_state='Established'))
        assert_true(self.ValidateBGPStatus(Nbr_IP=self.vti_ip_vr[0], appliance=self.spsessions[0],
                                           vrf_name=self.Non_Def_vrf_names[0],
                                           exp_state='Established'))
        assert_true(self.ValidateBGPStatus(Nbr_IP=self.vti_ip_vr[2], appliance=self.spsessions[1],
                                           vrf_name=self.Non_Def_vrf_names[0],
                                           exp_state='Established'))

    def add_segments(self, segments=None):
        for seg in segments:
            segment_data = {"name": seg}
            self.step.genInfo("Adding segment %s" % seg)
            postGmsRestSession(GmsRestURL.VRF_SEGMENTS, segment_data)
            self.step.genInfo("Waiting for VRF settings to get pushed to all appliances")
            time.sleep(90)  # waiting for vrf setting to get push to all appliances from orchestrator
        self.step.genInfo("All VRF segments added")