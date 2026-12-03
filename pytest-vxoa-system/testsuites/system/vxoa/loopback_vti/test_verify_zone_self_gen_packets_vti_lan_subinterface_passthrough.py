import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.zone_loopback_vti,
    pytest.mark.vti,
    pytest.mark.test_verify_zone_self_gen_packets_vti_lan_subinterface_passthrough
]
class TestVerifyZoneSelfGenPacketsVTILANSubInterfacePassthrough(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52959: Zone_vti_013 Verification of ZBF for self-gen packets from VTI to LAN sub-interface as passthrough traffic
    author: ytan
    """
    def init(self):
        self.restoreInterfaces([self.spsessions[1]], [self.sps[1]])
        time.sleep(2)
        self.orig_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.spsession_shell = ApplianceSession(self.sps[1])
        applianceCliToShell(self.spsession_shell)
        self.ipsec_tunnel_name = "bgp_ipsec1"

        self.tgs_info = createSpecificTgInfos(['auto6-tgb'], params_match_rule='full')
        self.vr8_vlan_ip = (lab_credentials.get('ip_1562'))
        self.ecvb_lan2_vlan_ip = (lab_credentials.get('ip_1561'))
        self.tgb_vlan_ip = (lab_credentials.get('ip_1564'))
        self.ecvb_lan0_vlan_ip = (lab_credentials.get('ip_1563'))

        self.lan2_vlan_id = 201
        self.lan0_vlan_id = 202

        self.tgs_info[0]["tgsess"].execute("ip link add link eth1 name eth1.%d type vlan id %d" % (self.lan0_vlan_id, self.lan0_vlan_id))
        self.tgs_info[0]["tgsess"].execute(("ifconfig eth1.%d %s netmask 255.255.255.0") % (self.lan0_vlan_id, self.tgb_vlan_ip))
        self.tgs_info[0]["tgsess"].execute(("ip route add " + lab_credentials.get('ip_2949') + " via %s dev eth1.%d") % (self.ecvb_lan0_vlan_ip, self.lan0_vlan_id))

        self.vrs = createSpecificVRInfo(["auto6-vr8"])
        self.configVLANOnVR(self.vrs[0]["vr_sess"], num=1, start=201, interface_name="GigabitEthernet1")

    def test_verify_zone_self_gen_packets_vti_lan_subinterface_passthrough(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        vr8_config = """
        !VR8 ipsec tunnel configuration for vlan
        crypto isakmp key ecorg address <redacted-ip>
        crypto isakmp profile ecvb-lan2-1
           keyring default
           self-identity address
           match identity address <redacted-ip> 255.255.255.255
        !
        crypto ipsec profile VTI88
         set security-association lifetime seconds 21600
         set transform-set strong strong1
         set isakmp-profile ecvb-lan2-1
        !
         interface Tunnel88
         description VTI-ecvb-lan2-1
         ip address <redacted-ip> 255.255.255.0
         tunnel source <redacted-ip>
         tunnel mode ipsec ipv4
         tunnel destination <redacted-ip>
         tunnel protection ipsec profile VTI88
        """
        logging.info("Config being applied on vr8: \n%s" % vr8_config)
        vr8_cmds = ["conf t"]
        for line in vr8_config.splitlines():
            vr8_cmds.append(line)
        vr8_cmds.append("end")
        self.config_vr(self.vrs[0]['vr_sess'], cmd_list=vr8_cmds)

        op = self.vrs[0]['vr_sess'].execute("show run | sec crypto")

        self.step.genInfo("show run sec crypto : %s" % op)

        self.step.genStep(("From the appliance CLI, ping to tgb's eth1.202 sub interface IP with source as 'VTI88' address i.e. " + lab_credentials.get('ip_2949')))
        self.step.genInfo("Configure firewall zone on gms")
        self.addFirewallZoneByRest(zones={"1": {"name": "LAN_Zone"}, "2": {"name": "LAN_VTI_Zone"}, "3": {"name": "LAN_VTI_Zone1"}})
        time.sleep(10)

        restData = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.configureSubInterfaceVLANId(restData, interface_name="lan2", vlan_ip=self.ecvb_lan2_vlan_ip, vlan_id=self.lan2_vlan_id, next_hop="", sps=self.sps[1])
        time.sleep(2)
        restData = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.configureSubInterfaceVLANId(restData, interface_name="lan0", vlan_ip=self.ecvb_lan0_vlan_ip, vlan_id=self.lan0_vlan_id, next_hop="", sps=self.sps[1])

        self.step.genInfo("Configure ipsec tunnel on ecvb")

        self.configVRRoute(self.vrs[0]['vr_sess'], routes=["interface Tunnel88", "no shutdown"])

        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnel_name, s_ip=self.ecvb_lan2_vlan_ip, d_ip=self.vr8_vlan_ip, key="ecorg")
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel=self.ipsec_tunnel_name)

        self.step.genInfo("Configure vti on ecvb")
        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2949')), ipsec_tunnel=self.ipsec_tunnel_name, vti_interface="vti0", interface_type="lan", zone=2)
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti0", ip_address=(lab_credentials.get('ip_2949')))

        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2950') + " -c 5"), timeout=10)
        time.sleep(10)
        val = self.before

        self.spsessions[1].execute("show tunnel %s ipsec sas" % self.ipsec_tunnel_name)
        self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel88")

        self.spsession_shell.execute('killall ping')
        self.spsessions[1].execute("active-flows reset-all")
        time.sleep(2)
        self.spsessions[1].execute("show sec-map")
        self.spsession_shell.execute(("nohup ping %s -I " + lab_credentials.get('ip_2949') + " &") % self.tgb_vlan_ip, timeout=1)
        self.verifyTraffic(ips=[self.tgb_vlan_ip, (lab_credentials.get('ip_2949'))], from_tunnel="pass-through", to_tunnel="None")
        self.step.genStep("Configure 'security policy' to allow traffic from 'LAN_VTI_Zone' to 'LAN_Zone'")
        self.updateZoneForDeployment(self.sps[1], interface_name="lan0.202", zone_value=1)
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
        self.configureSecurityPolicies(secmaps=sec_data, sps = self.sps[1])
        self.spsession_shell.execute('killall ping')
        self.spsessions[1].execute("active-flows reset-all")
        self.spsessions[1].execute("show sec-map 2_1")
        time.sleep(2)
        self.spsession_shell.execute(("nohup ping %s -I " + lab_credentials.get('ip_2949') + " &") % self.tgb_vlan_ip, timeout=1)
        if self.beyond9460:
            self.verifyTraffic(ips=[self.tgb_vlan_ip, (lab_credentials.get('ip_2949'))], from_tunnel="through", to_tunnel="through", sec={"Map Name": "LAN_VTI_Zone to LAN_Zone (2_1)"})
        else:
            self.verifyTraffic(ips=[self.tgb_vlan_ip, (lab_credentials.get('ip_2949'))], from_tunnel="through", to_tunnel="through", sec={"Map Name": "2_1"})
        self.spsession_shell.execute('killall ping')
        self.spsessions[1].execute("active-flows reset-all")

        self.step.genStep("Repeat the tests with different Firewall Zone names on physical and VTI interfaces")
        self.createVTIInterfaceRestAPI(self.sps[1], local_ip=(lab_credentials.get('ip_2949')), ipsec_tunnel=self.ipsec_tunnel_name, vti_interface="vti0", interface_type="lan", zone=3)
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
        self.spsession_shell.execute(("nohup ping %s -I " + lab_credentials.get('ip_2949') + " &") % self.tgb_vlan_ip, timeout=1)
        if self.beyond9460:
            self.verifyTraffic(ips=[self.tgb_vlan_ip, (lab_credentials.get('ip_2949'))], from_tunnel="through", to_tunnel="through", sec={"Map Name": "LAN_VTI_Zone1 to LAN_Zone (3_1)"})
        else:
            self.verifyTraffic(ips=[self.tgb_vlan_ip, (lab_credentials.get('ip_2949'))], from_tunnel="through", to_tunnel="through", sec={"Map Name": "3_1"})
        self.spsession_shell.execute('killall ping')

    def restoreInterfaces(self, spsessions, sps):
        """
        Restore interfaces on both appliances with init config
        spsessions: sessions for both appliances
        sp: nodes info for both appliances
        """
        for i,spsession in enumerate(spsessions):
            cmds = [x for x in sps[i]['init_script'].split('\r\n') if 'system router' in x or 'system routing' in x]
            list(map(lambda x: spsession.execute('no system router rtr%s' % x), list(range(1,7))))
            list(map(lambda x: spsession.execute(x), cmds))
            spsession.execute('write memory')

    def tearDown_Case(self):
        try:
            ret = appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deployment, self.sps[1])
            self.step.genInfo("Post API return value: %s" % ret)
            self.spsession_shell.execute('killall ping')
            self.spsession_shell.close()
            self.unConfigVLANOnVR(self.vrs[0]["vr_sess"], num=1, start=201, interface_name="GigabitEthernet1")
            self.tgs_info[0]["tgsess"].execute("ip link del eth1.%d" % self.lan0_vlan_id)

            self.addFirewallZoneByRest(zones={})
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnel_name)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




