import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_zbf_hubs,
    pytest.mark.test_verify_spoke1_wan0_to_spoke2_lan,
    pytest.mark.skip()
]
class TestVerifySpoke1Wan0ToSpoke2Lan(SystemVxoaFWZHubsTemp, TestCase):
    """
    Hub-fwz-08: Send BIO traffic from Spoke1 WAN wan0 to Spoke2 LAN
    author: ytan
    """
    def init(self):
        self.apply_overlays = {self.drive_data['overlays'][0]: ['a', 'b', 'c']}
        self.wanemsession = createWanemCliSession(0)
        self.tg_client = self.tgs_info[0]
        self.tg_client["tgsess"] = self.wanemsession
        self.dest_ip = self.tb_para["tgc1-eth1"]
        self.ips = [self.tb_para["wanem-internet-eth1"], self.tb_para["tgc1-eth1"]]
        self.sps_flow = self.sps[2]
        self.tx_tunnel = self.drive_data['overlays'][0]
        self.rx_tunnel = self.drive_data['overlays'][0]
        self.sec = {}
        self.wan_routing = ""
        self.lan_routing = ""
        self.traffic_type = "ping"  # ping/tcp

    def test_verify_spoke1_wan0_to_spoke2_lan(self):
        self.systemFWZHubsTemp()

    def before(self):
        self.wanemsession.execute("ip route add %s/32 via %s dev eth1" % (self.tb_para["tgc1-eth1"], self.tb_para["vxa-wan0-ip"]))
        json_data = {"prefix":{("0.0.0.0/0"):{"nhop":{("0.0.0.0"):{"interface":{"default":{"dir":"ANY","metric":50,"comment":""}}}}}}}
        self.step.genInfo(str(json_data))
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])
        self.tgs_info[1]["tgsess"].execute("echo 1 > /proc/sys/net/ipv4/ip_forward")
        self.spsessions[1].execute("system int-hairpin enable")
        self.applyOverlays()
        self.configureSec(sps=self.sps[0], data_list=["2_0", "0_2"])
        self.restoreSec(sps=self.sps[2])

        self.step.genInfo("Set value for disallow flow with Security Policy")
        self.tx_tunnel = ""
        self.rx_tunnel = "to_%s_%s" % (self.hostname_spb, self.drive_data['overlays'][0])
        self.sec = {"Action": "Deny"}
        self.wan_routing = "None"

        if self.beyond8210:
            self.lan_routing = "lan0"
        else:
            self.lan_routing = "ARP"

    def after(self):
        self.spsessions[2].execute(("system router rtr3 ip " + lab_credentials.get('ip_1219') + " /24 nexthop " + lab_credentials.get('ip_1218') + " vlan 0"))
        self.step.genInfo("Set value for allow flow with Security Policy")
        self.tx_tunnel = "pass"
        self.rx_tunnel = "to_%s_%s" % (self.hostname_spb, self.drive_data['overlays'][0])
        self.sec = {"Action": "Allow", "Map Name": "0_1", "Priority in Map": "10"}
        self.wan_routing = "pass"
        self.lan_routing = "lan0"
        self.configureSec(sps=self.sps[2])

    def tearDown_Case(self):
        try:
            self.spsessions[2].execute(("system router rtr3 ip " + lab_credentials.get('ip_1189') + " /24 nexthop " + lab_credentials.get('ip_1187') + " vlan 0"))
            self.wanemsession.execute("ip route del %s/32 via %s dev eth1" % (self.tb_para["tgc1-eth1"], self.tb_para["vxa-wan0-ip"]))
            for i in range(3):
                self.restoreSec(sps=self.sps[i])
            if len(self.apply_overlays) > 0:
                self.gmsrest.removeApplyOverlay()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




