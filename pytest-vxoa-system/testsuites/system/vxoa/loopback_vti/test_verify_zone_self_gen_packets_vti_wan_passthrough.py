import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.zone_loopback_vti,
    pytest.mark.loopback_vti_mini,
    pytest.mark.vti,
    pytest.mark.test_verify_zone_self_gen_packets_vti_wan_passthrough
]
class TestVerifyZoneSelfGenPacketsVTIWANPassthrough(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52955: Zone_vti_009 Verification of ZBF for self-gen packets from VTI to WAN as passthrough traffic
    author: ytan
    """
    def init(self):
        self.spsession_shell = ApplianceSession(self.sps[1])
        applianceCliToShell(self.spsession_shell)

    def test_verify_zone_self_gen_packets_vti_wan_passthrough(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.vrs = createSpecificVRInfo(["auto6-vr3"])
        self.step.genStep("Configure VR3")
        self.config_vr3(self.vrs[0]['vr_sess'])

        self.step.genStep(("From the appliance CLI ping to cisco VR3's G2 IP address %s with source as WAN VTI0's IP: " + lab_credentials.get('ip_2888')) % self.tb_para["VR3-G2"])
        self.step.genInfo("Configure firewall zone on gms")
        self.addFirewallZoneByRest(zones={"1": {"name": "WAN_Zone"}, "2": {"name": "WAN_VTI_Zone"}, "3": {"name": "WAN_VTI_Zone1"}})
        time.sleep(10)

        self.step.genInfo("Configure ipsec tunnel on ecvb")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec", s_ip=(lab_credentials.get('ip_1492')), d_ip=(lab_credentials.get('ip_1493')), key="ecorg")
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel="bgp_ipsec")

        self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
        self.step.genInfo("Configure vti on ecvb")
        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2888')), ipsec_tunnel="bgp_ipsec", vti_interface="vti0", interface_type="wan", zone=2)
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti0", ip_address=(lab_credentials.get('ip_2888')))

        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2889') + " -c 5"), timeout=10)
        time.sleep(10)
        val = self.before

        self.spsessions[1].execute("show tunnel bgp_ipsec ipsec sas")
        self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")

        self.step.genStep("Change subnet on VR3 for Tunnel1, so that for VR3 it is not directly connected")
        vr3_cmds = ["conf t", "interface Tunnel1", ("ip address " + lab_credentials.get('ip_2941') + " " + lab_credentials.get('ip_3160')), "exit"]
        self.config_vr(self.vrs[0]['vr_sess'], cmd_list=vr3_cmds)

        time.sleep(2)
        self.spsessions[1].execute("show sec-map")
        self.spsessions[1].execute("active-flows reset-all")
        self.spsession_shell.execute(("nohup ping %s -I " + lab_credentials.get('ip_2888') + " &") % self.tb_para["VR3-G2"], timeout=1)
        self.verifyTraffic(ips=[self.tb_para["VR3-G2"], (lab_credentials.get('ip_2888'))], from_tunnel="pass-through", to_tunnel="None", sec={"Action": "Deny"})

        self.step.genStep("Configure security policy to allow traffic from 'WAN_VTI_Zone' to 'WAN_Zone'")
        self.configVRRoute(self.vrs[0]['vr_sess'], routes=[("no ip route " + lab_credentials.get('ip_2888') + " 255.255.255.255 Tunnel1"), ("ip route " + lab_credentials.get('ip_2888') + " 255.255.255.255 " + lab_credentials.get('ip_1492'))])

        self.updateZoneForDeployment(self.sps[1], interface_name="wan0", zone_value=1)
        time.sleep(10)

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
                    },
                }
            },
            "options": {
                "merge": False,
                "templateApply": False
            }
        }
        self.configureSecurityPolicies(secmaps=sec_data, sps=self.sps[1])
        self.spsession_shell.execute('killall ping')
        self.spsessions[1].execute("show sec-map 2_1")
        self.spsessions[1].execute("active-flows reset-all")
        time.sleep(2)
        self.spsession_shell.execute(("nohup ping %s -I " + lab_credentials.get('ip_2888') + " &") % self.tb_para["VR3-G2"], timeout=1)

        #self.verifyTraffic(ips=[self.tb_para["VR3-G2"], "<redacted-ip>"],
        # from_tunnel="pass-through", to_tunnel="pass-through", sec={"Map Name": "2_1", "Action": "Allow"})
        self.verifyTraffic(ips=[self.tb_para["VR3-G2"], (lab_credentials.get('ip_2888'))],
            from_tunnel="pass-through", to_tunnel="Passthrough", sec={"Map Name": "2_1", "Action":
                "Allow"})
        self.spsession_shell.execute('killall ping')

        self.step.genStep("Repeat the tests with different Firewall Zone names on physical and VTI interfaces")
        self.createVTIInterfaceRestAPI(self.sps[1], local_ip=(lab_credentials.get('ip_2888')), ipsec_tunnel="bgp_ipsec", vti_interface="vti0", interface_type="wan", zone=3)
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
        time.sleep(10)
        self.configureSecurityPolicies(secmaps=sec_data, sps = self.sps[1])
        self.spsessions[1].execute("show sec-map 3_1")
        self.spsessions[1].execute("active-flows reset-all")
        self.spsession_shell.execute(("nohup ping %s -I " + lab_credentials.get('ip_2888') + " &") % self.tb_para["VR3-G2"], timeout=1)
        #self.verifyTraffic(ips=[self.tb_para["VR3-G2"], "<redacted-ip>"],
        # from_tunnel="pass-through", to_tunnel="pass-through", sec={"Map Name": "3_1",
        # "Action": "Allow"})
        self.verifyTraffic(ips=[self.tb_para["VR3-G2"], (lab_credentials.get('ip_2888'))],
        from_tunnel="pass-through", to_tunnel="Passthrough", sec={"Map Name": "3_1",
        "Action": "Allow"})
        self.spsession_shell.execute('killall ping')

    def tearDown_Case(self):
        try:
            self.step.genStep("Restore subnet on VR3")
            vr3_cmds = ["conf t", "interface Tunnel1", ("ip address " + lab_credentials.get('ip_2889') + " " + lab_credentials.get('ip_3160')), "exit"]
            self.config_vr(self.vrs[0]['vr_sess'], cmd_list=vr3_cmds)

            self.spsession_shell.execute('killall ping')
            deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])

            for interface in deployment['modeIfs']:
                if interface["ifName"] == "wan0":
                    interface["applianceIPs"][0]["zone"] = 0

            ret = appliancePostBySp(RestURL.DEPLOYMENT, deployment, self.sps[1])
            self.step.genInfo("Post API return value: %s" % ret)
            self.configVRRoute(self.vrs[0]['vr_sess'], routes=[("no ip route " + lab_credentials.get('ip_2888') + " 255.255.255.255 " + lab_credentials.get('ip_1492'))])

            self.addFirewallZoneByRest(zones={})
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec")
            self.spsession_shell.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
