import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_zbf_hubs,
    pytest.mark.test_verify_enable_wan_to_wan_on_hubs_backhaul_in_internal_subnets_non_default_routes_3rdtunnel
]
class TestVerifyEnableWanToWanOnHubsBackhaulInInternalSubnetsNonDefaultRoutes3rdTunnel(SystemVxoaFWZHubsTemp,SystemVxoaTemp,TestCase):
    """
    Hub-fwz-24: Create and apply a Breakout Policy order to Backhaul internet traffic for the spokes and Breakout Thirdparty IPsec pass-through tunnel on the Hub appliance.
    Enable WAN To WAN Routing. Send tcp traffic from Src TG on source spoke appliance to Dst TG on destination spoke in the "Internal Subnets" list.
    Enable "Consider Non-Default routes as internal subnets". Verify traffic is sent as per the firewall policies.
    Default is Deny. Verify subnets are advertised on all 3 appliances and tcp flow is hairpinned on Hub appliance and the flow is successful from the source spoke appliance and hub appliance.
    author: ytan
    """
    def init(self):
        self.apply_overlays = {self.drive_data['overlays'][0]: ['a', 'b', 'c']}
        self.tg_client = self.tgs_info[0]
        self.tg_server = self.tgs_info[2]
        self.traffic_type = "tcp"
        self.dest_ip = self.tb_para["tgc1-eth1"]
        self.ips = [self.tb_para["tga1-eth1"], self.tb_para["tgc1-eth1"]]
        self.sps_flow = self.sps[1]
        self.tx_tunnel = self.drive_data['overlays'][0]
        self.rx_tunnel = self.drive_data['overlays'][0]
        self.sec = {}
        self.wan_routing = ""
        self.lan_routing = ""
        self.service_name = "ipsec_3rd"
        self.ipsec_tunnel = "ipsec_tunnel"
        self.addServiceName()

    def test_verify_enable_wan_to_wan_on_hubs_backhaul_in_internal_subnets_non_default_routes_3rdtunnel(self):
        self.systemFWZHubsTemp()

    def verifyIpsecTunnelUp(self, spsession, tunnel="bgp_ipsec"):
        output = ""
        for i in range(30):
            output = spsession.execute("show tunnel %s" % tunnel)
            if "Up - Active" in output:
                break
            else:
                time.sleep(2)
        assert_true("Up - Active" in output, "Ipsec tunnel is not up")

    def add3rdTunnel(self):
        self.step.genInfo("Create 3rd ipsec tunnel between ecv and ecv2")
        self.sps.append(ApMgmGlobals.getApplianceByIndex('d'))

        self.spsessions.append(ApplianceSession(self.sps[3]))

        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnel,
                                  s_ip=self.tb_para["vxb-wan1-ip"],
                                  d_ip=self.tb_para["vxd-wan1-ip"], key="ecorg", peer_name="ipsec_3rd")
        self.createIpsecTunnelCLI(self.spsessions[3], tunnel_name=self.ipsec_tunnel,
                                  s_ip=self.tb_para["vxd-wan1-ip"],
                                  d_ip=self.tb_para["vxb-wan1-ip"], key="ecorg")
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel=self.ipsec_tunnel)

    def before(self):
        self.step.genInfo("Create a 3rd ipsec tunnel on ")
        self.add3rdTunnel()

        json_data = {"prefix":{("0.0.0.0/0"):{"nhop":{("0.0.0.0"):{"interface":{"default":{"dir":"ANY","metric":50,"comment":""}}}}}
                               }}
        self.step.genInfo(str(json_data))
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])
        subnets_data = {"ipv4": ["%s/32" % self.tb_para["tgc1-eth1"], "%s/32" % self.tb_para["tga1-eth1"], (lab_credentials.get('ip_2905') + "/12"), (lab_credentials.get('ip_3021') + "/16"), (lab_credentials.get('ip_2851') + "/16")], "ipv6": [], "nonDefaultRoutes": True}
        self.configureInternalSubnets(subnets=subnets_data)
        self.spsessions[1].execute("system int-hairpin enable")

        self.overlay_name = self.drive_data['overlays'][0]
        self.acl_name = self.drive_data['acls'][0]
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.b_ne = [x for x in appliances if x['hostName'].endswith('b')][0]['id']
        # overlay_data = {"name": self.overlay_name, "topology": {"topologyType": 2, "hubs": [self.b_ne], "useRegions": False},
        #                 "match": {"acl": self.acl_name},
        #                 "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
        #                 "wanPorts": {"primary": ["1", "2"], "backup": []},
        #                 "bondingPolicy": "1",
        #                 "useBackupOnBrownout": False, "trafficClass": "1",
        #                 "tunnelUsagePolicy": {},
        #                 "boostTraffic": False, "overlayFallbackOption": "1", "lanDscp": "trust-lan",
        #                 "wanDscp": "be",
        #                 "internetPolicy": {"policyList": ["backhaul_via_overlay"],
        #                                    "localBreakout": {"backup": [], "primary": []}},
        #                 "hubInternetPolicies": {self.b_ne: {"policyList": ["service_1", "backhaul_via_overlay"], "localBreakout": {"primary": ["2"],"backup": []}}}
        #                 }
        overlay_data = getGmsRestSession(tail_url="gms/overlays/config/regions")
        overlay_data["1"]["0"]["hubInternetPolicies"][self.b_ne]["policyList"] = ["service_1", "backhaul_via_overlay"]
        putGmsRestSession(tail_url="gms/overlays/config/regions", put_data=overlay_data)
        self.applyOverlays()
        self.restoreSec(sps=self.sps[0])
        self.configureSec(sps=self.sps[2])
        assert_true(self.verifyInternalSubnetsOnAppliance())

        self.step.genInfo("Set value for disallow flow with Security Policy")
        self.tx_tunnel = "to_%s_%s" % (self.hostname_spb, self.drive_data['overlays'][0])
        self.rx_tunnel = "None"
        self.sec = {"Action": "Deny", "Reason": "Implicit"}
        self.wan_routing = self.tx_tunnel
        self.lan_routing = ""
        self.sps_flow = self.sps[0]

    def applyOverlays(self):
        """
        Apply overlays to appliances
        """
        self.restoreLabels()
        self.step.genStep("Apply overlay to appliances. %s" % self.apply_overlays)
        overlays = self.gmsrest.getOverlays()
        for ol,nepk in list(self.apply_overlays.items()):
            id = None if ol == None else [x for x in overlays if x['name'] == ol][0]['id']
            if nepk != None:
                app_rest = getGmsRestSession(GmsRestURL.APPLIANCE)
                for i,ne in enumerate(nepk):
                    nepk[i] = [x for x in app_rest if x['hostName'].lower().endswith(ne)][0]['id']
            self.gmsrest.addApplyOverlays(nepk=nepk, overlayid=id)
        self.verifyTunnelsUpCount([self.spsessions[1]], max_tun=7, loops=60, interval=15)

    def after(self):
        self.step.genInfo("Set value for allow flow with Security Policy")
        self.tx_tunnel = "to_%s_%s" % (self.hostname_spa, self.drive_data['overlays'][0])
        self.rx_tunnel = self.tx_tunnel
        self.sec = {"Action": "Allow"}
        self.wan_routing = self.tx_tunnel
        self.lan_routing = "HAIRPIN1"
        self.configureSec(sps=self.sps[0], data_list=["1_0", "0_1"])
        self.sps_flow = self.sps[1]

    def verifyOthers(self):
        self.tx_tunnel = "to_%s_%s" % (self.hostname_spc, self.drive_data['overlays'][0])
        self.rx_tunnel = self.tx_tunnel
        self.wan_routing = self.tx_tunnel
        self.lan_routing = "HAIRPIN2"
        self.verifyTraffic()

    def tearDown_Case(self):
        try:
            subnets_data = {"ipv4": [(lab_credentials.get('ip_2905') + "/12"), (lab_credentials.get('ip_3021') + "/16"), (lab_credentials.get('ip_2851') + "/16"), (lab_credentials.get('ip_0449') + "/8")], "ipv6": [],"nonDefaultRoutes": False}
            self.configureInternalSubnets(subnets=subnets_data)
            self.delServiceName()
            for i in range(3):
                self.restoreSec(sps=self.sps[i])
            if len(self.apply_overlays) > 0:
                self.gmsrest.removeApplyOverlay()
            self.addOverlays()
            deleteTunnel(self.spsessions)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)





