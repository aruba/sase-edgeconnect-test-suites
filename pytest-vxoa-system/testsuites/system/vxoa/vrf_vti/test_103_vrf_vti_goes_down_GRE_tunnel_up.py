import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_vti_temp import SystemVxoaVRFVTITemp


pytestmark = [
    pytest.mark.systemtest_vrf_vti,
    pytest.mark.vrf_vti_gre,
    pytest.mark.test_vrf_vti_gre_goes_down_gre_tunnel_up
]
class TestVRFVTIGoesDownGRETunnelUp(SystemVxoaVRFVTITemp, TestCase):
    """
    VXOA-59750:Testcase to check GRE tunnel up after vti goes down.VRF,VTI,GRE,BGP,Routing
    author: Nithya Veluswamy
    """

    def test_103_vrf_vti_goes_down_GRE_tunnel_up(self):

        self.step.genStep("############ Verify GRE Tunnel GRE_VR4 & VTI41 state before VTI41 Down ###########")

        self.verifyGRETunnelUp(self.spsessions[1], tunnel="GRE_VR4")

        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti41", ip_address=self.vti_ip_appliance[2])

        self.step.genStep("############ Flap VTI Interface & Check if GRE Tunnel does not go down #############")

        vti_interface = "vti41"

        self.spsessions[1].execute('conf t')

        self.spsessions[1].execute("interface %s shutdown" % vti_interface)

        time.sleep(5)

        self.verifyGRETunnelUp(self.spsessions[1], tunnel="GRE_VR4")

        self.step.genStep(" ######### Unshut VTI & Verify GRE_VR4 & VTI41 State########")

        self.spsessions[1].execute('conf t')

        self.spsessions[1].execute("no interface %s shutdown" % vti_interface)

        time.sleep(30)

        self.verifyGRETunnelUp(self.spsessions[1], tunnel="GRE_VR4")

        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti41", ip_address=self.vti_ip_appliance[2])

        self.step.genStep("######## Verify Traffic through VTI41 ###############")

        Red_id = self.get_segment_id(self.Non_Def_vrf_names[0])

        value = self.Non_Def_vrf_names[0] + ' (' + str(Red_id) + ')'

        self.step.genInfo("value %s" % (value))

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
            expected_flow_details, port='0', sp=self.sps[1], multiple_details=True),
            "Intra Segment Red LAN to Red WAN VTI Over SDWAN Traffic Failed after Interface Flap")



