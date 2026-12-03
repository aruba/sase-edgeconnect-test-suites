import lab_credentials
import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.zone_loopback_vti,
    pytest.mark.loopback_vti_mini,
    pytest.mark.vti,
    pytest.mark.test_verify_zone_hairpin2_traffic_through_vti
]
class TestVerifyZoneHairpin2TrafficThroughVTI(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52978: Zone_vti_046 Verify ZBF for Hairpin2 traffic through VTI
    author: ytan
    """
    def init(self):
        self.tCli = TunnelsCli()
        deleteTunnel(self.spsessions)
        self.orig_deployment = [applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0]), applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])]
        self.tgs_info = createSpecificTgInfos(['auto6-tga', 'auto6-tgb3'], params_match_rule='full')
        self.ipsec_tunnel_name = "bgp_ipsec1"
        self.vrs = createSpecificVRInfo(["auto6-vr7"])
        self.configVRRoute(self.vrs[0]['vr_sess'], routes=[("ip route " + lab_credentials.get('ip_1515') + " 255.255.255.255 Tunnel1")])
        self.step.genStep("Configure VR7")
        self.config_vr7(self.vrs[0]['vr_sess'])
        self.restoreLabels()
        self.createOverlay()
        for spsession in self.spsessions:
            spsession.execute("system auto-subnet add-local-lan enable")
            spsession.execute("system auto-subnet segment 0 add-local-lan enable")
            spsession.execute("system auto-subnet add-local-wan enable")
            spsession.execute("system auto-subnet segment 0 add-local-wan enable")
            spsession.execute("rtmap default_rtmap_to_subsh 65505 match matchstr src_proto:local")
            spsession.execute("rtmap default_rtmap_to_subsh 65505 set setstr action:permit")

    def test_verify_zone_hairpin2_traffic_through_vti(self):
        self.systemLoopbackVTITemp()

    def createOverlay(self):
        self.ol_name = "yotan_ol"
        self.acl_name = "yotan_acl"
        for spsession in self.spsessions:
            spsession.execute("no access-list %s" % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)

        overlay_data = {"name": self.ol_name, "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
                        "match": {"acl": self.acl_name},
                        "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                        "wanPorts": {"primary": ["2"], "backup": []},
                        "bondingPolicy": 2,
                        "useBackupOnBrownout": False, "trafficClass": "1",
                        "tunnelUsagePolicy": {},
                        "boostTraffic": False, "overlayFallbackOption": "1", "lanDscp": "trust-lan",
                        "wanDscp": "be",
                        "internetPolicy": {"policyList": ["local_breakout"],
                                           "localBreakout": {"backup": [], "primary": ["1"]}}}
        self.ol_id = self.gmsrest.addOverlay(overlay_data)
        time.sleep(10)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.tCli.verifyTunnelsUpCount(self.spsessions[1], max_tun=2, loops=60, interval=10)

    def systemLoopbackVTITemp(self):
        self.step.genStep("From tga (of ecva) ping to tgb3 (of ecvb) and verify the flows.")

        self.step.genInfo("Configure firewall zone on gms")
        self.addFirewallZoneByRest(zones={"1": {"name": "LAN_Zone"}, "2": {"name": "WAN_VTI_Zone"}, "3": {"name": "LAN_VTI_Zone"}, "4": {"name": "WAN_Zone"}})
        time.sleep(10)

        self.step.genInfo("Configure ipsec tunnel on ecvb")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnel_name, s_ip=(lab_credentials.get('ip_1503')), d_ip=(lab_credentials.get('ip_1504')), key="ecorg")
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel=self.ipsec_tunnel_name)

        self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti1")
        self.step.genInfo("Configure vti on ecvb")
        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2895')), ipsec_tunnel=self.ipsec_tunnel_name, vti_interface="vti1", interface_type="wan", zone=2)
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti1", ip_address=(lab_credentials.get('ip_2895')))

        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2896') + " -c 5"), timeout=10)
        time.sleep(10)
        val = self.before

        self.spsessions[1].execute("show tunnel %s ipsec sas" % self.ipsec_tunnel_name)
        self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")

        self.updateZoneForDeployment(self.sps[1], interface_name="wan2", zone_value=4)

        json_data = {"prefix": {
            "%s/32" % self.tb_para["tgb3-eth1"]: {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
                (lab_credentials.get('ip_2896')): {"interface": {"vti1": {"dir": "ANY", "metric": 50}}}}}}}
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])

        self.step.genStep("Verify that Hairpin1 on ECVB displays the From and To zone as 'Default' to 'WAN_VTI_Zone' and with security policy to allow it, the traffic should be successful.")

        sec_data = {
              "data": {
                "map1": {
                    "0_2": {
                        "prio": {
                            "10": {
                                "match": {
                                    "acl": ""
                                },
                                "misc": {
                                    "rule": "enable",
                                    "logging": "disable",
                                    "logging_priority": 0
                                },
                                "comment": "",
                                "gms_marked": False,
                                "set": {
                                    "action": "allow"
                                }
                            },
                            "65535": {
                                "match": {
                                    "acl": ""
                                },
                                "misc": {
                                    "rule": "enable",
                                    "logging": "disable",
                                    "logging_priority": 0
                                },
                                "comment": "",
                                "gms_marked": False,
                                "set": {
                                    "action": "deny"
                                }
                            }
                        }
                    },
                    "2_0": {
                        "prio": {
                            "10": {
                                "match": {
                                    "acl": ""
                                },
                                "misc": {
                                    "rule": "enable",
                                    "logging": "disable",
                                    "logging_priority": 0
                                },
                                "comment": "",
                                "gms_marked": False,
                                "set": {
                                    "action": "allow"
                                }
                            },
                            "65535": {
                                "match": {
                                    "acl": ""
                                },
                                "misc": {
                                    "rule": "enable",
                                    "logging": "disable",
                                    "logging_priority": 0
                                },
                                "comment": "",
                                "gms_marked": False,
                                "set": {
                                    "action": "deny"
                                }
                            }
                        }
                    }

                }
              },
              "options": {
                "merge": False,
                "templateApply": False
              }
            }
        self.configureSecurityPolicies(secmaps=sec_data, sps=self.sps[1])
        self.configureSecurityPolicies(secmaps=sec_data, sps=self.sps[0])

        time.sleep(100)

        self.tgs_info[0]["tgsess"].execute("killall ping")
        self.spsessions[0].execute("active-flows reset-all")
        self.spsessions[1].execute("active-flows reset-all")

        self.spsessions[1].execute("show sec-map 0_2")

        self.tgs_info[0]["tgsess"].execute("nohup ping %s &" % self.tb_para["tgb3-eth1"])

        self.verifyTrafficWanLan(ips=[self.tb_para["tga-eth1"], self.tb_para["tgb3-eth1"]],
                                 from_tunnel=self.ipsec_tunnel_name, to_tunnel=self.ipsec_tunnel_name,
                                 lan_tx="", lan_rx="",
                                 sec={"Action": "Allow", "Priority in Map": "10", "Map Name" : "0_2"})
        self.step.genInfo("Check routing is expected.")
        self.verifyTrafficRouting(ips=[self.tb_para["tga-eth1"], self.tb_para["tgb3-eth1"]], lan_routing="HAIRPIN2", wan_routing=self.ipsec_tunnel_name)

        self.tgs_info[0]["tgsess"].execute("killall ping")
        self.spsessions[0].execute("active-flows reset-all")
        self.spsessions[1].execute("active-flows reset-all")

        self.step.genStep("Repeat the tests with ping from 'tgb3' of ecvb to 'tga' ecva")

        self.tgs_info[1]["tgsess"].execute("nohup ping %s &" % self.tb_para["tga-eth1"])

        self.step.genStep("Verify that the Hairpin1 on ECVB displays the From and To zone as 'WAN_VTI_Zone' to 'Default' and with security policy to allow it, the traffic should be successful.")

        self.verifyTrafficWanLan(ips=[self.tb_para["tga-eth1"], self.tb_para["tgb3-eth1"]],
                                 from_tunnel=self.ol_name, to_tunnel=self.ol_name,
                                 lan_tx="", lan_rx="",
                                 sec={"Action": "Allow", "Priority in Map": "10", "Map Name" : "2_0"})
        self.step.genStep("Check routing is expected.")
        self.verifyTrafficRouting(ips=[self.tb_para["tga-eth1"], self.tb_para["tgb3-eth1"]], lan_routing="HAIRPIN1", wan_routing=self.ipsec_tunnel_name)
        self.verifyTrafficRouting(ips=[self.tb_para["tga-eth1"], self.tb_para["tgb3-eth1"]], lan_routing="HAIRPIN2", wan_routing=self.ol_name)

        self.tgs_info[1]["tgsess"].execute("killall ping")


    def tearDown_Case(self):
        try:
            for i in range(2):
                self.tgs_info[i]["tgsess"].execute("killall ping")
            self.configVRRoute(self.vrs[0]['vr_sess'], routes=[("no ip route " + lab_credentials.get('ip_1515') + " 255.255.255.255 Tunnel1")])

            ret = appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deployment[0], self.sps[0])
            ret = appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deployment[1], self.sps[1])
            self.step.genInfo("Post API return value: %s" % ret)

            self.addFirewallZoneByRest(zones={})
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti1")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnel_name)
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
