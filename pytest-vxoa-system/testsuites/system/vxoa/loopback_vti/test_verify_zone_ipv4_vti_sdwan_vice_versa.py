import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.zone_loopback_vti,
    pytest.mark.vti,
    pytest.mark.test_verify_zone_ipv4_vti_sdwan_vice_versa
]
class TestVerifyZoneIPV4VTISDWANViceVersa(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52967: Zone_vti_025 Verify ZBF for IPv4 traffic from VTI to SD-WAN and vice versa
    author: ytan
    """
    def init(self):
        deleteTunnel(self.spsessions)
        self.orig_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.tgs_info = createSpecificTgInfos(['auto6-tga', 'auto6-tgb2'], params_match_rule='full')
        self.ipsec_tunnel_name = "bgp_ipsec"
        self.vrs = createSpecificVRInfo(["auto6-vr6"])
        self.configVRDisablePaging(self.vrs[0]["vr_sess"])
        self.step.genStep("Configure VR6")
        self.config_vr6(self.vrs[0]['vr_sess'])
        self.configVRRoute(self.vrs[0]['vr_sess'], routes=[("ip route " + lab_credentials.get('ip_1515') + " 255.255.255.255 Tunnel1")])
        json_data = {"prefix": {
            "%s/32" % self.tb_para["tgb2-eth1"]: {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
                (lab_credentials.get('ip_2894')): {"interface": {"vti0": {"dir": "ANY", "metric": 50}}}}}}}
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])

    def test_verify_zone_ipv4_vti_sdwan_vice_versa(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.step.genStep("Create SP tunnel between 'ecva' and 'ecvb' with advertisement enabled for LAN and WAN subnets.")
        self.createTunnels(self.spsessions, [[(lab_credentials.get('ip_1517')), (lab_credentials.get('ip_1497'))]], "udp")
        for spsession in self.spsessions:
            spsession.execute("system auto-subnet add-local-lan enable")
            spsession.execute("system auto-subnet segment 0 add-local-lan enable")
            spsession.execute("system auto-subnet add-local-wan enable")
            spsession.execute("system auto-subnet segment 0 add-local-wan enable")

        for spsession in self.spsessions:
            spsession.execute("rtmap default_rtmap_to_subsh 65505 match matchstr src_proto:local")
            spsession.execute("rtmap default_rtmap_to_subsh 65505 set setstr action:permit")

        self.step.genStep("From tga IP (connected to LAN0 of ecva) ping 'tgb2' IP, connected on lan1 of ecvb")
        self.step.genInfo("Configure firewall zone on gms")
        self.addFirewallZoneByRest(zones={"1": {"name": "LAN_Zone"}, "2": {"name": "LAN_VTI_Zone"}, "3": {"name": "LAN_VTI_Zone1"}})
        time.sleep(10)

        self.step.genInfo("Configure ipsec tunnel on ecvb")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnel_name, s_ip=(lab_credentials.get('ip_1499')), d_ip=(lab_credentials.get('ip_1500')), key="ecorg")
        time.sleep(60)
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel=self.ipsec_tunnel_name)

        self.step.genInfo("Configure vti on ecvb")
        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2893')), ipsec_tunnel=self.ipsec_tunnel_name, vti_interface="vti0", interface_type="lan", zone=2)
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti0", ip_address=(lab_credentials.get('ip_2893')))

        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2894') + " -c 5"), timeout=10)
        time.sleep(10)
        val = self.before

        self.spsessions[1].execute("show tunnel %s ipsec sas" % self.ipsec_tunnel_name)
        self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")

        self.updateZoneForDeployment(self.sps[1], interface_name="lan1", zone_value=1)

        self.step.genStep("Configure 'security policy' to allow traffic from default to 'LAN_VTI_Zone'")

        if self.beyond9460:

            sec_data = {
                  "data": {
                    "map1": {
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
                                    # "gms_marked": False,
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
                                    # "gms_marked": False,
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
        self.configureSecurityPolicies(secmaps=sec_data, sps=self.sps[0])
        time.sleep(60)

        self.tgs_info[0]["tgsess"].execute("killall ping")
        self.spsessions[1].execute("show sec-map 0_2")

        #lan_tx should be ipsec tunnel name, bug not fixed
        self.tgs_info[0]["tgsess"].execute("nohup ping %s &" % self.tb_para["tgb2-eth1"], timeout=1)

        # lan_tx should be ipsec tunnel name, bug not fixed
        self.verifyTrafficWanLan(ips=[self.tb_para["tga-eth1"], self.tb_para["tgb2-eth1"]],
                                 from_tunnel=self.tunnel_names[1][0], to_tunnel=self.tunnel_names[1][0],
                                 lan_tx=self.ipsec_tunnel_name, lan_rx=self.ipsec_tunnel_name,
                                 sec={"Action": "Allow", "Map Name": "0_2"})

        self.tgs_info[0]["tgsess"].execute("killall ping")
        self.tgs_info[1]["tgsess"].execute("nohup ping %s &" % self.tb_para["tga-eth1"], timeout=1)

        # lan_tx should be ipsec tunnel name, bug not fixed
        self.verifyTrafficWanLan(ips=[self.tb_para["tga-eth1"], self.tb_para["tgb2-eth1"]],
                                 from_tunnel=self.tunnel_names[1][0], to_tunnel=self.tunnel_names[1][0],
                                 lan_tx=self.ipsec_tunnel_name, lan_rx=self.ipsec_tunnel_name,
                                 sec={"Action": "Allow", "Map Name": "2_0"})

        self.tgs_info[1]["tgsess"].execute("killall ping")

    def tearDown_Case(self):
        try:
            for i in range(2):
                self.tgs_info[i]["tgsess"].execute("killall ping")
            self.configVRRoute(self.vrs[0]['vr_sess'], routes=[("no ip route " + lab_credentials.get('ip_1515') + " 255.255.255.255 Tunnel1")])
            deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])

            for interface in deployment['modeIfs']:
                if interface["ifName"] == "lan1":
                    interface["applianceIPs"][0]["zone"] = 0

            ret = appliancePostBySp(RestURL.DEPLOYMENT, deployment, self.sps[1])
            self.step.genInfo("Post API return value: %s" % ret)

            self.addFirewallZoneByRest(zones={})
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnel_name)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




