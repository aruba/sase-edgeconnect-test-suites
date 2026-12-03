import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.zone_loopback_vti,
    pytest.mark.vti,
    pytest.mark.test_verify_zone_self_des_packets_wan_vti_subinterface_passthrough_tunnel
]
class TestVerifyZoneSelfDesPacketsWANVTISubInterfacePassthroughTunnel(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52966: Zone_vti_020 Verification of ZBF for self-destined packets to VTI from WAN sub-interface as passthrough tunnel traffic
    author: ytan
    """
    def init(self):
        self.orig_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.tgs_info = createSpecificTgInfos(['auto6-tgb3'], params_match_rule='full')
        self.ipsec_tunnel_name = "bgp_ipsec1"

        self.vr7_vlan_ip2 = (lab_credentials.get('ip_1526'))
        self.vr7_vlan_ip = (lab_credentials.get('ip_1523'))
        self.ecvb_wan2_vlan_ip = (lab_credentials.get('ip_1522'))
        self.tgb3_vlan_ip = (lab_credentials.get('ip_1525'))

        self.wan2_vlan_id = 99
        self.tgb3_vlan_id = 100

        self.tgs_info[0]["tgsess"].execute("ip link add link eth1 name eth1.%d type vlan id %d" % (self.tgb3_vlan_id, self.tgb3_vlan_id))
        self.tgs_info[0]["tgsess"].execute(("ifconfig eth1.%d %s netmask 255.255.255.0") % (self.tgb3_vlan_id, self.tgb3_vlan_ip))
        self.tgs_info[0]["tgsess"].execute(("ip route add " + lab_credentials.get('ip_2884') + " via %s dev eth1.%d") % (self.vr7_vlan_ip2, self.tgb3_vlan_id))

        self.vrs = createSpecificVRInfo(["auto6-vr7"])
        self.step.genStep("Configure VR7")
        self.config_vr7(self.vrs[0]['vr_sess'])
        self.configVLANOnVR(self.vrs[0]["vr_sess"], num=1, start=100, interface_name="GigabitEthernet2")
        self.configVLANOnVR(self.vrs[0]["vr_sess"], num=1, start=99, interface_name="GigabitEthernet1")

    def test_verify_zone_self_des_packets_wan_vti_subinterface_passthrough_tunnel(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        vr7_config = """
        !VR7 ipsec tunnel configuration for vlan
        crypto isakmp key ecorg address <redacted-ip>
        crypto isakmp profile ecvb-wan2-1
           keyring default
           self-identity address
           match identity address <redacted-ip> 255.255.255.255
        !
        crypto ipsec profile VTI77
         set security-association lifetime seconds 21600
         set transform-set strong strong1
         set pfs group2
         set isakmp-profile ecvb-wan2-1
         responder-only
        !
        interface Tunnel77
         description VTI-ecvb-wan2-1
         ip address <redacted-ip> 255.255.255.0
         tunnel source <redacted-ip>
         tunnel mode ipsec ipv4
         tunnel destination <redacted-ip>
         tunnel protection ipsec profile VTI77
        """
        logging.info("Config being applied on VR6: \n%s" % vr7_config)
        vr7_cmds = ["conf t"]
        for line in vr7_config.splitlines():
            vr7_cmds.append(line)
        vr7_cmds.append("end")
        self.config_vr(self.vrs[0]['vr_sess'], cmd_list=vr7_cmds)

        self.step.genInfo("Configure firewall zone on gms")
        self.addFirewallZoneByRest(zones={"1": {"name": "WAN_Zone"}, "2": {"name": "WAN_VTI_Zone"}, "3": {"name": "WAN_VTI_Zone1"}})
        time.sleep(10)

        restData = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.configureSubInterfaceVLANId(restData, interface_name="wan2", vlan_ip=self.ecvb_wan2_vlan_ip, vlan_id=self.wan2_vlan_id, next_hop=self.vr7_vlan_ip, sps=self.sps[1])
        time.sleep(2)

        self.step.genInfo("Configure ipsec tunnel on ecvb")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnel_name, s_ip=self.ecvb_wan2_vlan_ip, d_ip=self.vr7_vlan_ip, key="ecorg")
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel=self.ipsec_tunnel_name)

        self.step.genInfo("Configure vti on ecvb")
        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2947')), ipsec_tunnel=self.ipsec_tunnel_name, vti_interface="vti0", interface_type="wan", zone=2)
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti0", ip_address=(lab_credentials.get('ip_2947')))

        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2948') + " -c 5"), timeout=10)
        time.sleep(10)
        val = self.before

        self.spsessions[1].execute("show tunnel %s ipsec sas" % self.ipsec_tunnel_name)
        self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel77")

        json_data = {"prefix": {
            "%s/32" % self.tgb3_vlan_ip: {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
                self.vr7_vlan_ip: {"interface": {"vti0": {"dir": "ANY", "metric": 50}}}}}}}
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])

        self.tgs_info[0]["tgsess"].execute("killall ping")
        time.sleep(2)
        self.spsessions[1].execute("show sec-map")
        self.tgs_info[0]["tgsess"].execute(("nohup ping " + lab_credentials.get('ip_2947') + " -I %s &") % self.tgb3_vlan_ip, timeout=1)
        self.verifyTraffic(ips=[self.tgb3_vlan_ip, (lab_credentials.get('ip_2947'))], from_tunnel=self.ipsec_tunnel_name, to_tunnel=self.ipsec_tunnel_name, sec={"Reason": "Implicit", "Action": "Allow"})
        self.step.genStep("Configure 'security policy' to allow traffic from 'WAN_Zone' to 'WAN_VTI_Zone'")
        self.updateZoneForDeployment(self.sps[1], interface_name="wan2.99", zone_value=1)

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
                  }
                }
              },
              "options": {
                "merge": False,
                "templateApply": False
              }
            }
        self.configureSecurityPolicies(secmaps=sec_data, sps = self.sps[1])
        self.tgs_info[0]["tgsess"].execute('killall ping')
        self.spsessions[1].execute("show sec-map 1_2")
        time.sleep(2)
        self.tgs_info[0]["tgsess"].execute(("nohup ping " + lab_credentials.get('ip_2947') + "  -I %s &") % self.tgb3_vlan_ip, timeout=1)
        self.verifyTraffic(ips=[self.tgb3_vlan_ip, (lab_credentials.get('ip_2947'))], from_tunnel=self.ipsec_tunnel_name, to_tunnel=self.ipsec_tunnel_name, sec={"Reason": "Implicit", "Action": "Allow"})

        self.tgs_info[0]["tgsess"].execute('killall ping')

    def tearDown_Case(self):
        try:
            self.unConfigVLANOnVR(self.vrs[0]["vr_sess"], num=1, start=100, interface_name="GigabitEthernet2")
            self.unConfigVLANOnVR(self.vrs[0]["vr_sess"], num=1, start=99, interface_name="GigabitEthernet1")
            self.tgs_info[0]["tgsess"].execute("ip link del eth1.%d" % self.tgb3_vlan_id)
            ret = appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deployment, self.sps[1])
            self.step.genInfo("Post API return value: %s" % ret)

            self.addFirewallZoneByRest(zones={})
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnel_name)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




