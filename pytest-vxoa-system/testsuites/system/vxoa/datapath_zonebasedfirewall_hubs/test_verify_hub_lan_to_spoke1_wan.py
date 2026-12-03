import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_zbf_hubs,
    pytest.mark.test_verify_hub_lan_to_spoke1_wan
]
class TestVerifyHubLanToSpoke1Wan(SystemVxoaFWZHubsTemp, TestCase):
    """
    Hub-fwz-4: Send BIO traffic from Hub LAN to Speak1 WAN wan1
    author: ytan
    """
    def init(self):
        self.apply_overlays = {self.drive_data['overlays'][0]: ['a', 'b', 'c']}
        self.tg_client = self.tgs_info[1]
        self.dest_ip = self.tb_para["wanem-mpls-eth1"]
        self.ips = [self.tb_para["tgb1-eth1"], self.tb_para["wanem-mpls-eth1"]]
        self.sps_flow = self.sps[0]
        self.tx_tunnel = self.drive_data['overlays'][0]
        self.rx_tunnel = self.drive_data['overlays'][0]
        self.sec = {}
        self.wan_routing = ""
        self.lan_routing = ""
        self.traffic_type = "ping"  # ping/tcp
        self.wanemsession = createWanemCliSession(1)

    def test_verify_hub_lan_to_spoke1_wan(self):
        self.systemFWZHubsTemp()

    def before(self):
        json_data = {"prefix":{("0.0.0.0/0"):{"nhop":{("0.0.0.0"):{"interface":{"default":{"dir":"ANY","metric":50,"comment":""}}}}}}}
        self.step.genInfo(str(json_data))
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])
        json_data = {"prefix": {(lab_credentials.get('ip_1193') + "/32"): {
            "nhop": {(lab_credentials.get('ip_1193')): {"interface": {"default": {"dir": "wan1", "metric": 30, "comment": ""}}}}}}}
        self.step.genInfo(str(json_data))
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[0])
        self.spsessions[1].execute("system int-hairpin enable")
        self.applyOverlays()
        self.configureSec(sps=self.sps[1])
        self.restoreSec(sps=self.sps[0])

        self.step.genInfo("Set value for disallow flow with Security Policy")
        self.tx_tunnel = ""
        self.rx_tunnel = self.drive_data['overlays'][0]
        self.sec = {"Action": "Deny"}
        self.wan_routing = "None"
        self.lan_routing = "HAIRPIN1"

    def after(self):
        self.step.genInfo("Set value for allow flow with Security Policy")
        self.tx_tunnel = self.drive_data['overlays'][0]
        self.rx_tunnel = self.drive_data['overlays'][0]
        self.sec = {"Action": "Allow", "Map Name": "0_2", "Priority in Map": "10"}
        self.wan_routing = "to_%s_%s" % (self.hostname_spb, self.drive_data['overlays'][0])
        self.lan_routing = "HAIRPIN1"
        self.configureSec(sps=self.sps[0],  data_list=["2_0", "0_2"])
        self.wanemsession.execute("ip route add %s/32 via %s dev eth1" % (self.tb_para["tgb1-eth1"], self.tb_para["vxa-wan1-ip"]))

    def verifyOthers(self):
        self.step.genInfo("Verify the second flow.")
        if self.beyond8210:
            if self.beyond9600:
                tunnel_name = "pass-through-unshaped"
            else:
                tunnel_name = "Passthrough_Internet_%s" % self.drive_data['overlays'][0]
        else:
            tunnel_name = "pass-through"

        self.tx_tunnel = tunnel_name
        self.rx_tunnel = tunnel_name
        self.sec = {"Action": "Allow", "Map Name": "0_2", "Priority in Map": "10"}
        self.wan_routing = tunnel_name
        self.lan_routing = "HAIRPIN2"
        self.verifyTraffic()

    def tearDown_Case(self):
        try:
            self.wanemsession.execute("ip route del %s/32 via %s dev eth1" % (self.tb_para["tgb1-eth1"], self.tb_para["vxa-wan1-ip"]))
            self.wanemsession.close()
            for i in range(3):
                self.restoreSec(sps=self.sps[i])
            if len(self.apply_overlays) > 0:
                self.gmsrest.removeApplyOverlay()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




