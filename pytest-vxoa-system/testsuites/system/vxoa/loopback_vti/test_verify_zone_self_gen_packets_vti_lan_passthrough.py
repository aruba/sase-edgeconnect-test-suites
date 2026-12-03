import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.zone_loopback_vti,
    pytest.mark.loopback_vti_mini,
    pytest.mark.vti,
    pytest.mark.test_verify_zone_self_gen_packets_vti_lan_passthrough
]
class TestVerifyZoneSelfGenPacketsVTILANPassthrough(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52951: Zone_vti_005 Verification of ZBF for self-gen packets from VTI to LAN as passthrough traffic
    author: ytan
    """
    def init(self):
        self.spsession_shell = ApplianceSession(self.sps[1])
        applianceCliToShell(self.spsession_shell)

    def test_verify_zone_self_gen_packets_vti_lan_passthrough(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.vrs = createSpecificVRInfo(["auto6-vr8"])
        self.step.genStep("Configure VR8")
        self.config_vr8(self.vrs[0]['vr_sess'])

        self.step.genStep(("From the appliance CLI, ping to tgb (connected on Lan0 of appliance) with source as 'VTI0' address i.e. " + lab_credentials.get('ip_2897')))
        self.step.genInfo("Configure firewall zone on gms")
        self.addFirewallZoneByRest(zones={"1": {"name": "LAN_Zone"}, "2": {"name": "LAN_VTI_Zone"}, "3": {"name": "LAN_VTI_Zone1"}})
        time.sleep(10)

        self.step.genInfo("Configure ipsec tunnel on ecvb")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec", s_ip=(lab_credentials.get('ip_1506')), d_ip=(lab_credentials.get('ip_1507')), key="ecorg")
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel="bgp_ipsec")

        self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")        
        self.step.genInfo("Configure vti on ecvb")
        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2897')), ipsec_tunnel="bgp_ipsec", vti_interface="vti0", interface_type="lan", zone=2)
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti0", ip_address=(lab_credentials.get('ip_2897')))

        time.sleep(20)
        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2898') + " -c 5"), timeout=10)
        time.sleep(10)
        val = self.before

        self.spsessions[1].execute("show tunnel bgp_ipsec ipsec sas")
        self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")

        self.spsession_shell.execute('killall ping')
        time.sleep(20)
        self.spsessions[1].execute("show sec-map")
        self.spsession_shell.execute(("nohup ping %s -I " + lab_credentials.get('ip_2897') + " &") % self.tb_para["tgb-eth1"], timeout=1)
        self.verifyTraffic(ips=[self.tb_para["tgb-eth1"], (lab_credentials.get('ip_2897'))], from_tunnel="pass-through", to_tunnel="None")
        self.step.genStep("Configure 'security policy' to allow traffic from 'LAN_VTI_Zone' to 'LAN_Zone'")
        self.updateZoneForDeployment(self.sps[1], interface_name="lan0", zone_value=1)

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
        self.configureSecurityPolicies(secmaps=sec_data, sps = self.sps[0])

        self.spsession_shell.execute('killall ping')
        self.spsessions[1].execute("show sec-map 2_1")
        time.sleep(2)
        self.spsession_shell.execute(("nohup ping %s -I " + lab_credentials.get('ip_2897') + " &") % self.tb_para["tgb-eth1"], timeout=1)
        self.verifyTraffic(ips=[self.tb_para["tgb-eth1"], (lab_credentials.get('ip_2897'))],
                           from_tunnel="pass-through", to_tunnel="Passthrough", sec={"Map Name":
                                                                                        "2_1"})
        self.spsession_shell.execute('killall ping')

        self.step.genStep("Repeat the tests with different Firewall Zone names on physical and VTI interfaces")
        self.createVTIInterfaceRestAPI(self.sps[1], local_ip=(lab_credentials.get('ip_2897')), ipsec_tunnel="bgp_ipsec", vti_interface="vti0", interface_type="lan", zone=3)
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
        self.configureSecurityPolicies(secmaps=sec_data, sps = self.sps[1])
        self.configureSecurityPolicies(secmaps=sec_data, sps = self.sps[0])

        self.spsessions[1].execute("show sec-map 3_1")
        self.spsession_shell.execute(("nohup ping %s -I " + lab_credentials.get('ip_2897') + " &") % self.tb_para["tgb-eth1"], timeout=1)
        # self.verifyTraffic(ips=[self.tb_para["tgb-eth1"], "<redacted-ip>"], from_tunnel="pass-through",
        #                    to_tunnel="pass-through", sec={"Map Name": "2_1"})
        self.verifyTraffic(ips=[self.tb_para["tgb-eth1"], (lab_credentials.get('ip_2897'))],
                           from_tunnel="pass-through", to_tunnel="Passthrough", sec={"Map Name":
                                                                                      "3_1"})
        self.spsession_shell.execute('killall ping')

    def tearDown_Case(self):
        try:
            sec_data={}
            self.configureSecurityPolicies(secmaps=sec_data, sps=self.sps[1])
            self.configureSecurityPolicies(secmaps=sec_data, sps=self.sps[0])
            self.spsession_shell.execute('killall ping')
            deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])

            for interface in deployment['modeIfs']:
                if interface["ifName"] == "lan0":
                    interface["applianceIPs"][0]["zone"] = 0

            ret = appliancePostBySp(RestURL.DEPLOYMENT, deployment, self.sps[1])
            self.step.genInfo("Post API return value: %s" % ret)

            self.addFirewallZoneByRest(zones={})
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec")
            self.spsession_shell.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
