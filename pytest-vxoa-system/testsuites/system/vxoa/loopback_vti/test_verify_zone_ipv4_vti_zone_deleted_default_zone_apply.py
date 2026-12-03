import lab_credentials
import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.zone_loopback_vti,
    pytest.mark.vti,
    pytest.mark.test_verify_zone_ipv4_vti_zone_deleted_default_zone_apply
]
class TestVerifyZoneIPV4WANVTIZoneDeletedDefaultZoneApply(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52972: Zone_vti_035 Verify that when IPv4 VTI associated Zone is deleted from cli/orchestrator the default zone is applied for the VTI traffic
    author: ytan
    Not finished: https://jira.example.com/browse/VXOA-52471
    """
    def init(self):
        self.tCli = TunnelsCli()
        deleteTunnel(self.spsessions)
        self.orig_deployment = [applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0]), applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])]
        self.tgs_info = createSpecificTgInfos(['auto6-tga2', 'auto6-tgb3'], params_match_rule='full')
        self.ipsec_tunnel_name1 = "bgp_ipsec1"
        self.ipsec_tunnel_name2 = "bgp_ipsec2"
        self.vrs = createSpecificVRInfo(["auto6-vr5", "auto6-vr7"])
        self.configVRDisablePaging(self.vrs[0]["vr_sess"])
        self.configVRDisablePaging(self.vrs[1]["vr_sess"])
        self.step.genStep("Configure VR5")
        self.config_vr5(self.vrs[0]['vr_sess'])
        self.step.genStep("Configure VR7")
        self.config_vr7(self.vrs[1]['vr_sess'])

        self.configVRRoute(self.vrs[0]['vr_sess'], routes=[("ip route " + lab_credentials.get('ip_1505') + " 255.255.255.255 Tunnel1")])
        self.configVRRoute(self.vrs[1]['vr_sess'], routes=[("ip route " + lab_credentials.get('ip_1521') + " 255.255.255.255 Tunnel1")])
        self.spsessions[0].execute(("system router rtr3 ip " + lab_credentials.get('ip_1511') + " label 1"))
        self.spsessions[0].execute(("system router rtr4 ip " + lab_credentials.get('ip_1517') + " label 2"))
        self.spsessions[1].execute(("system router rtr5 ip " + lab_credentials.get('ip_1492') + " label 1"))
        self.spsessions[1].execute(("system router rtr6 ip " + lab_credentials.get('ip_1497') + " label 2"))
        self.createOverlay()
        for spsession in self.spsessions:
            spsession.execute("system auto-subnet add-local-lan enable")
            spsession.execute("system auto-subnet segment 0 add-local-lan enable")
            spsession.execute("system auto-subnet add-local-wan enable")
            spsession.execute("system auto-subnet segment 0 add-local-wan enable")
            spsession.execute("rtmap default_rtmap_to_subsh 65505 match matchstr src_proto:local")
            spsession.execute("rtmap default_rtmap_to_subsh 65505 set setstr action:permit")

    def test_verify_zone_ipv4_vti_zone_deleted_default_zone_apply(self):
        self.systemLoopbackVTITemp()

    def createOverlay(self):
        self.ol_name = "yotan_ol"
        self.acl_name = "yotan_acl"
        for spsession in self.spsessions:
            spsession.execute("no access-list %s" % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)

        overlay_data = {"name": self.ol_name, "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
                        "match": {"acl": self.acl_name},
                        "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                        "wanPorts": {"primary": ["1"], "backup": []},
                        "bondingPolicy": 2,
                        "useBackupOnBrownout": False, "trafficClass": "1",
                        "tunnelUsagePolicy": {},
                        "boostTraffic": False, "overlayFallbackOption": "1", "lanDscp": "trust-lan",
                        "wanDscp": "be",
                        "internetPolicy": {"policyList": ["local_breakout"],
                                           "localBreakout": {"backup": [], "primary": ["2"]}}}
        self.ol_id = self.gmsrest.addOverlay(overlay_data)
        time.sleep(10)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.tCli.verifyTunnelsUpCount(self.spsessions[1], max_tun=2, loops=60, interval=10)

    def systemLoopbackVTITemp(self):
        self.step.genStep("From TGs initiate traffic on LAN and WAN interfaces and verify the traffic flows for Zones")

        self.step.genInfo("Configure firewall zone on gms")
        self.addFirewallZoneByRest(zones={"1": {"name": "LAN_Zone"}, "2": {"name": "WAN_VTI_Zone"}, "3": {"name": "LAN_VTI_Zone"}, "4": {"name": "WAN_Zone"}})
        time.sleep(10)

        self.step.genInfo("Configure ipsec tunnel on ecva/ecvb")
        self.createIpsecTunnelCLI(self.spsessions[0], tunnel_name=self.ipsec_tunnel_name1, s_ip=(lab_credentials.get('ip_1519')), d_ip=(lab_credentials.get('ip_1520')), key="ecorg")
        time.sleep(60)
        self.verifyIpsecTunnelUp(self.spsessions[0], tunnel=self.ipsec_tunnel_name1)
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnel_name2, s_ip=(lab_credentials.get('ip_1503')), d_ip=(lab_credentials.get('ip_1504')), key="ecorg")
        time.sleep(60)
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel=self.ipsec_tunnel_name2)

        self.step.genInfo("Configure vti on ecva/ecvb")
        self.createVTIInterfaceCLI(self.spsessions[0], local_ip=(lab_credentials.get('ip_2956')), ipsec_tunnel=self.ipsec_tunnel_name1, vti_interface="vti1", interface_type="lan", zone=3)
        self.verifyVTIInterface(self.spsessions[0], vti_interface="vti1", ip_address=(lab_credentials.get('ip_2956')))
        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2895')), ipsec_tunnel=self.ipsec_tunnel_name2, vti_interface="vti2", interface_type="wan", zone=2)
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti2", ip_address=(lab_credentials.get('ip_2895')))

        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2892') + " -c 5"))
        time.sleep(10)
        val = self.before
        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2896') + " -c 5"))
        time.sleep(10)
        val = self.before

        self.spsessions[1].execute("show tunnel %s ipsec sas" % self.ipsec_tunnel_name1)
        self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")

        self.spsessions[1].execute("show tunnel %s ipsec sas" % self.ipsec_tunnel_name2)
        self.vrs[1]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[1]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")

        self.updateZoneForDeployment(self.sps[0], interface_name="lan1", zone_value=1)
        self.updateZoneForDeployment(self.sps[1], interface_name="wan2", zone_value=4)

        json_data = {"prefix": {
            "%s/32" % self.tb_para["tga2-eth1"]: {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
                (lab_credentials.get('ip_2957')): {"interface": {"vti1": {"dir": "ANY", "metric": 50}}}}}}}
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[0])

        json_data = {"prefix": {
            "%s/32" % self.tb_para["tgb3-eth1"]: {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
                (lab_credentials.get('ip_2896')): {"interface": {"vti2": {"dir": "ANY", "metric": 50}}}}}}}
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])

        self.step.genStep("Verify that with security policy for allowing traffic from 'WAN_VTI_Zone' to 'LAN_VTI_Zone', the traffic is successful.")

        self.step.genStep("Configure 'security policy' to allow traffic from 'WAN_VTI_Zone' to 'LAN_VTI_Zone'")

        if self.beyond9460:
            sec_data = {
                  "data": {
                    "map1": {
                      "3_0": {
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
                        "0_3": {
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
                        "0_2": {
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
                        "2_0": {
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
                        "3_0": {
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
                        "0_3": {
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
                        "0_2": {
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
                        "2_0": {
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
        self.configureSecurityPolicies(secmaps=sec_data, sps=self.sps[0])
        self.configureSecurityPolicies(secmaps=sec_data, sps=self.sps[1])

        self.spsessions[1].execute("show sec-map 0_3")

        self.tgs_info[0]["tgsess"].execute("killall ping")
        self.spsessions[0].execute("active-flows reset-all")
        self.spsessions[1].execute("active-flows reset-all")

        self.tgs_info[0]["tgsess"].execute("nohup ping %s &" % self.tb_para["tgb3-eth1"])

        self.verifyTrafficWanLan(ips=[self.tb_para["tga2-eth1"], self.tb_para["tgb3-eth1"]],
                                 from_tunnel=self.ol_name, to_tunnel="None",
                                 lan_tx="", lan_rx="",
                                 sec={"Action": "Deny"},other_app='no')

        self.step.genStep("From the Orchestrator delete the firewall zones and verify the flows")
        self.addFirewallZoneByRest(zones={})
        time.sleep(120)
        output = self.spsessions[1].execute("show sec-map 0_3")
        assert_true("Unknown Security" in output)

        self.tgs_info[1]["tgsess"].execute("killall ping")
        self.spsessions[0].execute("active-flows reset-all")
        self.spsessions[1].execute("active-flows reset-all")

        self.tgs_info[0]["tgsess"].execute("nohup ping %s &" % self.tb_para["tgb3-eth1"])
        #redo
        """
        self.verifyTrafficWanLan(ips=[self.tb_para["tga2-eth1"], self.tb_para["tgb3-eth1"]],
                                 from_tunnel=self.ol_name, to_tunnel="None",
                                 lan_tx="", lan_rx="",
                                 sec={"Action": "Deny"})
        """

        self.verifyTrafficWanLan_2(ips=[self.tb_para["tga2-eth1"], self.tb_para["tgb3-eth1"]],
                                 from_tunnel=self.ol_name, to_tunnel=self.ol_name,
                                 lan_tx="", lan_rx="",
                                 sec={"Action": "Allow", "Priority in Map": "10"})
        self.step.genInfo("Check routing is expected.")
        self.verifyTrafficRouting(ips=[self.tb_para["tga2-eth1"], self.tb_para["tgb3-eth1"]], lan_routing="HAIRPIN1", wan_routing=self.ol_name)
        self.verifyTrafficRouting(ips=[self.tb_para["tga2-eth1"], self.tb_para["tgb3-eth1"]], lan_routing="HAIRPIN2", wan_routing=self.ipsec_tunnel_name2)

        self.step.genStep("Verify the appliance stability")
        # self.tgs_info[0]["tgsess"].execute("killall ping")
        self.tgs_info[1]["tgsess"].execute("killall ping")

    def tearDown_Case(self):
        try:
            for i in range(2):
                self.tgs_info[i]["tgsess"].execute("killall ping")
            self.configVRRoute(self.vrs[0]['vr_sess'], routes=[("no ip route " + lab_credentials.get('ip_1505') + " 255.255.255.255 Tunnel1")])
            self.configVRRoute(self.vrs[1]['vr_sess'], routes=[("no ip route " + lab_credentials.get('ip_1521') + " 255.255.255.255 Tunnel1")])

            ret = appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deployment[0], self.sps[0])
            ret = appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deployment[1], self.sps[1])
            self.step.genInfo("Post API return value: %s" % ret)

            self.addFirewallZoneByRest(zones={})
            self.deleteVTIInterfaceCLI(self.spsessions[0], vti_interface="vti1")
            self.deleteIpsecTunnelCLI(self.spsessions[0], tunnel_name=self.ipsec_tunnel_name1)
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti2")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnel_name2)
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




