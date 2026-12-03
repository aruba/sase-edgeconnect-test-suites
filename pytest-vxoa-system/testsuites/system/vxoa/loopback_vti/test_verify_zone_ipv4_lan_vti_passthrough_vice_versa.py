import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.zone_loopback_vti,
    pytest.mark.vti,
    pytest.mark.test_verify_zone_ipv4_lan_vti_passthrough_vice_versa
]
class TestVerifyZoneIPV4LANVTIPassThroughViceVersa(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52968: Zone_vti_026 Verify ZBF for IPv4 traffic from LAN VTI to Passthrough and vice versa
    author: ytan
    """
    def init(self):
        deleteTunnel(self.spsessions)
        self.orig_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.tgs_info = createSpecificTgInfos(['auto6-tgb', 'auto6-tgb2'], params_match_rule='full')
        self.ipsec_tunnel_name = "bgp_ipsec"
        self.vrs = createSpecificVRInfo(["auto6-vr6"])
        self.configVRDisablePaging(self.vrs[0]["vr_sess"])
        self.step.genStep("Configure VR6")
        self.config_vr6(self.vrs[0]['vr_sess'])
        self.configVRRoute(self.vrs[0]['vr_sess'], routes=[("ip route " + lab_credentials.get('ip_1496') + " 255.255.255.255 Tunnel1")])

    def test_verify_zone_ipv4_lan_vti_passthrough_vice_versa(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.step.genStep("Ping from tgb2 to tgb and verify the traffic flow.")

        self.step.genInfo("Configure firewall zone on gms")
        self.addFirewallZoneByRest(zones={"1": {"name": "LAN_Zone"}, "2": {"name": "LAN_VTI_Zone"}, "3": {"name": "LAN_VTI_Zone1"}})
        time.sleep(10)

        self.step.genInfo("Configure ipsec tunnel on ecvb")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnel_name, s_ip=(lab_credentials.get('ip_1499')), d_ip=(lab_credentials.get('ip_1500')), key="ecorg")
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel=self.ipsec_tunnel_name)

        self.step.genInfo("Configure vti on ecvb")
        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2893')), ipsec_tunnel=self.ipsec_tunnel_name, vti_interface="vti0", interface_type="lan", zone=2)
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti0", ip_address=(lab_credentials.get('ip_2893')))

        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2894') + " -c 5"), timeout=10)
        time.sleep(10)
        val = self.before

        self.spsessions[1].execute("show tunnel %s ipsec sas" % self.ipsec_tunnel_name)
        self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")

        json_data = {"prefix": {
            "%s/32" % self.tb_para["tgb2-eth1"]: {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
                self.tb_para["VR6-G1"]: {"interface": {"vti0": {"dir": "ANY", "metric": 50}}}}}}}
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])

        self.updateZoneForDeployment(self.sps[1], interface_name="lan0", zone_value=1)
        self.updateZoneForDeployment(self.sps[1], interface_name="lan1", zone_value=1)

        self.step.genStep("Configure 'security policy' to allow traffic from 'LAN_VTI_Zone' to 'LAN_Zone'")

        if self.beyond9460:
            sec_data = {
              "data": {
                "map1": {
                  "2_1": {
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
                        #"gms_marked": False,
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
                        #"gms_marked": False,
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
        else:

            sec_data = {
                  "data": {
                    "map1": {
                      "2_1": {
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
        self.spsessions[1].execute("show sec-map 2_1")

        #lan_tx should be ipsec tunnel name, bug not fixed
        self.tgs_info[1]["tgsess"].execute("nohup ping %s &" % self.tb_para["tgb-eth1"], timeout=1)

        # lan_tx should be ipsec tunnel name, bug not fixed
        self.verifyTrafficWanLan_2(ips=[self.tb_para["tgb-eth1"], self.tb_para["tgb2-eth1"]],
                                 from_tunnel="through", to_tunnel="through",
                                 lan_tx=self.ipsec_tunnel_name, lan_rx=self.ipsec_tunnel_name,
                                 sec={"Action": "Allow", "Map Name": "LAN_VTI_Zone to LAN_Zone (2_1)"})

        self.tgs_info[1]["tgsess"].execute("killall ping")

        self.step.genStep("Repeat the tests with ping from different passthrough to VTI zones on LAN interfaces")
        self.tgs_info[0]["tgsess"].execute("nohup ping %s &" % self.tb_para["tgb2-eth1"], timeout=1)

        # lan_tx should be ipsec tunnel name, bug not fixed
        self.verifyTrafficWanLan_2(ips=[self.tb_para["tgb-eth1"], self.tb_para["tgb2-eth1"]],
                                 from_tunnel="through", to_tunnel="through",
                                 lan_tx=self.ipsec_tunnel_name, lan_rx=self.ipsec_tunnel_name,
                                 sec={"Action": "Allow", "Map Name": "LAN_VTI_Zone to LAN_Zone (2_1)"})

        self.tgs_info[0]["tgsess"].execute("killall ping")

    def tearDown_Case(self):
        try:
            for i in range(2):
                self.tgs_info[i]["tgsess"].execute("killall ping")
            self.configVRRoute(self.vrs[0]['vr_sess'], routes=[("no ip route " + lab_credentials.get('ip_1496') + " 255.255.255.255 Tunnel1")])
            ret = appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deployment, self.sps[1])
            self.step.genInfo("Post API return value: %s" % ret)

            self.addFirewallZoneByRest(zones={})
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnel_name)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




