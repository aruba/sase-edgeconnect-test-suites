import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.zone_loopback_vti,
    pytest.mark.vti,
    pytest.mark.test_verify_zone_self_des_packets_lan_vti_subinterface_passthrough
]
class TestVerifyZoneSelfDesPacketsLANVTISubInterfacePassthrough(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52961: Zone_vti_015 Verification of ZBF for self-destined packets to VTI from LAN sub-interface as passthrough traffic
    author: ytan
    """
    def init(self):
        self.orig_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.ipsec_tunnel_name = "bgp_ipsec1"

        self.vr6_vlan_ip = (lab_credentials.get('ip_1530'))
        self.ecvb_lan1_vlan_ip = (lab_credentials.get('ip_1529'))

        self.lan0_vlan_id = 103

        self.vrs = createSpecificVRInfo(["auto6-vr6"])
        self.step.genStep("Configure VR6")
        self.config_vr6(self.vrs[0]['vr_sess'])
        self.tgs_info = createSpecificTgInfos(['auto6-tgb'], params_match_rule='full')
        self.configVLANOnVR(self.vrs[0]["vr_sess"], num=1, start=103, interface_name="GigabitEthernet1")

    def test_verify_zone_self_des_packets_lan_vti_subinterface_passthrough(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        vr6_config = """
        !VR6 ipsec tunnel configuration for vlan
        crypto isakmp key ecorg address <redacted-ip>
        crypto isakmp profile ecvb-lan1-1
           keyring default
           self-identity address
           match identity address <redacted-ip> 255.255.255.255
        !
        crypto ipsec profile VTI66
         set security-association lifetime seconds 21600
         set transform-set strong strong1
         set isakmp-profile ecvb-lan1-1
         responder-only
         set pfs group2
        !
        interface Tunnel66
         description VTI-ecvb-lan1-1
         ip address <redacted-ip> 255.255.255.0
         tunnel source <redacted-ip>
         tunnel mode ipsec ipv4
         tunnel destination <redacted-ip>
         tunnel protection ipsec profile VTI66
        """
        logging.info("Config being applied on VR6: \n%s" % vr6_config)
        vr6_cmds = ["conf t"]
        for line in vr6_config.splitlines():
            vr6_cmds.append(line)
        vr6_cmds.append("end")
        self.config_vr(self.vrs[0]['vr_sess'], cmd_list=vr6_cmds)

        self.step.genStep("From tgb, ping the appliance VTI")
        self.step.genInfo("Configure firewall zone on gms")
        self.addFirewallZoneByRest(zones={"1": {"name": "LAN_Zone"}, "2": {"name": "LAN_VTI_Zone"}, "3": {"name": "LAN_VTI_Zone1"}})
        time.sleep(10)

        restData = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.configureSubInterfaceVLANId(restData, interface_name="lan1", vlan_ip=self.ecvb_lan1_vlan_ip, vlan_id=self.lan0_vlan_id, next_hop=self.vr6_vlan_ip, sps=self.sps[1])
        time.sleep(2)

        self.step.genInfo("Configure ipsec tunnel on ecvb")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnel_name, s_ip=self.ecvb_lan1_vlan_ip, d_ip=self.vr6_vlan_ip, key="ecorg")
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel=self.ipsec_tunnel_name)

        self.step.genInfo("Configure vti on ecvb")
        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2944')), ipsec_tunnel=self.ipsec_tunnel_name, vti_interface="vti0", interface_type="lan", zone=2)
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti0", ip_address=(lab_credentials.get('ip_2944')))

        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2945') + " -c 5"), timeout=10)
        time.sleep(10)
        val = self.before

        self.spsessions[1].execute("show tunnel %s ipsec sas" % self.ipsec_tunnel_name)
        self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel66")

        time.sleep(20)
        self.spsessions[1].execute("show sec-map")
        self.tgs_info[0]["tgsess"].execute(("nohup ping " + lab_credentials.get('ip_2944') + " &"))
        self.verifyTraffic_2(ips=[self.tb_para["tgb-eth1"], (lab_credentials.get('ip_2944'))], from_tunnel="None", to_tunnel="through", sec={"Reason": "Implicit", "Action": "Deny"})
        self.step.genStep("Configure 'security policy' to allow traffic from 'LAN_ Zone' to 'LAN_VTI_Zone'")
        self.updateZoneForDeployment(self.sps[1], interface_name="lan0", zone_value=1)

        if self.beyond9460:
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
        self.configureSecurityPolicies(secmaps=sec_data, sps = self.sps[1])
        self.configureSecurityPolicies(secmaps=sec_data, sps=self.sps[0])

        self.spsessions[1].execute("show sec-map 1_2")
        self.tgs_info[0]["tgsess"].execute("killall ping")
        time.sleep(2)
        self.tgs_info[0]["tgsess"].execute(("nohup ping " + lab_credentials.get('ip_2944') + " &"))
        self.verifyTraffic(ips=[self.tb_para["tgb-eth1"], (lab_credentials.get('ip_2944'))], from_tunnel="pass-through", to_tunnel="pass-through", sec={"Map Name": "1_2", "Priority in Map": "10", "Action": "Allow"})
        self.tgs_info[0]["tgsess"].execute("killall ping")

        self.step.genStep("Repeat the tests with different Firewall Zone names on physical and VTI interfaces")
        self.createVTIInterfaceRestAPI(self.sps[1], local_ip=(lab_credentials.get('ip_2944')), ipsec_tunnel=self.ipsec_tunnel_name, vti_interface="vti0", interface_type="lan", zone=3)
        if self.beyond9460:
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
        self.tgs_info[0]["tgsess"].execute(("nohup ping " + lab_credentials.get('ip_2944') + " &"))
        self.verifyTraffic(ips=[self.tb_para["tgb-eth1"], (lab_credentials.get('ip_2944'))], from_tunnel="pass-through", to_tunnel="pass-through", sec={"Map Name": "1_3", "Priority in Map": "10", "Action": "Allow"})
        self.tgs_info[0]["tgsess"].execute("killall ping")

    def tearDown_Case(self):
        try:
            self.unConfigVLANOnVR(self.vrs[0]["vr_sess"], num=1, start=103, interface_name="GigabitEthernet1")
            ret = appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deployment, self.sps[1])
            self.step.genInfo("Post API return value: %s" % ret)

            self.addFirewallZoneByRest(zones={})
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnel_name)
            vr6_unconfig = """
            no interface tunnel66
            no crypto ipsec profile VTI66
            no crypto isakmp profile ecvb-lan1-1
            no crypto isakmp key ecorg address <redacted-ip>
            """
            logging.info("Unconfigure VR6: \n%s" % vr6_unconfig)
            vr6_cmds = ["conf t"]
            for line in vr6_unconfig.splitlines():
                vr6_cmds.append(line)
            vr6_cmds.append("end")
            self.config_vr(self.vrs[0]['vr_sess'], cmd_list=vr6_cmds)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




