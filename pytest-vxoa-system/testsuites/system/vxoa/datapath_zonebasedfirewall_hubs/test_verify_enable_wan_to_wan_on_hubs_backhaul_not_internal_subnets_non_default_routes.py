import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_zbf_hubs,
    pytest.mark.test_verify_enable_wan_to_wan_on_hubs_backhaul_not_internal_subnets_non_default_routes,
    pytest.mark.skip()
]
class TestVerifyEnableWanToWanOnHubsBackhaulNotInternalSubnetsNonDefaultRoutes(SystemVxoaFWZHubsTemp, TestCase):
    """
    Hub-fwz-23: Create and apply a Breakout Policy order to Backhaul internet traffic for the spokes and Breakout locally on the Hub appliance.
    Enable WAN To WAN Routing. Send tcp traffic from Src TG to Dst TG not in the "Internal Subnets" list.
    Enable "Consider Non-Default routes as internal subnets. Verify traffic is sent as per the firewall policies. Default is Deny.
    Verify subnets are advertised on all 3 appliances and  tcp flow is hairpinned on Hub appliance and the flow is successful from the source spoke appliance and hub appliance.
    author: ytan
    """
    def init(self):
        self.apply_overlays = {self.drive_data['overlays'][0]: ['a', 'b', 'c']}
        self.wanemsession = createWanemCliSession(1)
        self.tg_client = self.tgs_info[0]
        self.tg_server = self.tgs_info[2]
        self.tg_server["tgsess"] = self.wanemsession
        self.traffic_type = "tcp"
        self.dest_ip = self.tb_para["wanem-mpls-eth2"]
        self.ips = [self.tb_para["tga1-eth1"], self.tb_para["wanem-mpls-eth2"]]
        self.sps_flow = self.sps[1]
        self.tx_tunnel = self.drive_data['overlays'][0]
        self.rx_tunnel = self.drive_data['overlays'][0]
        self.sec = {}
        self.wan_routing = ""
        self.lan_routing = ""

    def test_verify_enable_wan_to_wan_on_hubs_backhaul_not_internal_subnets_non_default_routes(self):
        self.systemFWZHubsTemp()

    def before(self):
        json_data = {"prefix":{("0.0.0.0/0"):{"nhop":{("0.0.0.0"):{"interface":{"default":{"dir":"ANY","metric":50,"comment":""}}}}}
                               }}
        self.step.genInfo(str(json_data))
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])
        subnets_data = {"ipv4": [(lab_credentials.get('ip_2905') + "/12"), (lab_credentials.get('ip_3021') + "/16"), (lab_credentials.get('ip_2851') + "/16")], "ipv6": [], "nonDefaultRoutes": True}
        self.configureInternalSubnets(subnets=subnets_data)
        self.spsessions[1].execute("system int-hairpin enable")
        self.applyOverlays()
        self.configureSec(sps=self.sps[0])
        self.configureSec(sps=self.sps[2])
        assert_true(self.verifyInternalSubnetsOnAppliance())

        self.step.genInfo("Set value for disallow flow with Security Policy")
        self.tx_tunnel = ""
        self.rx_tunnel = "to_%s_%s" % (self.hostname_spa, self.drive_data['overlays'][0])
        self.sec = {"Action": "Deny"}
        self.wan_routing = "None"
        self.lan_routing = "HAIRPIN1"
        self.sps_flow = self.sps[1]

    def after(self):
        self.wanemsession.execute("ip route add %s/32 via %s dev eth2" % (self.tb_para["tga1-eth1"], self.tb_para["vxb-wan1-ip"]))
        self.step.genInfo("Set value for allow flow with Security Policy")
        self.tx_tunnel = "to_%s_%s" % (self.hostname_spa, self.drive_data['overlays'][0])
        self.rx_tunnel = self.tx_tunnel
        self.sec = {"Action": "Allow", "Map Name": "0_2"}
        self.wan_routing = self.tx_tunnel
        self.lan_routing = "HAIRPIN1"
        self.configureSec(sps=self.sps[1], data_list=["2_0", "0_2"])
        self.sps_flow = self.sps[1]

    def verifyOthers(self):
        self.tx_tunnel = "Passthrough_Internet_%s" % self.drive_data['overlays'][0]
        self.rx_tunnel = self.tx_tunnel
        self.wan_routing = self.tx_tunnel
        self.lan_routing = "HAIRPIN2"
        self.verifyTraffic()

    def tearDown_Case(self):
        try:
            subnets_data = {"ipv4": [(lab_credentials.get('ip_2905') + "/12"), (lab_credentials.get('ip_3021') + "/16"), (lab_credentials.get('ip_2851') + "/16"), (lab_credentials.get('ip_0449') + "/8")], "ipv6": [],"nonDefaultRoutes": False}
            self.configureInternalSubnets(subnets=subnets_data)
            self.wanemsession.execute("ip route del %s/32 via %s dev eth2" % (self.tb_para["tga1-eth1"], self.tb_para["vxb-wan1-ip"]))
            for i in range(3):
                self.restoreSec(sps=self.sps[i])
            if len(self.apply_overlays) > 0:
                self.gmsrest.removeApplyOverlay()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)





