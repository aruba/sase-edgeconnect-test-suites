import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.VRF_PassThroughTunnels,
    pytest.mark.test_10_nonInternetTraffic_PassthroughNoEncap_DefaultSeg
]
class Test10nonInternetTrafficPassthroughNoEncapDefaultSeg(SystemVrfPassThroughTunnelTemp,TestCase):
    """
    VXOA-57564-
    author: Natasha
    configured pass thru Tunnle in no-encap mode, create Route policy to use no-encap PT tunnel
    Send Non-Internet traffic from TGA to TGB through
    Verify flow : Seg - Default
    Traffic Takes pass through no encap
    """
    def before(self):
        self.gmsrest.removeApplyOverlay()
        self.appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.nepks = ''
        for appliance in self.appliances:
            if 'ecva' in appliance['hostName']:
                self.nepks = appliance['id']
        output = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_PASSTHROUGH_TUNNELS % self.nepks)
        count = len(list(output.keys()))
        self.tunnel = "ptTunnelUi_"+str(count)
        self.createPtTunnel(source=self.tb_params["ECVA-WAN0"])

    def test_10_nonInternetTraffic_PassthroughNoEncap_DefaultSeg(self):
        self.before()
        self.addpolicyroute(passthrough_tunnel="Passthrough_MPLS1_wan0_"+self.tunnel.split('_')[-1])

        self.step.genStep("Re-set flows before sending Traffic")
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
             'flow_field': 'Tx Action',
             'value': 'Passthrough_MPLS1_wan0_'+self.tunnel.split('_')[-1]
             }
        ]
        self.step.genStep("Verifying flows")
        time.sleep(60)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port='0', multiple_details=True, expected_flow_details=expected_flow_details))


    def tearDown(self):
        try:
            self.step.genStep("Abort Traffic")
            self.abortTraffic()

            self.deletePassthroughTunnel(self.tunnel)
            self.spsessions[0].execute("no route-map map1 10")

            self.step.genInfo("Restore settings as part of Tear down process.")
            self.resetFlows()
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


