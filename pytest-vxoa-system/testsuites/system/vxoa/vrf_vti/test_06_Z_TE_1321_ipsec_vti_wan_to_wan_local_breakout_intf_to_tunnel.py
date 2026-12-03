import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_vti_temp import SystemVxoaVRFVTITemp


pytestmark = [
    pytest.mark.systemtest_vrf_vti,
    pytest.mark.test_06_Z_TE_1321_ipsec_vti_wan_to_wan_local_breakout_intf_to_tunnel
]
class TestVRFVTIWANToWANBreakoutIntfToTunnel(SystemVxoaVRFVTITemp,TestCase):
    """
    VXOA-:Testcase for TE-1321 3rd Party IPSec to Local Breakout Hairpin wan to wan, traffic from wanem to tg/intf to tunnel.
	Features:VTI,IPSEC,Routing
    author: Jkumar
    steps:
    1.Create ipsec tunnel and VTI.
    2.Enable BGP on VTI and on VR.
    3.ping from WAN side intf and destination should be beyond the wan side ipsec tunnel.
    4.verify hairpin flows.
    """

    def test_06_Z_TE_1321_ipsec_vti_wan_to_wan_local_breakout_intf_to_tunnel(self):
        self.wanem_eth1 = self.tb_params["wanem-eth1"]
        self.wanem_name ='nveluswamy-wanem'
        # self.wanems = createWanemCliSession()
        self.flow_ips=[ self.wanem_eth1,self.tb_params["tga3-eth1"]]
        self.step.genStep("""############ Pinging tga3 ip from wanem via IPSEC 3rd party tunnel and verifying
                          Hairpin of traffic from wan to wan #########""")
        self.sendallTraffic(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1], src=self.wanem_name,
                            dst=self.traffic_src3 ,src_type='wanem',wanem_ip=self.wanem_eth1)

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
             'value': "Passthrough_MPLS1_Catchall",
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'LAN routing',
             'value': "HAIRPIN1",
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Ingress interface',
             'value': "wan0",
             }
        ]

        expected_flow_details_2 = [
            {'section': 'General',
             'sub_section': 'Stats',
             'flow_field': 'Source IP',
             'value': self.flow_ips[0]
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'LAN routing',
             'value': "HAIRPIN2",
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Ingress interface',
             'value': "wan0",
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Egress interface',
             'value': "wan3",
             }
        ]
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_ips[0], dst_ip=self.tb_params["tga3-eth1"], expected_flow_details=
            expected_flow_details, port='0', sp=self.sps[0], multiple_details=True))
        self.flow_count = 2
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_ips[0], dst_ip=self.tb_params["tga3-eth1"], expected_flow_details=
            expected_flow_details_1, port='0', sp=self.sps[0], multiple_details=True))

        self.flow_index = 1
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_ips[0], dst_ip=self.tb_params["tga3-eth1"], expected_flow_details=
            expected_flow_details_2, port='0', sp=self.sps[0], multiple_details=True))
        self.flow_count = 1
        self.flow_index = 0
        self.validate_ping_traffic()

    def tearDown(self):
        try:
            self.abortTraffic(only_source=True)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass




