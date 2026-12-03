import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.zone_loopback_vti,
    pytest.mark.vti,
    pytest.mark.test_verify_zone_ipv4_wan_vti_passthrough_tunnel_vice_versa
]
class TestVerifyZoneIPV4WANVTIPassThroughTunnelViceVersa(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52971: Zone_vti_029 Verify ZBF for IPv4 traffic from WAN VTI to Passthrough Tunnel and vice versa
    author: ytan
    """
    def init(self):
        deleteTunnel(self.spsessions)
        self.orig_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.tgs_info = createSpecificTgInfos(['auto6-tgb3', 'auto6-tgb4'], params_match_rule='full')
        self.ipsec_tunnel_name1 = "bgp_ipsec1"
        self.ipsec_tunnel_name2 = "bgp_ipsec2"
        self.vrs = createSpecificVRInfo(["auto6-vr7", "auto6-vr8"])
        self.step.genStep("Configure VR7")
        self.config_vr7(self.vrs[0]['vr_sess'])
        self.step.genStep("Configure VR8")
        self.config_vr8(self.vrs[1]['vr_sess'])
        self.configVRRoute(self.vrs[0]['vr_sess'], routes=[("ip route " + lab_credentials.get('ip_1509') + " 255.255.255.255 Tunnel1")])
        self.configVRRoute(self.vrs[1]['vr_sess'], routes=[("ip route " + lab_credentials.get('ip_1505') + " 255.255.255.255 Tunnel1")])

    def test_verify_zone_ipv4_wan_vti_passthrough_tunnel_vice_versa(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.step.genStep("Ping from tgb3 to tgb4 and verify the flows")

        self.step.genInfo("Configure firewall zone on gms")
        self.addFirewallZoneByRest(zones={"1": {"name": "LAN_Zone"}, "2": {"name": "WAN_VTI_Zone"}, "3": {"name": "LAN_VTI_Zone"}, "4": {"name": "WAN_Zone"}})
        time.sleep(10)

        self.step.genInfo("Configure ipsec tunnel on ecvb")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnel_name1, s_ip=(lab_credentials.get('ip_1503')), d_ip=(lab_credentials.get('ip_1504')), key="ecorg")
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel=self.ipsec_tunnel_name1)
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnel_name2, s_ip=(lab_credentials.get('ip_1506')), d_ip=(lab_credentials.get('ip_1507')), key="ecorg")
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel=self.ipsec_tunnel_name2)

        self.step.genInfo("Configure vti on ecvb")
        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2895')), ipsec_tunnel=self.ipsec_tunnel_name1, vti_interface="vti1", interface_type="wan", zone=2)
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti1", ip_address=(lab_credentials.get('ip_2895')))
        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2959')), ipsec_tunnel=self.ipsec_tunnel_name2, vti_interface="vti2", interface_type="lan", zone=3)
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti2", ip_address=(lab_credentials.get('ip_2959')))

        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2896') + " -c 5"), timeout=10)
        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2960') + " -c 5"), timeout=10)
        time.sleep(10)
        val = self.before

        self.spsessions[1].execute("show tunnel %s ipsec sas" % self.ipsec_tunnel_name1)
        self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")

        self.spsessions[1].execute("show tunnel %s ipsec sas" % self.ipsec_tunnel_name2)
        self.vrs[1]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[1]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")

        self.updateZoneForDeployment(self.sps[1], interface_name="lan2", zone_value=1)
        self.updateZoneForDeployment(self.sps[1], interface_name="wan2", zone_value=4)

        json_data = {"prefix": {
            "%s/32" % self.tb_para["tgb3-eth1"]: {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
                (lab_credentials.get('ip_2896')): {"interface": {"vti1": {"dir": "ANY", "metric": 50}}}}},
            "%s/32" % self.tb_para["tgb4-eth1"]: {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
                (lab_credentials.get('ip_2898')): {"interface": {"vti2": {"dir": "ANY", "metric": 50}}}}}
        }}
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])

        self.step.genStep("Verify that with security policy for allowing traffic from 'WAN_VTI_Zone' to 'LAN_VTI_Zone', the traffic is successful.")

        self.step.genStep("Configure 'security policy' to allow traffic from 'WAN_VTI_Zone' to 'LAN_VTI_Zone'")

        sec_data = {
              "data": {
                "map1": {
                  "2_3": {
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
                    "3_2": {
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

        self.tgs_info[0]["tgsess"].execute("killall ping")
        self.spsessions[1].execute("show sec-map 2_3")

        self.tgs_info[0]["tgsess"].execute("nohup ping %s &" % self.tb_para["tgb4-eth1"])

        self.verifyTrafficWanLan(ips=[self.tb_para["tgb4-eth1"], self.tb_para["tgb3-eth1"]],
                                 from_tunnel=self.ipsec_tunnel_name1, to_tunnel=self.ipsec_tunnel_name1,
                                 lan_tx="", lan_rx="",
                                 sec={"Action": "Allow", "Map Name": "2_3"})
        self.step.genInfo("Check routing is expected.")
        self.verifyTrafficRouting(ips=[self.tb_para["tgb4-eth1"], self.tb_para["tgb3-eth1"]], lan_routing=self.ipsec_tunnel_name2, wan_routing=self.ipsec_tunnel_name1)

        self.tgs_info[1]["tgsess"].execute("killall ping")
        self.spsessions[1].execute("active-flows reset-all")
        time.sleep(5)

        self.step.genStep("Repeat the tests with ping from different passthrough to VTI zones on WAN interfaces")
        self.step.genStep("Verify that the configured security zone is reflected on the traffic and with security policies to allow between zones, the traffic is successful")
        self.tgs_info[1]["tgsess"].execute("killall ping")
        self.spsessions[1].execute("show sec-map 3_2")
        self.tgs_info[1]["tgsess"].execute("nohup ping %s &" % self.tb_para["tgb3-eth1"])

        self.verifyTrafficWanLan(ips=[self.tb_para["tgb4-eth1"], self.tb_para["tgb3-eth1"]],
                                 from_tunnel=self.ipsec_tunnel_name1, to_tunnel=self.ipsec_tunnel_name1,
                                 lan_tx="", lan_rx="",
                                 sec={"Action": "Allow", "Map Name": "3_2"})
        self.step.genInfo("Check routing is expected.")
        self.verifyTrafficRouting(ips=[self.tb_para["tgb4-eth1"], self.tb_para["tgb3-eth1"]], lan_routing=self.ipsec_tunnel_name2, wan_routing=self.ipsec_tunnel_name1)

        self.tgs_info[1]["tgsess"].execute("killall ping")

    def tearDown_Case(self):
        try:
            for i in range(2):
                self.tgs_info[i]["tgsess"].execute("killall ping")
            self.configVRRoute(self.vrs[0]['vr_sess'], routes=[("no ip route " + lab_credentials.get('ip_1509') + " 255.255.255.255 Tunnel1")])
            self.configVRRoute(self.vrs[1]['vr_sess'], routes=[("no ip route " + lab_credentials.get('ip_1505') + " 255.255.255.255 Tunnel1")])

            ret = appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deployment, self.sps[1])
            self.step.genInfo("Post API return value: %s" % ret)

            self.addFirewallZoneByRest(zones={})
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti1")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnel_name1)
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti2")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnel_name2)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




