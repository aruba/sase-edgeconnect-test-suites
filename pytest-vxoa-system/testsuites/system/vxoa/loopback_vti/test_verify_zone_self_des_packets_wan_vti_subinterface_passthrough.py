import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.zone_loopback_vti,
    pytest.mark.vti,
    pytest.mark.test_verify_zone_self_des_packets_wan_vti_subinterface_passthrough
]
class TestVerifyZoneSelfDesPacketsWANVTISubInterfacePassthrough(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52965: Zone_vti_019 Verification of ZBF for self-destined packets to VTI from WAN sub-interface as passthrough traffic
    author: ytan
    """
    def init(self):
        self.orig_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.ipsec_tunnel_name = "bgp_ipsec1"

        self.vr3_vlan_ip = (lab_credentials.get('ip_1530'))
        self.ecvb_wan0_vlan_ip = (lab_credentials.get('ip_1529'))

        self.wan0_vlan_id = 103

        self.vrs = createSpecificVRInfo(["auto6-vr3"])
        self.step.genStep("Configure VR3")
        self.config_vr3(self.vrs[0]['vr_sess'])
        self.configVLANOnVR(self.vrs[0]["vr_sess"], num=1, start=103, interface_name="GigabitEthernet2")

    def test_verify_zone_self_des_packets_wan_vti_subinterface_passthrough(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        vr3_config = """
        !vr3 ipsec tunnel configuration for vlan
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
         responder-only
         set pfs group2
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

        self.step.genStep("From VR3's G2.103 sub interface ping appliance VTI33 IP address")
        self.step.genInfo("Configure firewall zone on gms")
        self.addFirewallZoneByRest(zones={"1": {"name": "WAN_Zone"}, "2": {"name": "WAN_VTI_Zone"}, "3": {"name": "WAN_VTI_Zone1"}})
        time.sleep(10)

        restData = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.configureSubInterfaceVLANId(restData, interface_name="wan0", vlan_ip=self.ecvb_wan0_vlan_ip, vlan_id=self.wan0_vlan_id, next_hop=self.vr3_vlan_ip, sps=self.sps[1])
        time.sleep(2)

        self.step.genInfo("Configure ipsec tunnel on ecvb")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnel_name, s_ip=self.ecvb_wan0_vlan_ip, d_ip=self.vr3_vlan_ip, key="ecorg")
        time.sleep(60)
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

        time.sleep(2)
        self.spsessions[1].execute("show sec-map")
        self.configVRRoute(self.vrs[0]['vr_sess'], routes=[("no ip route " + lab_credentials.get('ip_2942') + " 255.255.255.255 Tunnel1"),
                                                           ("ip route " + lab_credentials.get('ip_2942') + " 255.255.255.255 " + lab_credentials.get('ip_1529'))])
        self.vrs[0]['vr_sess'].execute(("ping " + lab_credentials.get('ip_2942') + " repeat 10"), timeout=1)
        self.verifyTraffic_2(ips=[self.vr3_vlan_ip, (lab_credentials.get('ip_2942'))], from_tunnel="", to_tunnel="through", sec={"Reason": "Implicit", "Action": "Deny"})
        self.step.genStep("Configure 'security policy' to allow traffic from 'WAN_Zone' to 'WAN_VTI_Zone'")
        self.updateZoneForDeployment(self.sps[1], interface_name="wan0.103", zone_value=1)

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
                        }
                    }
                },
                "options": {
                    "merge": False,
                    "templateApply": False
                }
            }
        self.configureSecurityPolicies(secmaps=sec_data, sps = self.sps[1])
        self.vrs[0]['vr_sess'].execute('\003')

        self.spsessions[1].execute("show sec-map 1_2")
        time.sleep(2)
        self.vrs[0]['vr_sess'].execute(("ping " + lab_credentials.get('ip_2942') + " repeat 50"), timeout=1)
        self.verifyTraffic(ips=[self.vr3_vlan_ip, (lab_credentials.get('ip_2942'))], from_tunnel="pass-through", to_tunnel="pass-through", sec={"Map Name": "1_2", "Priority in Map": "10", "Action": "Allow"})
        self.vrs[0]['vr_sess'].execute('\003')

        self.step.genStep("Repeat the tests with different Firewall Zone names on physical and VTI interfaces")
        self.createVTIInterfaceRestAPI(self.sps[1], local_ip=(lab_credentials.get('ip_2942')), ipsec_tunnel=self.ipsec_tunnel_name, vti_interface="vti0", interface_type="wan", zone=3)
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
        self.configureSecurityPolicies(secmaps=sec_data, sps = self.sps[1])
        self.spsessions[1].execute("show sec-map 1_3")
        self.vrs[0]['vr_sess'].execute(("ping " + lab_credentials.get('ip_2942') + " repeat 50"), timeout=1)
        self.verifyTraffic(ips=[self.vr3_vlan_ip, (lab_credentials.get('ip_2942'))], from_tunnel="pass-through", to_tunnel="pass-through", sec={"Map Name": "1_3", "Priority in Map": "10", "Action": "Allow"})
        self.vrs[0]['vr_sess'].execute('\003')

    def tearDown_Case(self):
        try:
            self.configVRRoute(self.vrs[0]['vr_sess'], routes=[("no ip route " + lab_credentials.get('ip_2942') + " 255.255.255.255 " + lab_credentials.get('ip_1529'))])
            self.unConfigVLANOnVR(self.vrs[0]["vr_sess"], num=1, start=103, interface_name="GigabitEthernet2")
            ret = appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deployment, self.sps[1])
            self.step.genInfo("Post API return value: %s" % ret)

            self.addFirewallZoneByRest(zones={})
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnel_name)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




