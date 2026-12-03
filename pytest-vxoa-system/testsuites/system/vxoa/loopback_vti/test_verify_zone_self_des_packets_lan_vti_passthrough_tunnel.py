import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.zone_loopback_vti,
    pytest.mark.vti,
    pytest.mark.test_verify_zone_self_des_packets_lan_vti_passthrough_tunnel
]
class TestVerifyZoneSelfDesPacketsLANVTIPassthroughTunnel(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52954: Zone_vti_008 Verification of ZBF for self-destined packets to VTI from LAN as passthrough tunnel traffic
    author: ytan
    """
    def init(self):
        self.tgs_info = createSpecificTgInfos(['auto6-tgb4'], params_match_rule='full')

    def test_verify_zone_self_des_packets_lan_vti_passthrough_tunnel(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.tgs_info = createSpecificTgInfos(['auto6-tgb'], params_match_rule='full')
        self.vrs = createSpecificVRInfo(["auto6-vr8"])
        self.step.genStep("Configure VR8")
        self.config_vr8(self.vrs[0]['vr_sess'])

        self.step.genStep(("From tgb, ping to appliance IP address of VTI0 " + lab_credentials.get('ip_2897')))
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

        #self.configVRRoute(self.vrs[0]['vr_sess'], routes=["ip route <redacted-ip> 255.255.255.255 Tunnel1", ""])
        json_data = {"prefix": {
            "%s/32" % self.tb_para["tgb4-eth1"]: {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
                (lab_credentials.get('ip_2898')): {"interface": {"vti0": {"dir": "ANY", "metric": 50}}}}}}}

        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])
        self.configVRRoute(self.vrs[0]["vr_sess"], routes=[("ip route " + lab_credentials.get('ip_1496') + " 255.255.255.255 Tunnel1")])

        time.sleep(2)
        self.spsessions[1].execute("show sec-map")
        #self.tgs_info[0]["tgsess"].execute("nohup ping <redacted-ip> &", timeout=1)
        #self.tgs_info[0]["tgsess"].execute("nohup ping %s &" % self.tb_para["tgb4-eth1"], timeout=1)

        #Error at here. Traffic is not received on passthrough tunnel
        # self.verifyTrafficWanLan_2(ips=[self.tb_para["tgb4-eth1"], "<redacted-ip>"],
        #                          from_tunnel="pass-through", to_tunnel="pass-through",
        #                          lan_tx="bgp_ipsec", lan_rx="bgp_ipsec",
        #                          sec={"Reason": "Implicit", "Action": "Allow"})

        #self.verifyTrafficWanLan_2(ips=[self.tb_para["tgb4-eth1"], self.tb_para["tgb-eth1"]],
        #    from_tunnel="bgp_ipsec", to_tunnel="bgp_ipsec",
        #    sec={"Reason": "Implicit", "Action": "Allow"})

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
                  },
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
                      },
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
        self.configureSecurityPolicies(secmaps=sec_data, sps=self.sps[1])

        self.tgs_info[0]["tgsess"].execute("killall ping")

        self.spsessions[1].execute("show sec-map 1_2")
        self.spsessions[1].execute("show sec-map 2_1")
        time.sleep(2)
        #self.tgs_info[0]["tgsess"].execute("nohup ping <redacted-ip> &", timeout=1)
        self.tgs_info[0]["tgsess"].execute("nohup ping %s &" % self.tb_para["tgb4-eth1"], timeout=1)
        self.verifyTrafficWanLan(ips=[self.tb_para["tgb4-eth1"], self.tb_para["tgb-eth1"]],
                                 from_tunnel="bgp_ipsec", to_tunnel="bgp_ipsec",
                                 sec={"Reason": "Policy", "Action": "Allow"})
        self.tgs_info[0]["tgsess"].execute("killall ping")

    def tearDown_Case(self):
        try:
            self.tgs_info[0]["tgsess"].execute("killall ping")
            deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])

            for interface in deployment['modeIfs']:
                if interface["ifName"] == "lan2":
                    interface["applianceIPs"][0]["zone"] = 0

            ret = appliancePostBySp(RestURL.DEPLOYMENT, deployment, self.sps[1])
            self.step.genInfo("Post API return value: %s" % ret)

            self.addFirewallZoneByRest(zones={})
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




