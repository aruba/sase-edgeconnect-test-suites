import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.zone_loopback_vti,
    pytest.mark.vti,
    pytest.mark.test_verify_zone_ipv4_lan_vti_passthrough_tunnel_vice_versa
]
class TestVerifyZoneIPV4LANVTIPassThroughTunnelViceVersa(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52969: Zone_vti_027 Verify ZBF for IPv4 traffic from LAN VTI to Passthrough Tunnel and vice versa
    author: ytan
    """
    def init(self):
        deleteTunnel(self.spsessions)
        self.orig_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.tgs_info = createSpecificTgInfos(['auto6-tgb2', 'auto6-tgb4'], params_match_rule='full')
        self.ipsec_tunnel_name1 = "bgp_ipsec1"
        self.ipsec_tunnel_name2 = "bgp_ipsec2"
        self.vrs = createSpecificVRInfo(["auto6-vr6", "auto6-vr8"])
        self.configVRDisablePaging(self.vrs[0]["vr_sess"])
        self.configVRDisablePaging(self.vrs[1]["vr_sess"])
        self.step.genStep("Configure VR6")
        self.config_vr6(self.vrs[0]['vr_sess'])
        self.step.genStep("Configure VR8")
        self.config_vr8(self.vrs[1]['vr_sess'])

        self.configVRRoute(self.vrs[0]['vr_sess'], routes=[("no ip route " + lab_credentials.get('ip_2884') + " 255.255.255.255 Tunnel1"),
                                                           ("no ip route " + lab_credentials.get('ip_2958') + " 255.255.255.255 Tunnel1"),
                                                           ("ip route " + lab_credentials.get('ip_1508') + " 255.255.255.0 Tunnel1")])
        self.configVRRoute(self.vrs[1]['vr_sess'], routes=[("no ip route " + lab_credentials.get('ip_2884') + " 255.255.255.255 Tunnel1"),
                                                           ("no ip route " + lab_credentials.get('ip_2958') + " 255.255.255.255 Tunnel1"),
                                                           ("ip route " + lab_credentials.get('ip_1501') + " 255.255.255.0 Tunnel1")])

    def test_verify_zone_ipv4_lan_vti_passthrough_tunnel_vice_versa(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.step.genStep("Ping from tgb2 to tgb4 and verify the traffic flow.")

        self.step.genInfo("Configure firewall zone on gms")
        self.addFirewallZoneByRest(zones={"1": {"name": "LAN_Zone"}, "2": {"name": "LAN_VTI_Zone"}, "3": {"name": "LAN2_VTI_Zone"}})
        time.sleep(10)

        self.step.genInfo("Configure ipsec tunnel on ecvb via lan1 and vr6-g1")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnel_name1, s_ip=(lab_credentials.get('ip_1499')), d_ip=(lab_credentials.get('ip_1500')), key="ecorg")
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel=self.ipsec_tunnel_name1)

        self.step.genInfo("Configure ipsec tunnel on ecvb via lan2 and vr8-g1")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnel_name2, s_ip=(lab_credentials.get('ip_1506')), d_ip=(lab_credentials.get('ip_1507')), key="ecorg")
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel=self.ipsec_tunnel_name2)

        self.step.genInfo("Configure vti on ecvb")
        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2893')), ipsec_tunnel=self.ipsec_tunnel_name1, vti_interface="vti1", interface_type="lan", zone=2)
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti1", ip_address=(lab_credentials.get('ip_2893')))
        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2894') + " -c 5"), timeout=10)
        time.sleep(10)
        val = self.before

        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2897')), ipsec_tunnel=self.ipsec_tunnel_name2, vti_interface="vti2", interface_type="lan", zone=2)
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti2", ip_address=(lab_credentials.get('ip_2897')))
        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2898') + " -c 5"), timeout=10)
        time.sleep(10)
        val = self.before

        self.spsessions[1].execute("show tunnel %s ipsec sas" % self.ipsec_tunnel_name1)
        self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")

        self.spsessions[1].execute("show tunnel %s ipsec sas" % self.ipsec_tunnel_name2)
        self.vrs[1]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[1]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")

        self.updateZoneForDeployment(self.sps[1], interface_name="lan1", zone_value=1)
        self.updateZoneForDeployment(self.sps[1], interface_name="lan2", zone_value=1)

        json_data = {"prefix": {
            "%s/32" % self.tb_para["tgb2-eth1"]: {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
                (lab_credentials.get('ip_2894')): {"interface": {"vti1": {"dir": "ANY", "metric": 50}}}}},
            "%s/32" % self.tb_para["tgb4-eth1"]: {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
                (lab_credentials.get('ip_2898')): {"interface": {"vti2": {"dir": "ANY", "metric": 50}}}}}
        }}
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])

        self.step.genStep("Verify that VTI to VTI zone traffic is allowed by default.")
        self.tgs_info[0]["tgsess"].execute("nohup ping %s &" % self.tb_para["tgb4-eth1"])
        self.verifyTrafficWanLan(ips=[self.tb_para["tgb2-eth1"], self.tb_para["tgb4-eth1"]],
                                 from_tunnel=self.ipsec_tunnel_name2, to_tunnel=self.ipsec_tunnel_name2,
                                 lan_tx=self.ipsec_tunnel_name1, lan_rx=self.ipsec_tunnel_name1,
                                 sec={"Reason": "Implicit", "Action": "Allow"})

        self.step.genStep("Repeat the tests with ping from passthrough tunnel (another LAN1_VTI zone) to LAN2_VTI zone on LAN interfaces.")
        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2897')), ipsec_tunnel=self.ipsec_tunnel_name2, vti_interface="vti2", interface_type="lan", zone=3)

        self.step.genStep("Configure 'security policy' to allow traffic from 'LAN_VTI_Zone' to 'LAN_Zone'")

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
        self.spsessions[1].execute("active-flows reset-all")
        time.sleep(2)
        self.spsessions[1].execute("show sec-map 2_3")

        self.step.genStep("Verify that LAN_VTI to LAN2_VTI zone traffic is allowed with appropriate security policies and vice versa")
        self.tgs_info[0]["tgsess"].execute("nohup ping %s &" % self.tb_para["tgb4-eth1"])
        self.verifyTrafficWanLan(ips=[self.tb_para["tgb2-eth1"], self.tb_para["tgb4-eth1"]],
                                 from_tunnel=self.ipsec_tunnel_name2, to_tunnel=self.ipsec_tunnel_name2,
                                 lan_tx=self.ipsec_tunnel_name1, lan_rx=self.ipsec_tunnel_name1,
                                 sec={"Map Name": "2_3", "Action": "Allow"})

        self.tgs_info[0]["tgsess"].execute("killall ping")
        self.spsessions[1].execute("active-flows reset-all")
        time.sleep(2)
        self.spsessions[1].execute("show sec-map 3_2")
        self.tgs_info[1]["tgsess"].execute("nohup ping %s &" % self.tb_para["tgb2-eth1"])
        self.verifyTrafficWanLan(ips=[self.tb_para["tgb2-eth1"], self.tb_para["tgb4-eth1"]],
                                 from_tunnel=self.ipsec_tunnel_name1, to_tunnel=self.ipsec_tunnel_name1,
                                 lan_tx=self.ipsec_tunnel_name2, lan_rx=self.ipsec_tunnel_name2,
                                 sec={"Map Name": "3_2", "Action": "Allow"})
        self.tgs_info[1]["tgsess"].execute("killall ping")

    def tearDown_Case(self):
        try:
            for i in range(2):
                self.tgs_info[i]["tgsess"].execute("killall ping")
            self.configVRRoute(self.vrs[0]['vr_sess'], routes=[("no ip route " + lab_credentials.get('ip_1508') + " 255.255.255.0 Tunnel1")])
            self.configVRRoute(self.vrs[1]['vr_sess'], routes=[("no ip route " + lab_credentials.get('ip_1501') + " 255.255.255.0 Tunnel1")])

            ret = appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deployment, self.sps[1])
            self.step.genInfo("Post API return value: %s" % ret)

            self.addFirewallZoneByRest(zones={})
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti1")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnel_name1)
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti2")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnel_name2)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




