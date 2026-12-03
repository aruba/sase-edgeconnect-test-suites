import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_zbf_hubs,
    pytest.mark.test_verify_disable_wan_to_wan_on_hubs
]
class TestVerifyDisableWanToWanOnHubs(SystemVxoaFWZHubsTemp, TestCase):
    """
    Hub-fwz-21: Disable WAN to WAN routing on the hub.
    author: ytan
    """
    def init(self):
        self.apply_overlays = {self.drive_data['overlays'][0]: ['a', 'b', 'c']}
        self.tg_client = self.tgs_info[0]
        self.dest_ip = self.tb_para["tgc1-eth1"]
        self.ips = [self.tb_para["tga1-eth1"], self.tb_para["tgc1-eth1"]]
        self.sps_flow = self.sps[1]
        self.tx_tunnel = self.drive_data['overlays'][0]
        self.rx_tunnel = self.drive_data['overlays'][0]
        self.sec = {}
        self.wan_routing = ""
        self.lan_routing = ""
        self.traffic_type = "ping"  # ping/tcp

    def test_verify_disable_wan_to_wan_on_hubs(self):
        self.systemFWZHubsTemp()

    def before(self):
        json_data = {"prefix":{"0.0.0.0/0":{"nhop":{"0.0.0.0":{"interface":{"default":{"dir":"ANY","metric":50,"comment":""}}}}},
                               "%s/32" % self.tb_para["tgc1-eth1"]:{"nhop":{self.tb_para["tgb1-eth1"]:{"interface":{"lan0":{"dir":"FROM_WAN","metric":50}}}}},
                               "%s/32" % self.tb_para["tga1-eth1"]:{"nhop":{self.tb_para["tgb1-eth1"]:{"interface":{"lan0":{"dir":"FROM_WAN","metric":50}}}}}
                               }}
        self.step.genInfo(str(json_data))
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])
        self.tgs_info[1]["tgsess"].execute("echo 1 > /proc/sys/net/ipv4/ip_forward")
        self.spsessions[1].execute("system int-hairpin disable")
        self.applyOverlays()
        time.sleep(10)
        self.configureSec(sps=self.sps[0])
        self.restoreSec(sps=self.sps[1])
        self.configureSec(sps=self.sps[2])
        time.sleep(20)

        self.step.genInfo("Set value for disallow flow with Security Policy")
        self.tx_tunnel = ""
        self.rx_tunnel = self.drive_data['overlays'][0]
        self.sec = {"Action": "Deny"}
        self.wan_routing = "None"
        self.lan_routing = self.tb_para["TG2_DPIP"]

    def after(self):
        self.step.genInfo("Set value for allow flow with Security Policy")
        self.tx_tunnel = self.drive_data['overlays'][0]
        self.rx_tunnel = self.drive_data['overlays'][0]
        self.sec = {"Action": "Allow", "Map Name": "0_1", "Priority in Map": "10"}
        self.wan_routing = "to_%s_%s" % (self.hostname_spa, self.drive_data['overlays'][0])
        self.lan_routing = self.tb_para["TG2_DPIP"]
        self.configureSec(sps=self.sps[1])
        time.sleep(20)

    def verifyOthers(self):
        self.step.genInfo("Verify the second flow.")
        self.tx_tunnel = self.drive_data['overlays'][0]
        self.rx_tunnel = self.drive_data['overlays'][0]
        self.sec = {"Action": "Allow", "Map Name": "1_0", "Priority in Map": "10"}
        self.wan_routing = "to_%s_%s" % (self.hostname_spc, self.drive_data['overlays'][0])
        self.lan_routing = self.tb_para["TG2_DPIP"]
        self.verifyTraffic()

    def tearDown_Case(self):
        try:
            for i in range(3):
                self.restoreSec(sps=self.sps[i])
            self.spsessions[1].execute("system int-hairpin enable")
            if len(self.apply_overlays) > 0:
                self.gmsrest.removeApplyOverlay()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




