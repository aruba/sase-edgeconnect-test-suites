import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.zone_loopback_vti,
    pytest.mark.vti,
    pytest.mark.test_verify_zone_self_des_packets_lan_vti_passthrough
]
class TestVerifyZoneSelfDesPacketsLANVTIPassthrough(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52953: Zone_vti_007 Verification of ZBF for self-destined packets to VTI from LAN as passthrough traffic
    author: ytan
    """
    def init(self):
        self.tgs_info = createSpecificTgInfos(['auto6-tgb'], params_match_rule='full')
        self.vrs = createSpecificVRInfo(["auto6-vr8"])
        self.step.genStep("Configure VR8")
        self.config_vr8(self.vrs[0]['vr_sess'])

    def test_verify_zone_self_des_packets_lan_vti_passthrough(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.step.genStep(("From tgb ping to appliance IP address of VTI0: " + lab_credentials.get('ip_2897')))
        self.step.genInfo("Configure firewall zone on gms")
        self.addFirewallZoneByRest(zones={"1": {"name": "LAN_Zone"}, "2": {"name": "LAN_VTI_Zone"}, "3": {"name": "LAN_VTI_Zone1"}})
        time.sleep(10)

        self.step.genInfo("Configure ipsec tunnel on ecvb")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec", s_ip=(lab_credentials.get('ip_1506')), d_ip=(lab_credentials.get('ip_1507')), key="ecorg")
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel="bgp_ipsec")

        self.step.genInfo("Configure vti on ecvb")
        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2897')), ipsec_tunnel="bgp_ipsec", vti_interface="vti0", interface_type="lan", zone=2)
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti0", ip_address=(lab_credentials.get('ip_2897')))

        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2898') + " -c 5"), timeout=10)
        time.sleep(10)
        val = self.before

        self.spsessions[1].execute("show tunnel bgp_ipsec ipsec sas")
        self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")

        self.updateZoneForDeployment(self.sps[1], interface_name="lan0", zone_value=1)

        time.sleep(2)
        self.spsessions[1].execute("show sec-map")
        #self.verifyVTIInterface(self.spsessions[1], vti_interface="vti0", ip_address="<redacted-ip>")
        self.tgs_info[0]["tgsess"].execute(("nohup ping " + lab_credentials.get('ip_2897') + " &"), timeout=1)
        # Below verification was commented with comment: Error at here. Traffic go to ipsec tunnel instead of pass-through;
        # Uncommented it, as it was passing below check
        self.verifyTraffic_2(ips=[self.tb_para["tgb-eth1"], (lab_credentials.get('ip_2897'))], from_tunnel="None", to_tunnel="through", sec={"Action": "Deny"})

        self.step.genStep("Configure 'security policy' to allow traffic from 'LAN_VTI_Zone' to 'LAN_Zone'")

        sec_data = {
              "data": {
                "map1": {
                  "1_2": {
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
        time.sleep(2)
        self.spsessions[1].execute("active-flows reset-all")
        self.spsessions[1].execute("show sec-map 1_2")
        time.sleep(2)
        self.tgs_info[0]["tgsess"].execute(("nohup ping " + lab_credentials.get('ip_2897') + " &"), timeout=1)
        self.verifyTraffic(ips=[self.tb_para["tgb-eth1"], (lab_credentials.get('ip_2897'))], from_tunnel="through", to_tunnel="through", sec={"Action": "Allow"})
        self.tgs_info[0]["tgsess"].execute("killall ping")

        self.step.genStep("Repeat the tests with different Firewall Zone names on physical and VTI interfaces")
        self.createVTIInterfaceRestAPI(self.sps[1], local_ip=(lab_credentials.get('ip_2897')), ipsec_tunnel="bgp_ipsec", vti_interface="vti0", interface_type="lan", zone=3)
        sec_data = {
              "data": {
                "map1": {
                  "1_3": {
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
                    "3_1": {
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
        self.spsessions[1].execute("show sec-map 1_3")
        self.tgs_info[0]["tgsess"].execute(("nohup ping " + lab_credentials.get('ip_2897') + " &"), timeout=1)
        self.verifyTraffic(ips=[self.tb_para["tgb-eth1"], (lab_credentials.get('ip_2897'))], from_tunnel="through", to_tunnel="through", sec={"Action": "Allow"})
        self.tgs_info[0]["tgsess"].execute("killall ping")
        self.spsessions[1].execute("active-flows reset-all")

    def tearDown_Case(self):
        try:
            deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])

            for interface in deployment['modeIfs']:
                if interface["ifName"] == "lan0":
                    interface["applianceIPs"][0]["zone"] = 0

            ret = appliancePostBySp(RestURL.DEPLOYMENT, deployment, self.sps[1])
            self.step.genInfo("Post API return value: %s" % ret)

            self.addFirewallZoneByRest(zones={})
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




