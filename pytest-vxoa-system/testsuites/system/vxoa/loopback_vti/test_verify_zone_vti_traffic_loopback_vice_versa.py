import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.zone_loopback_vti,
    pytest.mark.loopback,
    pytest.mark.test_verify_zone_vti_traffic_loopback_vice_versa
]
class TestVerifyZoneVTITrafficLoopbackViceVersa(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52975: Zone_vti_043 Verify ZBF on VTI traffic through Loopback interface and vice versa
    author: ytan
    """
    def init(self):
        self.ipsec_tunnel_name = "ipsec_vr6"
        deleteTunnel(self.spsessions)
        self.vrs = createSpecificVRInfo(["auto6-vr6"])
        self.step.genStep("Configure VR6")
        self.config_vr6(self.vrs[0]['vr_sess'])

    def test_verify_zone_vti_traffic_loopback_vice_versa(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.step.genInfo("Configure firewall zone on gms")
        self.addFirewallZoneByRest(zones={"1": {"name": "LAN_VTI_Zone"}, "2": {"name": "LAN_LO_Zone"}})
        time.sleep(10)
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
                        },
                    }
                },
                "options": {
                    "merge": False,
                    "templateApply": False
                }
            }
        time.sleep(60)
        self.configureSecurityPolicies(secmaps=sec_data, sps=self.sps[1])

        self.step.genStep("Configure loopback interface on Cisco VR6 and ECVB")
        self.createLoopbackInterface(self.spsessions[1], interface_name='lo2', ip_address=(lab_credentials.get('ip_0013')), netmask=('255.255.255.0'), zone=2)
        time.sleep(2)
        self.config_Loopback_VR(self.vrs[0]["vr_sess"])

        self.step.genInfo("Configure ip route to vr loopback on appliance")
        self.spsessions[1].execute(("subnet " + lab_credentials.get('ip_2509') + "/32 segment Default nexthop " + lab_credentials.get('ip_2893') + " interface vti1"))

        self.step.genInfo("Configure ipsec tunnel on VR6 and ecvb")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnel_name, s_ip=(lab_credentials.get('ip_1499')), d_ip=(lab_credentials.get('ip_1500')), key="ecorg")
        time.sleep(60)
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel=self.ipsec_tunnel_name)

        self.step.genInfo("Configure vti on ecva/ecvb")
        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2893')), ipsec_tunnel=self.ipsec_tunnel_name,
                                   vti_interface="vti1", interface_type="lan", zone=1)
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti1", ip_address=(lab_credentials.get('ip_2893')))

        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2894') + " -c 5"), timeout=10)
        time.sleep(10)
        val = self.before

        self.spsessions[1].execute("show tunnel %s ipsec sas" % self.ipsec_tunnel_name)
        self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")

        self.step.genStep("Configure BGP between Cisco VR8 and ECVB")
        self.configBGPVR(self.vrs[0]['vr_sess'], neighbor=(lab_credentials.get('ip_0013')), asn=20, remote_asn=20)

        self.configVRRoute(self.vrs[0]['vr_sess'], routes=[("ip route " + lab_credentials.get('ip_0013') + " 255.255.255.255 Tunnel1")])

        self.configBGPAppliance(self.spsessions[1], router_id=(lab_credentials.get('ip_0013')), neighbor=(lab_credentials.get('ip_2509')), asn=20, remote_asn=20, vti_interface="lo2")

        time.sleep(20)
        self.step.genStep(("Check BGP peer state, local IP vti interface IP " + lab_credentials.get('ip_0013')))
        output = ""
        num = 0
        for i in range(50):
            logging.info("Iteration: %s/50; Interval: 5 seconds" % (i+1))
            output = self.spsessions[1].execute("show bgp neighbors")
            num = 0
            if "Established" in output:
                lines = output.splitlines()
                for line in lines:
                    if (lab_credentials.get('ip_0013')) in line and (lab_credentials.get('ip_2509')) in line and "Established" in line:
                        num = num + 1
                    if num == 1:
                        break
            if num == 1:
                break
            else:
                time.sleep(5)

        assert_true(num == 1, "Not all neighbors connected")

        self.step.genInfo("Check flow is expected.")
        self.verifyTrafficWanLan_2(ips=[(lab_credentials.get('ip_0013')), (lab_credentials.get('ip_2509'))],
                                 from_tunnel=self.ipsec_tunnel_name, to_tunnel=self.ipsec_tunnel_name,
                                 lan_tx="through", lan_rx="",
                                 sec={"Action": "Allow", "Priority in Map": "10", "Map Name": "LAN_LO_Zone to LAN_VTI_Zone (2_1)"}, val='179')

    def config_Loopback_VR(self, vrsession):
        # interface Loopback0
        # ip address <redacted-ip> 255.255.255.0
        loopback_cli = ["conf t", "no interface Loopback0", "interface Loopback0", ("ip address " + lab_credentials.get('ip_2509') + " 255.255.255.0"), "end", "write"]
        for x in loopback_cli:
            vrsession.execute(x)

    def tearDown_Case(self):
        try:
            self.deleteLoopbackInterface(self.spsessions[1], interface_name='lo2')
            self.unconfig_Loopback_VR(self.vrs[0]['vr_sess'])
            self.configVRRoute(self.vrs[0]['vr_sess'], routes=[("no ip route " + lab_credentials.get('ip_0013') + " 255.255.255.255 Tunnel1")])
            self.unconfigBGPVR(self.vrs[0]['vr_sess'], asn=20)
            self.unconfigBGPAppliance(self.spsessions[1])
            self.addFirewallZoneByRest(zones={})
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti1")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnel_name)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




