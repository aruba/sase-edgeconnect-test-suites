import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_zbf_hubs,
    pytest.mark.test_verify_hub_lan_to_spoke1_lan
]
class TestVerifyHubLanToSpoke1Lan(SystemVxoaFWZHubsTemp, TestCase):
    """
    Hub-fwz-2: Send BIO traffic from Hub LAN to Spoke1 LAN, verify traffic is sent as per the firewall policies
    author: ytan
    """
    def init(self):
        self.apply_overlays = {self.drive_data['overlays'][0]: ['a', 'b', 'c']}
        self.tg_client = self.tgs_info[1]
        self.dest_ip = self.tb_para["tga1-eth1"]
        self.ips = [self.tb_para["tga1-eth1"], self.tb_para["tgb1-eth1"]]
        self.sps_flow = self.sps[0]
        self.tx_tunnel = self.drive_data['overlays'][0]
        self.rx_tunnel = self.drive_data['overlays'][0]
        self.sec = {}
        self.wan_routing = ""
        self.lan_routing = ""
        self.traffic_type = "ping"  # ping/tcp

    def test_verify_hub_lan_to_spoke1_lan(self):
        self.systemFWZHubsTemp()

    def before(self):
        json_data = {"prefix":{"0.0.0.0/0":{"nhop":{"0.0.0.0":{"interface":{"default":{"dir":"ANY","metric":50,"comment":""}}}}}}}
        self.step.genInfo(str(json_data))
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])
        self.applyOverlays()
        self.configureSec(sps=self.sps[1])
        self.restoreSec(sps=self.sps[0])

        self.step.genInfo("Set value for disallow flow with Security Policy")
        self.tx_tunnel = ""
        self.rx_tunnel = self.drive_data['overlays'][0]
        self.sec = {"Action": "Deny"}
        self.wan_routing = "None"
        self.lan_routing = "lan0"

    def after(self):
        self.step.genInfo("Set value for allow flow with Security Policy")
        self.tx_tunnel = self.drive_data['overlays'][0]
        self.rx_tunnel = self.drive_data['overlays'][0]
        self.sec = {"Action": "Allow", "Map Name": "0_1", "Priority in Map": "10"}
        self.wan_routing = "to_%s_%s" % (self.hostname_spb, self.drive_data['overlays'][0])
        self.lan_routing = "lan0"
        self.configureSec(sps=self.sps[0])

    def tearDown_Case(self):
        try:
            for i in range(3):
                self.restoreSec(sps=self.sps[i])
            if len(self.apply_overlays) > 0:
                self.gmsrest.removeApplyOverlay()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




