import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.zone_loopback_vti,
    pytest.mark.loopback_vti_mini,
    pytest.mark.vti,
    pytest.mark.test_verify_zone_self_gen_packets_vti_wan_passthrough_tunnel
]
class TestVerifyZoneSelfGenPacketsVTIWanPassthroughTunnel(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52956: Zone_vti_010 Verification of ZBF for self-gen packets from VTI to WAN as passthrough tunnel traffic
    author: ytan
    """
    def init(self):
        self.spsession_shell = ApplianceSession(self.sps[1])
        applianceCliToShell(self.spsession_shell)

    def test_verify_zone_self_gen_packets_vti_wan_passthrough_tunnel(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.vrs = createSpecificVRInfo(["auto6-vr7"])
        self.step.genStep("Configure VR7")
        self.config_vr7(self.vrs[0]['vr_sess'])

        self.step.genStep(("From the appliance CLI ping to 'tgb3' IP address %s with source as WAN VTI0 IP address " + lab_credentials.get('ip_2896')) % self.tb_para["tgb3-eth1"])
        self.step.genInfo("Configure firewall zone on gms")
        self.addFirewallZoneByRest(zones={"1": {"name": "WAN_Zone"}, "2": {"name": "WAN_VTI_Zone"}, "3": {"name": "WAN_VTI_Zone1"}})
        time.sleep(10)

        self.step.genInfo("Configure ipsec tunnel on ecvb")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec", s_ip=(lab_credentials.get('ip_1503')), d_ip=(lab_credentials.get('ip_1504')), key="ecorg")
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel="bgp_ipsec")

        self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
        self.step.genInfo("Configure vti on ecvb")
        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2895')), ipsec_tunnel="bgp_ipsec", vti_interface="vti0", interface_type="wan", zone=2)
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti0", ip_address=(lab_credentials.get('ip_2895')))

        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2896') + " -c 5"), timeout=10)
        time.sleep(10)
        val = self.before

        self.spsessions[1].execute("show tunnel bgp_ipsec ipsec sas")
        self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")

        self.spsessions[1].execute("show sec-map")

        #self.vrs = createSpecificVRInfo(["auto6-vr7"])
        #self.configVRRoute(self.vrs[0]['vr_sess'], routes=["ip route <redacted-ip> 255.255.255.255 Tunnel1"])
        json_data = {"prefix": {"%s/32" % self.tb_para["tgb3-eth1"]: {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
            (lab_credentials.get('ip_2896')): {"interface": {"vti0": {"dir": "ANY", "metric": 50}}}}}}}

        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])

        self.spsession_shell.execute(("nohup ping %s -I " + lab_credentials.get('ip_2895') + " &") % self.tb_para["tgb3-eth1"], timeout=1)
        self.verifyTraffic(ips=[self.tb_para["tgb3-eth1"], (lab_credentials.get('ip_2895'))], from_tunnel="bgp_ipsec", to_tunnel="bgp_ipsec", sec={"Reason": "Implicit", "Action": "Allow"})

        self.step.genStep("Repeat the tests with different Firewall Zone names on physical and VTI interfaces")
        self.updateZoneForDeployment(self.sps[1], interface_name="wan2", zone_value=1)

        time.sleep(20)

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
        self.spsessions[1].execute("show sec-map 2_1")
        time.sleep(2)
        self.spsession_shell.execute(("nohup ping %s -I " + lab_credentials.get('ip_2895') + " &") % self.tb_para["tgb3-eth1"], timeout=1)
        self.verifyTraffic(ips=[self.tb_para["tgb3-eth1"], (lab_credentials.get('ip_2895'))], from_tunnel="bgp_ipsec", to_tunnel="bgp_ipsec", sec={"Reason": "Implicit", "Action": "Allow"})
        self.spsession_shell.execute('killall ping')

    def tearDown_Case(self):
        try:
            self.spsession_shell.execute('killall ping')
            deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])

            for interface in deployment['modeIfs']:
                if interface["ifName"] == "wan2":
                    interface["applianceIPs"][0]["zone"] = 0

            ret = appliancePostBySp(RestURL.DEPLOYMENT, deployment, self.sps[1])
            self.step.genInfo("Post API return value: %s" % ret)

            self.addFirewallZoneByRest(zones={})
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec")
            json_data = {}
            appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])
            self.spsession_shell.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
