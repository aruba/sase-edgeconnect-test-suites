import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_vti_temp import SystemVxoaVRFVTITemp


pytestmark = [
    pytest.mark.systemtest_vrf_vti,
    pytest.mark.vrf_vti_gre,
    pytest.mark.test_vrf_vti_gre_delete_VTI
]
class TestVRFVTIGREDeleteVTI(SystemVxoaVRFVTITemp,TestCase):
    """
    VXOA-59752:Testcase to check vrf vti GRE configuration after Delete VTI.VRF,VTI,GRE,BGP,Routing
    author: Nithya Veluswamy
    """

    def test_105_vrf_vti_gre_delete_vti(self):

        #Delete VTI Interface

        self.step.genStep("###############Deleting VTI61 IP  #######")

        self.deleteVTIInterfaceCLI(self.spsessions[1],"vti61")

        time.sleep(10)

        self.step.genStep("############## Verify if VTI41 is UP #########")

        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel="GRE_VR4")

        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti41", ip_address=self.vti_ip_appliance[2])

        self.step.genStep(" ######### Verify Traffic on VTI41 ############")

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