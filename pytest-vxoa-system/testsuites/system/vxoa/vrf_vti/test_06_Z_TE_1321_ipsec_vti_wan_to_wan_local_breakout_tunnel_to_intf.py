import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_vti_temp import SystemVxoaVRFVTITemp


pytestmark = [
    pytest.mark.systemtest_vrf_vti,
    pytest.mark.test_06_Z_TE_1321_ipsec_vti_wan_to_wan_local_breakout
]
class TestVRFVTIWANToWANBreakout(SystemVxoaVRFVTITemp,TestCase):
    """
    VXOA-:Testcase for TE-1321 3rd Party IPSec to Local Breakout Hairpin wan to wan, traffic from VR intf as src.
	Features:VTI,IPSEC,,Routing
    author: Jkumar
    steps:
    1.Create ipsec tunnel and VTI.
    2.Enable BGP on VTI and on VR.
    3.ping from WAN side ipsec tunnel and destination should be beyond the wan side intf.
    4.verify hairpin flows.
    """

    def test_06_Z_TE_1321_ipsec_vti_wan_to_wan_local_breakout(self):
        self.wanem_eth1 = self.tb_params["wanem-eth1"]

        self.step.genStep("""############ Pinging wanem ip from VR3 via IPSEC 3rd party tunnel and verifying
                          Hairpin of traffic from wan to wan #########""")

        cmd_list =["ping " + self.wanem_eth1 + " source " + self.vti_ip_vr[1] + " repeat 100"]

        self.step.genStep("Exec on VR3 %s" % cmd_list)

        self.configVR(self.vrs[2]['vr_sess'], cmd_list)

        time.sleep(10)

        expected_flow_details= [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Overlay',
             'value': "Catchall",
             }]

        expected_flow_details_1 = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Rx Action',
             'value': "IPSEC_VR3",
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'LAN routing',
             'value': "HAIRPIN1",
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Ingress interface',
             'value': "wan3",
             }
        ]

        expected_flow_details_2 = [
            {'section': 'General',
             'sub_section': 'Stats',
             'flow_field': 'Source IP',
             'value': self.vti_ip_vr[1]
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'LAN routing',
             'value': "HAIRPIN2",
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Ingress interface',
             'value': "wan3",
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Egress interface',
             'value': "wan0",
             }
        ]
        assert_true(
            self.verifyFlowDetail(src_ip=self.vti_ip_vr[1], dst_ip=self.wanem_eth1, expected_flow_details=
            expected_flow_details, port='0', sp=self.sps[0], multiple_details=True,ended_flow=True))
        self.flow_count = 2
        assert_true(
            self.verifyFlowDetail(src_ip=self.vti_ip_vr[1], dst_ip=self.wanem_eth1, expected_flow_details=
            expected_flow_details_1, port='0', sp=self.sps[0], multiple_details=True,ended_flow=True))

        self.flow_index = 1
        assert_true(
            self.verifyFlowDetail(src_ip=self.vti_ip_vr[1], dst_ip=self.wanem_eth1, expected_flow_details=
            expected_flow_details_2, port='0', sp=self.sps[0], multiple_details=True,ended_flow=True))
        self.flow_count = 1
        self.flow_index = 0







