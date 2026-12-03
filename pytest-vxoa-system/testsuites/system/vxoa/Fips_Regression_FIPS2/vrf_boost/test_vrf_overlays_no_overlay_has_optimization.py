import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.FIPS_Regression_VRF_FIPS2,
    pytest.mark.fips_vrf_boost,
    pytest.mark.test_vrf_overlays_no_overlay_has_opt_fips2
]
class TestVrfOverlaysNoOverlayHasOptFIPS2(FipsSystemVxoaVrfBoostPerOverlayTemp, FlowsHelpers, TestCase):
    """
    vxoa-3957:Verify Optimization Map Creation with no Overlays and Verify Flows has Optimization
    author: ytan
    """

    def init_sps(self):
        self.spa = "fips2a-ec-xs"
        self.spb = "fips2b-ec-xl"

    def init(self):
        tcp_opt = {}
        tcp_opt['Map Name'] = 'map1'
        tcp_opt['Priority in Map'] = 'default'
        tcp_opt['Network Memory'] = 'Balanced'
        tcp_opt['TCP Acceleration Status'] = 'Yes'
        tcp_opt['Payload Compression'] = 'Yes'

        tcp_route = {}
        tcp_route['Map Name'] = 'map1'
        tcp_route['Priority in Map'] = 'default'

        udp_opt = {}
        udp_opt['Map Name'] = 'map1'
        udp_opt['Priority in Map'] = 'default'
        udp_opt['Network Memory'] = 'Balanced'
        udp_opt['Payload Compression'] = 'Yes'

        ping_opt = {}
        ping_opt['Map Name'] = 'map1'
        ping_opt['Priority in Map'] = 'default'
        ping_opt['Network Memory'] = 'Balanced'
        ping_opt['Payload Compression'] = 'Yes'

        self.flow_test = {"tcp": {"opt": tcp_opt, "route": tcp_route},
                          "udp": {"opt": udp_opt, "route":{}},
                          "ping": {"opt": ping_opt, "route":{}}
                          }

        self.tgs = createSpecificTgInfos(["tga", "tgb"], params_match_rule='full')  # This name is from Components section
        # self.tgs[0]['app_ip'] = self.tb_para['ecva-wan0']
        # self.tgs[1]['app_ip'] = self.tb_para['ecvb-wan0']
        self.tgs[0]['app_ip'] = (lab_credentials.get('ip_0606'))
        self.tgs[1]['app_ip'] = (lab_credentials.get('ip_0605'))
        self.configureBoostLicenseUnderDeployment(boost=200000)
        time.sleep(60)
        self.del_auto_opt_route_policies(self.sps[0])
        self.create_auto_opt_route_policies(self.sps[0])
        self.create_auto_opt_route_policies(self.sps[1])
        self.skip_errors = True

    def before(self):
        pass

    def test_OverlaysNoOverlayHasOptFIPS2(self):

        self.create_Tunnel()

        for flow_type, flow_value in self.flow_test.items():
            self.send_Verify_Traffic(self.tgs[1], self.tgs[0], self.port, protocol=flow_type, opt=flow_value["opt"],
                                     route=flow_value["route"])

    def create_Tunnel(self):
        self.step.genStep("Create tunnel between appliances.")
        deleteTunnel(self.sspsessions)
        self.tunnels = []
        for i, wanIP in enumerate([[self.tgs[0]["app_ip"],self.tgs[1]["app_ip"]]]):
            tunnel_a = "%s_to_%s_%s" % (self.sps[0]['name'], self.sps[1]['name'], i)
            tunnel_b = "%s_to_%s_%s" % (self.sps[1]['name'], self.sps[0]['name'], i)
            self.tunnels.append([tunnel_a, tunnel_b])
            self.sspsessions[0].execute("interface tunnel %s create %s %s 32 auto udp" % (tunnel_a, wanIP[0], wanIP[1]))
            self.sspsessions[0].execute("interface tunnel %s admin up" % tunnel_a)
            self.sspsessions[1].execute("interface tunnel %s create %s %s 32 auto udp" % (tunnel_b, wanIP[1], wanIP[0]))
            self.sspsessions[1].execute("interface tunnel %s admin up" % tunnel_b)

        self.step.genStep("Verify tunnel(s) is up.")
        for tunnel in self.tunnels:
            assert_true(self.tCli.verifyTunnelUp(self.sspsessions[0], tunnel[0]))

    def tearDown_Case(self):
        deleteTunnel(self.sspsessions)
