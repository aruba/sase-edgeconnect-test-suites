import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.zone_loopback_vti,
    pytest.mark.vti,
    pytest.mark.test_verify_zone_self_gen_packets_vti_wan_subinterface_passthrough
]
class TestVerifyZoneSelfGenPacketsVTIWANSubInterfacePassthrough(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52963: Zone_vti_017 Verification of ZBF for self-gen packets from VTI to WAN sub-interface as passthrough traffic
    author: ytan
    """
    def init(self):
        self.orig_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.spsession_shell = ApplianceSession(self.sps[1])
        applianceCliToShell(self.spsession_shell)
        self.ipsec_tunnel_name = "bgp_ipsec1"

        self.vr3_vlan_ip = (lab_credentials.get('ip_1530'))
        self.ecvb_wan0_vlan_ip = (lab_credentials.get('ip_1529'))

        self.wan0_vlan_id = 103

        self.vrs = createSpecificVRInfo(["auto6-vr3"])
        self.configVLANOnVR(self.vrs[0]["vr_sess"], num=1, start=103, interface_name="GigabitEthernet2")

    def test_verify_zone_self_gen_packets_vti_wan_subinterface_passthrough(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        vr3_config = """
        !VR3 ipsec tunnel configuration for vlan
        crypto isakmp key ecorg address <redacted-ip>
        crypto isakmp profile ecvb-wan0-1
           keyring default
           self-identity address
           match identity address <redacted-ip> 255.255.255.255
        !
        crypto ipsec profile VTI33
         set security-association lifetime seconds 21600
         set transform-set strong strong1
         set isakmp-profile ecvb-wan0-1
        !
        interface Tunnel33
         description VTI-ecvb-wan0-1
         ip address <redacted-ip> 255.255.255.0
         tunnel source <redacted-ip>
         tunnel mode ipsec ipv4
         tunnel destination <redacted-ip>
         tunnel protection ipsec profile VTI33
        """
        logging.info("Config being applied on vr3: \n%s" % vr3_config)
        vr3_cmds = ["conf t"]
        for line in vr3_config.splitlines():
            vr3_cmds.append(line)
        vr3_cmds.append("end")
        self.config_vr(self.vrs[0]['vr_sess'], cmd_list=vr3_cmds)

        self.step.genStep(("From the appliance CLI, ping to Cisco VR3 G2.103 sub interface IP with source as 'VTI33 ddress i.e. " + lab_credentials.get('ip_2942')))
        self.step.genInfo("Configure firewall zone on gms")
        self.addFirewallZoneByRest(zones={"1": {"name": "WAN_Zone"}, "2": {"name": "WAN_VTI_Zone"}, "3": {"name": "WAN_VTI_Zone1"}})
        time.sleep(10)

        restData = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.configureSubInterfaceVLANId(restData, interface_name="wan0", vlan_ip=self.ecvb_wan0_vlan_ip, vlan_id=self.wan0_vlan_id, next_hop=self.vr3_vlan_ip, sps=self.sps[1])
        time.sleep(2)

        self.step.genInfo("Configure ipsec tunnel on ecvb")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnel_name, s_ip=self.ecvb_wan0_vlan_ip, d_ip=self.vr3_vlan_ip, key="ecorg")
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel=self.ipsec_tunnel_name)

        self.step.genInfo("Configure vti on ecvb")
        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2942')), ipsec_tunnel=self.ipsec_tunnel_name, vti_interface="vti0", interface_type="wan", zone=2)
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti0", ip_address=(lab_credentials.get('ip_2942')))

        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2943') + " -c 5"), timeout=10)
        time.sleep(10)
        val = self.before

        self.spsessions[1].execute("show tunnel %s ipsec sas" % self.ipsec_tunnel_name)
        self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel33")

        self.spsession_shell.execute('killall ping')
        time.sleep(2)
        self.spsessions[1].execute("active-flows reset-all")
        time.sleep(2)
        self.spsessions[1].execute("show sec-map")
        self.spsession_shell.execute(("nohup ping %s -I " + lab_credentials.get('ip_2942') + " &") % self.vr3_vlan_ip, timeout=1)
        self.verifyTraffic_2(ips=[self.vr3_vlan_ip, (lab_credentials.get('ip_2942'))], from_tunnel="through", to_tunnel="None", sec={"Reason": "Implicit", "Action": "Deny"})
        self.step.genStep("Configure 'security policy' to allow traffic from 'WAN_VTI_Zone' to 'WAN_Zone'")
        self.updateZoneForDeployment(self.sps[1], interface_name="wan0.103", zone_value=1)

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
        self.spsession_shell.execute('killall ping')
        time.sleep(2)
        self.spsessions[1].execute("active-flows reset-all")
        self.configVRRoute(self.vrs[0]['vr_sess'], routes=[("no ip route " + lab_credentials.get('ip_2942') + " 255.255.255.255 Tunnel1"), ("ip route " + lab_credentials.get('ip_2942') + " 255.255.255.255 " + lab_credentials.get('ip_1529'))])
        self.spsessions[1].execute("show sec-map 2_1")
        time.sleep(2)
        self.spsession_shell.execute(("nohup ping %s -I " + lab_credentials.get('ip_2942') + " &") % self.vr3_vlan_ip, timeout=1)
        if self.beyond9460:
            self.verifyTraffic(ips=[self.vr3_vlan_ip, (lab_credentials.get('ip_2942'))], from_tunnel="through", to_tunnel="through", sec={"Map Name": "WAN_VTI_Zone to WAN_Zone (2_1)", "Priority in Map": "10", "Action": "Allow"})
        else:
            self.verifyTraffic(ips=[self.vr3_vlan_ip, (lab_credentials.get('ip_2942'))], from_tunnel="through", to_tunnel="through", sec={"Map Name": "2_1", "Priority in Map": "10", "Action": "Allow"})
        self.spsession_shell.execute('killall ping')

        self.step.genStep("Repeat the tests with different Firewall Zone names on physical and VTI interfaces")
        self.createVTIInterfaceRestAPI(self.sps[1], local_ip=(lab_credentials.get('ip_2942')), ipsec_tunnel=self.ipsec_tunnel_name, vti_interface="vti0", interface_type="wan", zone=3)

        if self.beyond9460:
            sec_data = {
                "data": {
                    "map1": {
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
        self.spsessions[1].execute("show sec-map 3_1")
        self.spsession_shell.execute('killall ping')
        self.spsessions[1].execute("active-flows reset-all")
        time.sleep(2)
        self.spsession_shell.execute(("nohup ping %s -I " + lab_credentials.get('ip_2942') + " &") % self.vr3_vlan_ip, timeout=1)

        if self.beyond9460:
            self.verifyTraffic(ips=[self.vr3_vlan_ip, (lab_credentials.get('ip_2942'))], from_tunnel="through", to_tunnel="through", sec={"Map Name": "WAN_VTI_Zone1 to WAN_Zone (3_1)", "Priority in Map": "10", "Action": "Allow"})

        else:
            self.verifyTraffic(ips=[self.vr3_vlan_ip, (lab_credentials.get('ip_2942'))], from_tunnel="through", to_tunnel="through", sec={"Map Name": "3_1", "Priority in Map": "10", "Action": "Allow"})
        self.spsession_shell.execute('killall ping')
        self.spsessions[1].execute("active-flows reset-all")

    def tearDown_Case(self):
        try:
            self.spsession_shell.execute('killall ping')
            self.unConfigVLANOnVR(self.vrs[0]["vr_sess"], num=1, start=103, interface_name="GigabitEthernet2")
            ret = appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deployment, self.sps[1])
            self.step.genInfo("Post API return value: %s" % ret)

            self.addFirewallZoneByRest(zones={})
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnel_name)
            self.spsession_shell.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




