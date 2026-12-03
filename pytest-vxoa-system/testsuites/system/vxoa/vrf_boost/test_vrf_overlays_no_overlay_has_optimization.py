import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.systemtest_vxoa_vrf_overlay_boost,
    pytest.mark.vrf_overlays_boosts_mini,
    pytest.mark.test_vrf_overlays_no_overlay_has_opt
]
class TestVrfOverlaysNoOverlayHasOpt(SystemVxoaVrfBoostPerOverlayTemp, FlowsHelpers, TestCase):
    """
    VXOA-62375: VRF:Verify Optimization Map Creation with no Overlays and Verify Flows has Optimization
    author: ytan, lab_user
    """

    def init_sps(self):
        self.spa = "a"
        self.spb = "b"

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

        self.tgs = createSpecificTgInfos(["tga1", "tgb1"], params_match_rule='full')  # This name is from Components section
        self.tgs[0]['app_ip'] = self.tb_para['ecva-wan0']
        self.tgs[1]['app_ip'] = self.tb_para['ecvb-wan0']

    def before(self):
        pass

    def test_OverlaysNoOverlayHasOpt(self):
        for i in range(2):
            self.spsessions[i].execute("system eclicense boost enable")
            self.spsessions[i].execute("system eclicense boost bandwidth 2000000")

        self.create_Tunnel()

        time.sleep(20)

        for flow_type, flow_value in self.flow_test.items():
            self.send_Verify_Traffic(self.tgs[1], self.tgs[0], self.port, protocol=flow_type, opt=flow_value["opt"],
                                     route=flow_value["route"])

    def create_Tunnel(self):
        self.step.genStep("Create tunnel between appliances.")
        deleteTunnel(self.spsessions)
        self.tunnels = []
        for i, wanIP in enumerate([[self.tgs[0]["app_ip"],self.tgs[1]["app_ip"]]]):
            tunnel_a = "%s_to_%s_%s" % (self.sps[0]['name'], self.sps[1]['name'], i)
            tunnel_b = "%s_to_%s_%s" % (self.sps[1]['name'], self.sps[0]['name'], i)
            self.tunnels.append([tunnel_a, tunnel_b])
            self.spsessions[0].execute("interface tunnel %s create %s %s 32 auto udp" % (tunnel_a, wanIP[0], wanIP[1]))
            self.spsessions[0].execute("interface tunnel %s admin up" % tunnel_a)
            self.spsessions[1].execute("interface tunnel %s create %s %s 32 auto udp" % (tunnel_b, wanIP[1], wanIP[0]))
            self.spsessions[1].execute("interface tunnel %s admin up" % tunnel_b)

        self.step.genStep("Verify tunnel(s) is up.")
        for tunnel in self.tunnels:
            assert_true(self.tCli.verifyTunnelUp(self.spsessions[0], tunnel[0]))

    def tearDown_Case(self):
        deleteTunnel(self.spsessions)
