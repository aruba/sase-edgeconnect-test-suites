import time

import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
import lab_credentials
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.zone_loopback_vti_zscaler,
    pytest.mark.vti_zscaler,
    pytest.mark.test_verify_zone_traffic_to_zscaler
]
class TestVerifyZoneTrafficToZscaler(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52976: Zone_vti_044 Verify ZBF on VTI traffic to ZScaler and vice versa
    author: ytan
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.vrs = []
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")

        self.sps = [ApMgmGlobals.getApplianceByIndex('1'), ApMgmGlobals.getApplianceByIndex('3')]

        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.spsession_shell = ApplianceSession(self.sps[0])
        applianceCliToShell(self.spsession_shell)

        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.beyond8210 = compareApplianceVersion(self.spsessions[1], (lab_credentials.get('ip_0368')))
        self.version = getApplianceVersion(self.spsessions[1], ret='full')

        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.tCli = TunnelsCli()
        deleteTunnel(self.spsessions)
        self.orig_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.tgs_info = createSpecificTgInfos(['3rd-IPsec-TG3'], params_match_rule='full')
        self.ipsec_tunnel_name = "ipsec_zscaler"

    def test_verify_zone_traffic_to_zscaler(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.step.genInfo("Configure firewall zone on gms")
        self.nextId_data = {"nextId": 1}
        postGmsRestSession(GmsRestURL.ZONES_NEXT_ID, self.nextId_data)
        self.addFirewallZoneByRest(
            zones={"1": {"name": "LAN_Zone"}, "2": {"name": "WAN_VTI_Zone"}, "3": {"name": "LAN_VTI_Zone"}, "4": {"name": "WAN_Zone"}})

        self.step.genStep("Create IPSec tunnel to zScaler from ecv1 over wan0 interface.")
        self.ike_auth = "sha1"
        self.ike_encryption = "aes128"
        self.ike_identifier_type = "address"
        self.ike_identifier = (lab_credentials.get('ip_2595'))
        self.ike_mode = "main"
        self.ipsec_auth = "sha1"
        self.ipsec_encryption = "null"
        self.createPtTunnel(sp_index=0)
        self.step.genInfo("Configure vti on ecvb")
        self.createVTIInterfaceCLI(self.spsessions[0], local_ip=(lab_credentials.get('ip_2884')), ipsec_tunnel=self.ipsec_tunnel_name,
                                   vti_interface="vti1", interface_type="wan", zone=2)
        self.verifyVTIInterface(self.spsessions[0], vti_interface="vti1", ip_address=(lab_credentials.get('ip_2884')))

        self.updateZoneForDeployment(self.sps[0], interface_name="wan0", zone_value=2)
        self.updateZoneForDeployment(self.sps[0], interface_name="wan1", zone_value=4)

        json_data = {"prefix": {
            (lab_credentials.get('ip_0385') + "/32") : {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
                self.tb_para["ecv1-wan0-gw"]: {"interface": {"vti1": {"dir": "ANY", "metric": 50}}}}}}}
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[0])
        time.sleep(60)

        self.step.genStep("Verify that traffic is from 'LAN_VTI_Zone' to 'WAN_Zone' and with security policy to allow it the traffic should be successful.")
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
                    "4_2": {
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
                    "2_4": {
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

        self.spsessions[0].execute("show sec-map 0_2")

        self.step.genStep(("From tgb3 ping to " + lab_credentials.get('ip_0385') + " (to zScaler) and verify the flows."))
        self.tgs_info[0]["tgsess"].execute(("nohup ping " + lab_credentials.get('ip_0385') + " &"))
        self.verifyTrafficWanLan(ips=[self.tb_para["TG3-eth1"], (lab_credentials.get('ip_0385'))],
                                 from_tunnel=self.ipsec_tunnel_name, to_tunnel=self.ipsec_tunnel_name,
                                 lan_tx="", lan_rx="",
                                 sec={"Action": "Allow", "Priority in Map": "10", "Map Name" : "0_2"}, other_app="no")
        self.step.genInfo("Check routing is expected.")
        self.verifyTrafficRouting(ips=[self.tb_para["TG3-eth1"], (lab_credentials.get('ip_0385'))], lan_routing="lan0", wan_routing=self.ipsec_tunnel_name, other_app="no")

        self.tgs_info[0]["tgsess"].execute("killall ping")

        self.spsessions[0].execute("show sec-map 4_2")

        self.spsession_shell.execute(("nohup ping " + lab_credentials.get('ip_0385') + " -I %s &") % self.tb_para["ecv1-wan1-ip"], timeout=2)

        self.step.genStep(("From tgb2 ping to " + lab_credentials.get('ip_0385') + " (to zScaler) and verify the flows."))


        self.step.genStep("Verify that traffic is from 'WAN_VTI_Zone' to 'WAN_Zone' and with security policy to allow it the traffic should be successful.")
        self.verifyTrafficWanLan(ips=[self.tb_para["ecv1-wan1-ip"], (lab_credentials.get('ip_0385'))],
                                 from_tunnel=self.ipsec_tunnel_name, to_tunnel=self.ipsec_tunnel_name,
                                 lan_tx="", lan_rx="",
                                 sec={"Action": "Allow", "Priority in Map": "10", "Map Name": "4_2"}, other_app="no")
        self.step.genInfo("Check routing is expected.")
        self.verifyTrafficRouting(ips=[self.tb_para["ecv1-wan1-ip"], (lab_credentials.get('ip_0385'))], lan_routing="wan1", wan_routing=self.ipsec_tunnel_name, other_app="no")
        self.spsession_shell.execute('killall ping')

    def createPtTunnel(self, sp_index=0):
        self.local_ip = self.tb_para['ecv1-wan0-ip']
        self.remote_ip = (lab_credentials.get('ip_2674'))
        self.ike_identifier_remote = (lab_credentials.get('ip_2595'))
        self.ike_preshared_key = lab_credentials.get('ipsec_psk')
        tunnel = {
              self.ipsec_tunnel_name: {
                "alias": self.ipsec_tunnel_name,
                "mode": "ipsec_ip",
                "source": self.local_ip,
                "destination": self.remote_ip,
                "peername": "",
                "admin": "up",
                "max_bw_auto": True,
                "max_bw": 4000,
                "nat_mode": "none",
                "ipsec_enable": True,
                "ipsec": {
                  "security": {
                    "ah": {
                      "algorithm": "sha1"
                    },
                    "esp": {
                      "algorithm": ""
                    }
                  },
                  "lifetime": 360,
                  "lifebytes": 0,
                  "pfs": True,
                  "pfsgroup": "2",
                  "ike_aalg": "sha1",
                  "ike_ealg": "default",
                  "ike_version": 1,
                  "dhgroup": "2",
                  "ike_lifetime": 360,
                  "dpd_delay": 30,
                  "dpd_retry": 5,
                  "id_type": "address",
                  "id_str": self.ike_identifier_remote,
                  "exchange_mode": "main",
                  "ike_id_local": self.ike_identifier_remote,
                  "ike_id_remote": ""
                },
                "ipsec_arc_window": "1024",
                "presharedkey": self.ike_preshared_key
              }
            }
        self.step.genInfo(str(tunnel))
        appliancePostBySp(RestURL.THIRD_PARTY_TUNNELS_CONFIG, tunnel, self.sps[sp_index])
        # if self.beyond820:
        #     self.spsessions[sp_index].execute("interface tunnel %s ipsec ike-version %s" % (self.ipsec_tunnel_name, self.ike_version))
        #     self.spsessions[sp_index].execute("interface tunnel %s ipsec ike-id-remote %s" % (self.ipsec_tunnel_name, self.ike_identifier_remote))
        self.spsessions[sp_index].execute("interface tunnel %s admin up" % self.ipsec_tunnel_name)


    def tearDown_Case(self):
        try:
            self.spsession_shell.execute("killall ping")
            self.spsession_shell.close()
            for i in range(len(self.tgs_info)):
                self.tgs_info[i]["tgsess"].execute("killall ping")

            ret = appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deployment, self.sps[0])
            self.step.genInfo("Post API return value: %s" % ret)

            self.addFirewallZoneByRest(zones={})
            self.deleteVTIInterfaceCLI(self.spsessions[0], vti_interface="vti1")
            self.deleteIpsecTunnelCLI(self.spsessions[0], tunnel_name=self.ipsec_tunnel_name)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




