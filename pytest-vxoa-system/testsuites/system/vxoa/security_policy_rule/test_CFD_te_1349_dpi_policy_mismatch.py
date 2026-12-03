import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *
from api.common.appliancerestsession import RestURL
from api.common.appliancerestsession import appliancePostBySp
from api.common.gmsrestsession import *
import time

pytestmark = [
    pytest.mark.security_policy_rule_check,
    pytest.mark.test_CFD_te_1349_dpi_policy_mismatch
]
class test_CFD_te_1349_dpi_policy_mismatch(unittest.TestCase):
    """
    VXOA-77495: TE-1349: Security policy deny : Policy-DPI app mismatch

    author: nikhitha
    Feature Name: Security Policy
    Support From: <redacted-ip>+

    Test Steps:
        1. Create a Firewall Protection Profile on the appliance
        2. Create a loopback Pool
        3. Configure a DNS Proxy Policy
        4. Create a Security Policy with the Match Criteria as the Application - Dns
        5. Login to TG and send Traffic Flow to the internet via appliance
        6. Retrieve Flow information and verify if the Dns flows are passing

    """


    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.sps = ApMgmGlobals.getallAppliance()
        self.app_sess = self.sps[2]
        self.tg_names = ['autovrfhp-tgc1','autovrfhp-tgc2']
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.ecvc_lan1 = self.tb_para['ecvc-lan1-ip']
        self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        self.tgc2_mgmt = self.tgs[1]["mgmt_addr"]
        self.tgc2_def_gw = (lab_credentials.get('ip_2192'))
        self.gms_beyond_9600 = compareVersion(getGmsRestSession(GmsRestURL.GMSSERVER_BRIEFINFO)['release'], '9.6.0')

    def test_CFD_te_1349_dpi_policy_mismatch(self):
        self.step.genStep("Create a Firewall Protection Profile on the appliance")
        protection_profile_data = {
          "profiles": [
            {
              "profile_name": "Profile1",
              "enable": True,
              "discard_non_syn_tcp": False,
              "dpi_app_verify": True,
              "is_asymmetric": False,
              "spoof_check": False,
              "strict_3way_tcp": False,
              "ftp_bounce_attack": True,
              "ftp_fake_client_attack": True,
              "icmp_verify": True,
              "rst_verify": True,
              "share_committed_burst": True,
              "udp_verify": True
            }
          ],
          "profileMaps": [
            {
              "zone_id": 0,
              "profile_name": "Profile1",
              "stats_export": True
            }
          ]
        }
        appliancePostBySp(RestURL.FPP_PROTECTION_PROFILES, protection_profile_data, self.app_sess)
        self.step.genInfo("Protection Profile created")

        self.step.genStep("Create a loopback Pool")
        if self.gms_beyond_9600:
            loopback_data = {
                "0": {
                    "ipv4": {
                        "loopbackPool": (lab_credentials.get('ip_1381') + "/24"),
                        "interfaces": {
                            "20000": {
                                "mgmtIp": False,
                                "label": "",
                                "zone": 0
                            }
                        },
                        "regionSettings": {}
                    }
                }
            }
        else:
            loopback_data = {
             "0": {
                "loopbackPool": (lab_credentials.get('ip_1381') + "/24"),
                "interfaces": {
                  "20000": {
                    "mgmtIp": False,
                    "label": "",
                    "zone": 0
                  }
                },
                "regionSettings": {}
          }
          }

        postGmsRestSession(GmsRestURL.LOOPBACK_ORCH, loopback_data)
        time.sleep(10)
        self.step.genInfo("Loopback pool created")

        self.step.genStep("Configure a DNS Proxy Policy")
        dns_proxy_data = {
          "0": {
            "active": "map1",
            "domaingroup": {
              "group_A": {
                "self": "group_A",
                "domains": "*.na.corp"
              }
            },
            "enable": True,
            "interface": "lo20000",
            "map": {
              "map1": {
                "prio": {
                  "10": {
                    "self": 10,
                    "comment": "",
                    "gms_marked": False,
                    "match": "domain_group:group_A",
                    "set": "profile_name:profile_A"
                  },
                  "20": {
                    "comment": "",
                    "gms_marked": False,
                    "match": "any",
                    "set": "profile_name:profile_B"
                  }
                }
              }
            },
            "mode": 1,
            "profile": {
              "profile_A": {
                "caching": "on",
                "servers": (lab_credentials.get('ip_0842'))
              },
              "profile_B": {
                "caching": "on",
                "servers": (lab_credentials.get('ip_0385'))
              }
            }
          }
        }

        appliancePostBySp(RestURL.DNS_PROXY, dns_proxy_data, self.app_sess)
        time.sleep(10)
        self.step.genInfo("DNS Proxy configured")

        self.step.genStep("Create a Security Policy with the Match Criteria as the Application - Dns.")
        security_policy_data = {
          "data": {
            "map1": {
              "0_0": {
                "prio": {
                  "10": {
                    "comment": "",
                    "gms_marked": False,
                    "match": {
                      "acl": "",
                      "application": "Dns"
                    },
                    "misc": {
                      "logging": "disable",
                      "logging_priority": "0",
                      "rule": "enable"
                    },
                    "set": {
                      "action": "allow"
                    }
                  },
                  "65535": {
                    "comment": "",
                    "gms_marked":False,
                    "match": {
                      "acl": ""
                    },
                    "misc": {
                      "rule": "enable",
                      "logging": "disable",
                      "logging_priority": "0"
                    },
                    "set": {
                      "action": "allow"
                    }
                  }
                }
              }
            }
          }
        }

        appliancePostBySp(RestURL.SECURITY_MAPS, security_policy_data, self.app_sess)
        time.sleep(10)
        self.step.genInfo("Security Profile created")

        self.step.genStep("Login to TGc2 and change the default gateway from mgmt to eth1")
        self.tgs[1]['tgsess'].execute('ip route change default via %s' % self.ecvc_lan1)
        self.step.genInfo("Default Gateway changed to %s" % self.ecvc_lan1)
        self.step.genStep("Login to TGc1 and SSH into TGc2")
        self.tgs[0]['tgsess'].execute('sshpass -p %s ssh -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no %s@%s' % (lab_credentials.get('root_password'), 'root', self.tgc2_mgmt), timeout=50)
        ecvc_nepk = ''
        app_det = getGmsRestSession(GmsRestURL.APPLIANCE)
        for app in app_det:
            if app['hostName'] == 'autovrfhp-ecvc':
                ecvc_nepk = app['id']
                break
        self.step.genStep('Send Traffic Flow from TGc2')
        self.tgs[0]['tgsess'].execute('curl -s http://www.ndtv.com')
        self.step.genStep('Retrieve Flow Information')
        flows = applianceGetBySp(RestURL.FLOWS_S2, self.app_sess)['flows']
        self.step.genStep('For only Dns flows, get more detailed information and check if Security Action is Allow and Security Reason is Policy')
        dns_found_flag = False
        for flow in flows:
            if 'Dns' in flow[3]:
                raw_info = getGmsRestSession(GmsRestURL.FLOW_DETAILS2 % (ecvc_nepk, flow[0], flow[1]))
                self.step.genInfo(raw_info)
                security_details = raw_info[0]['General']['Security']
                assert_equal(security_details[0]['Action'], 'Allow')
                assert_equal(security_details[1]['Reason'], ' Policy')
                self.step.genInfo('Dns Flow Passed')
                dns_found_flag = True
                break
        assert_true(dns_found_flag)

    def tearDown(self):
        try:
            zone_id = '0'
            mapName = 'map1'
            fromZone_toZone = '0_0'
            self.step.genStep("Delete the Security profile")
            applianceRestDeleteBySp(RestURL.DELETE_SECURITY_MAPS % (mapName, fromZone_toZone), self.app_sess)
            self.step.genInfo("Security Profile Deleted")
            self.step.genStep("Delete the Loopback")
            loopback_del = {}
            postGmsRestSession(GmsRestURL.LOOPBACK_ORCH, loopback_del)
            self.step.genInfo("Loopback Deleted")
            self.step.genStep("Delete the Protection profile")
            applianceRestDeleteBySp(RestURL.FPP_PROTECTION_PROFILES_DELETE % zone_id, self.app_sess)
            self.step.genInfo("Protection Profile Deleted")
            self.step.genStep("Revert the default gateway of TGc2 back to mgmt")
            self.tgs[0]['tgsess'].execute('ip route change default via %s' % self.tgc2_def_gw)
            self.step.genInfo("Default Gateway reverted to %s" % self.tgc2_def_gw)
            self.tgs[0]['tgsess'].execute('exit')
            self.step.genStep("Close all TG Sessions")
            clearAllTgInfos(self.tgs)
            self.step.genInfo("TG Sessions closed")

        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




