import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_zbf_hubs,
    pytest.mark.test_verify_spoke1_lan_to_spoke2_wan
]
class TestVerifySpoke1LanToSpoke2Wan(SystemVxoaFWZHubsTemp, TestCase):
    """
    Hub-fwz-07: Send BIO traffic from Spoke1 LAN to Spoke2 WAN wan1
    author: ytan
    """
    def init(self):
        self.apply_overlays = {self.drive_data['overlays'][0]: ['a', 'b', 'c']}
        self.tg_client = self.tgs_info[0]
        self.dest_ip = self.tb_para["wanem-mpls-eth1"]
        self.ips = [self.tb_para["tga1-eth1"], self.tb_para["wanem-mpls-eth1"]]
        self.sps_flow = self.sps[2]
        self.tx_tunnel = self.drive_data['overlays'][0]
        self.rx_tunnel = self.drive_data['overlays'][0]
        self.sec = {}
        self.wan_routing = ""
        self.lan_routing = ""
        self.traffic_type = "ping"  # ping/tcp
        self.wanemsession = createWanemCliSession(1)
        self.spsessions[0].execute("interface wan1 shutdown")
        self.wanemsession.execute("ip route add %s/32 via %s dev eth1" % (self.tb_para["tga1-eth1"], self.tb_para["vxc-wan1-ip"]))

    def test_verify_spoke1_lan_to_spoke2_wan(self):
        self.systemFWZHubsTemp()

    def before(self):
        json_data = {"prefix":{"0.0.0.0/0":{"nhop":{"0.0.0.0":{"interface":{"default":{"dir":"ANY","metric":50,"comment":""}}}}}}}
        self.step.genInfo(str(json_data))
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])
        self.spsessions[1].execute("system int-hairpin enable")

        self.overlay_name = self.drive_data['overlays'][0]
        self.acl_name = self.drive_data['acls'][0]
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.b_ne = [x for x in appliances if x['hostName'].endswith('b')][0]['id']
        overlay_data = getGmsRestSession(tail_url="gms/overlays/config/regions")
        overlay_data["1"]["0"]["wanPorts"]["primary"] = ["1"]
        putGmsRestSession(tail_url="gms/overlays/config/regions", put_data=overlay_data)
        self.applyOverlays(num_tunnels=4)
        self.configureSec(sps=self.sps[0])
        self.restoreSec(sps=self.sps[1])

        self.step.genInfo("Set value for disallow flow with Security Policy")
        self.tx_tunnel = ""
        self.rx_tunnel = self.drive_data['overlays'][0]
        self.sec = {"Action": "Deny"}
        self.wan_routing = "None"
        self.lan_routing = "HAIRPIN1"

    def after(self):
        self.step.genInfo("Set value for allow flow with Security Policy")
        self.tx_tunnel = "to_%s_%s" % (self.hostname_spb, self.drive_data['overlays'][0])
        self.rx_tunnel = self.tx_tunnel
        self.sec = {"Action": "Allow", "Map Name": "0_2", "Priority in Map": "10"}
        self.wan_routing = self.tx_tunnel
        self.lan_routing = "HAIRPIN1"
        self.configureSec(sps=self.sps[2], data_list = ["2_0", "0_2"])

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
            self.spsessions[0].execute("no interface wan1 shutdown")
            self.wanemsession.execute("ip route del %s/32 via %s dev eth1" % (self.tb_para["tga1-eth1"], self.tb_para["vxc-wan1-ip"]))
            self.wanemsession.close()
            for i in range(3):
                self.restoreSec(sps=self.sps[i])
            if len(self.apply_overlays) > 0:
                self.gmsrest.removeApplyOverlay()
            self.addOverlays()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




