import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.zone_loopback_vti,
    pytest.mark.vti,
    pytest.mark.test_verify_zone_self_des_packets_wan_vti_passthrough
]
class TestVerifyZoneSelfDesPacketsWANVTIPassthrough(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52957: Zone_vti_011 Verification of ZBF for self-destined packets to VTI from WAN as passthrough traffic
    author: ytan
    """
    def init(self):
        pass

    def test_verify_zone_self_des_packets_wan_vti_passthrough(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.vrs = createSpecificVRInfo(["auto6-vr3"])
        self.step.genStep("Configure VR3")
        self.config_vr3(self.vrs[0]['vr_sess'])

        self.step.genStep(("From cisco VR3's G2 interface ping to appliance WAN VTI0's IP: " + lab_credentials.get('ip_2888')))
        self.step.genInfo("Configure firewall zone on gms")
        self.addFirewallZoneByRest(zones={"1": {"name": "WAN_Zone"}, "2": {"name": "WAN_VTI_Zone"}, "3": {"name": "WAN_VTI_Zone1"}})
        time.sleep(10)

        self.step.genInfo("Configure ipsec tunnel on ecvb")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec", s_ip=(lab_credentials.get('ip_1492')), d_ip=(lab_credentials.get('ip_1493')), key="ecorg")
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel="bgp_ipsec")

        self.step.genInfo("Configure vti on ecvb")
        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2888')), ipsec_tunnel="bgp_ipsec", vti_interface="vti0", interface_type="wan", zone=2)
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti0", ip_address=(lab_credentials.get('ip_2888')))

        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2889') + " -c 5"), timeout=10)
        time.sleep(10)
        val = self.before

        self.spsessions[1].execute("show tunnel bgp_ipsec ipsec sas")
        self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")

        self.configVRRoute(self.vrs[0]['vr_sess'], routes=[("no ip route " + lab_credentials.get('ip_2888') + " 255.255.255.255 Tunnel1"), ("ip route " + lab_credentials.get('ip_2888') + " 255.255.255.255 " + lab_credentials.get('ip_1492'))])
        self.updateZoneForDeployment(self.sps[1], interface_name="wan0", zone_value=1)

        time.sleep(2)

        self.spsessions[0].execute("active-flows reset-all")
        self.spsessions[1].execute("active-flows reset-all")

        self.spsessions[1].execute("show sec-map")
        self.vrs[0]['vr_sess'].execute(("ping " + lab_credentials.get('ip_2888') + " repeat 10"), timeout=1)

        self.verifyTraffic_2(ips=[self.tb_para["VR3-G2"], (lab_credentials.get('ip_2888'))], from_tunnel="None", to_tunnel="through", sec={"Action": "Deny"})

        self.spsessions[1].execute("active-flows reset-all")

        self.step.genStep("Configure 'security policy' to allow traffic from 'WAN_Zone' to 'WAN_VTI_Zone'")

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
        self.configureSecurityPolicies(secmaps=sec_data, sps=self.sps[1])

        self.vrs[0]['vr_sess'].execute("\003")
        self.spsessions[1].execute("show sec-map 1_2")
        self.spsessions[1].execute("active-flows reset-all")

        time.sleep(5)
        self.vrs[0]['vr_sess'].execute(("ping " + lab_credentials.get('ip_2888') + " repeat 100"), timeout=1)
        self.verifyTraffic(ips=[self.tb_para["VR3-G2"], (lab_credentials.get('ip_2888'))], from_tunnel="through", to_tunnel="through", sec={"Action": "Allow", "Map Name": "1_2", "Priority in Map": "10"})

        self.spsessions[1].execute("active-flows reset-all")

        self.step.genStep("Repeat the tests with different Firewall Zone names on physical and VTI interfaces")
        self.createVTIInterfaceRestAPI(self.sps[1], local_ip=(lab_credentials.get('ip_2888')), ipsec_tunnel="bgp_ipsec", vti_interface="vti0", interface_type="wan", zone=3)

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
        self.configureSecurityPolicies(secmaps=sec_data, sps = self.sps[1])
        self.spsessions[1].execute("show sec-map 1_3")
        self.spsessions[1].execute("active-flows reset-all")
        time.sleep(5)
        self.vrs[0]['vr_sess'].execute(("ping " + lab_credentials.get('ip_2888') + " repeat 100"), timeout=1)
        self.verifyTraffic(ips=[self.tb_para["VR3-G2"], (lab_credentials.get('ip_2888'))], from_tunnel="through", to_tunnel="through", sec={"Action": "Allow", "Map Name": "1_3", "Priority in Map": "10"})
        self.vrs[0]['vr_sess'].execute('\003')

    def tearDown_Case(self):
        try:
            self.vrs[0]['vr_sess'].execute('\003')
            self.configVRRoute(self.vrs[0]['vr_sess'], routes=[("no ip route " + lab_credentials.get('ip_2884') + " 255.255.255.255 " + lab_credentials.get('ip_1492'))])

            deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])

            for interface in deployment['modeIfs']:
                if interface["ifName"] == "wan0":
                    interface["applianceIPs"][0]["zone"] = 0

            ret = appliancePostBySp(RestURL.DEPLOYMENT, deployment, self.sps[1])
            self.step.genInfo("Post API return value: %s" % ret)

            self.addFirewallZoneByRest(zones={})
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




