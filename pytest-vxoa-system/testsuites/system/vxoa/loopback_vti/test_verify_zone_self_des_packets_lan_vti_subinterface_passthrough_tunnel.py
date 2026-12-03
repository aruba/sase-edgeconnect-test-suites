import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.zone_loopback_vti,
    pytest.mark.vti,
    pytest.mark.test_verify_zone_self_des_packets_lan_vti_subinterface_passthrough_tunnel
]
class TestVerifyZoneSelfDesPacketsLANVTISubInterfacePassthroughTunnel(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52962: Zone_vti_016 Verification of ZBF for self-destined packets to VTI from LAN sub-interface as passthrough tunnel traffic
    author: ytan
    """
    def init(self):
        self.orig_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.tgs_info = createSpecificTgInfos(['auto6-tgb2'], params_match_rule='full')
        self.ipsec_tunnel_name = "bgp_ipsec1"

        self.vr6_vlan_ip = (lab_credentials.get('ip_1530'))
        self.vr6_vlan_ip2 = (lab_credentials.get('ip_1532'))
        self.ecvb_lan1_vlan_ip = (lab_credentials.get('ip_1529'))
        self.tgb2_vlan_ip = (lab_credentials.get('ip_1531'))

        self.lan1_vlan_id = 103
        self.tgb2_vlan_id = 104

        self.vrs = createSpecificVRInfo(["auto6-vr6"])
        self.step.genStep("Configure VR6")
        self.config_vr6(self.vrs[0]['vr_sess'])
        self.tgs_info = createSpecificTgInfos(['auto6-tgb2'], params_match_rule='full')
        self.configVLANOnVR(self.vrs[0]["vr_sess"], num=1, start=103, interface_name="GigabitEthernet1")
        self.configVLANOnVR(self.vrs[0]["vr_sess"], num=1, start=104, interface_name="GigabitEthernet2")

        self.tgs_info[0]["tgsess"].execute("ip link add link eth1 name eth1.%d type vlan id %d" % (self.tgb2_vlan_id, self.tgb2_vlan_id))
        self.tgs_info[0]["tgsess"].execute(("ifconfig eth1.%d %s netmask 255.255.255.0") % (self.tgb2_vlan_id, self.tgb2_vlan_ip))
        self.tgs_info[0]["tgsess"].execute(("ip route add " + lab_credentials.get('ip_2944') + " via %s dev eth1.%d") % (self.vr6_vlan_ip2, self.tgb2_vlan_id))

    def test_verify_zone_self_des_packets_lan_vti_subinterface_passthrough_tunnel(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        vr6_config = """
        !VR6 ipsec tunnel configuration for vlan
        crypto isakmp key ecorg address <redacted-ip>
        crypto isakmp profile ecvb-lan1-1
           keyring default
           self-identity address
           match identity address <redacted-ip> 255.255.255.255
        !
        crypto ipsec profile VTI66
         set security-association lifetime seconds 21600
         set transform-set strong strong1
         set isakmp-profile ecvb-lan1-1
         responder-only
         set pfs group2
        !
        interface Tunnel66
         description VTI-ecvb-lan1-1
         ip address <redacted-ip> 255.255.255.0
         tunnel source <redacted-ip>
         tunnel mode ipsec ipv4
         tunnel destination <redacted-ip>
         tunnel protection ipsec profile VTI66
        """
        logging.info("Config being applied on VR6: \n%s" % vr6_config)
        vr6_cmds = ["conf t"]
        for line in vr6_config.splitlines():
            vr6_cmds.append(line)
        vr6_cmds.append("end")
        self.config_vr(self.vrs[0]['vr_sess'], cmd_list=vr6_cmds)

        self.step.genStep(("From the appliance CLI, ping to tgb3's eth1.104 sub interface IP with source as 'VTI66' address i.e. " + lab_credentials.get('ip_2945')))
        self.step.genStep("Configure firewall zone on gms")
        self.addFirewallZoneByRest(zones={"1": {"name": "LAN_Zone"}, "2": {"name": "LAN_VTI_Zone"}, "3": {"name": "LAN_VTI_Zone1"}})
        time.sleep(10)

        restData = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.configureSubInterfaceVLANId(restData, interface_name="lan1", vlan_ip=self.ecvb_lan1_vlan_ip, vlan_id=self.lan1_vlan_id, next_hop=self.vr6_vlan_ip, sps=self.sps[1])
        time.sleep(2)

        self.step.genStep("Configure ipsec tunnel on ecvb")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnel_name, s_ip=self.ecvb_lan1_vlan_ip, d_ip=self.vr6_vlan_ip, key="ecorg")
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel=self.ipsec_tunnel_name)

        self.step.genStep("Configure vti on ecvb")
        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2944')), ipsec_tunnel=self.ipsec_tunnel_name, vti_interface="vti0", interface_type="lan", zone=2)
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti0", ip_address=(lab_credentials.get('ip_2944')))

        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2945') + " -c 5"), timeout=10)
        time.sleep(10)
        val = self.before

        self.spsessions[1].execute("show tunnel %s ipsec sas" % self.ipsec_tunnel_name)
        self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel66")

        json_data = {"prefix": {
            "%s/32" % self.tgb2_vlan_ip: {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
                self.vr6_vlan_ip: {"interface": {"vti0": {"dir": "ANY", "metric": 50}}}}}}}

        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])
        self.tgs_info[0]["tgsess"].execute("killall ping")
        time.sleep(2)
        self.spsessions[1].execute("show sec-map")
        self.tgs_info[0]["tgsess"].execute(("nohup ping " + lab_credentials.get('ip_2944') + "  -I %s &") % self.tgb2_vlan_ip, timeout=1)

        self.verifyTrafficWanLan_2(ips=[self.tgb2_vlan_ip, (lab_credentials.get('ip_2944'))], from_tunnel=self.ipsec_tunnel_name,
                                 to_tunnel=self.ipsec_tunnel_name, sec={"Reason": "Implicit", "Action": "Allow"})

        self.step.genStep("Configure 'security policy' to allow traffic from 'LAN_Zone' to 'LAN_VTI_Zone'")
        self.updateZoneForDeployment(self.sps[1], interface_name="lan1.103", zone_value=1)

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
        self.configureSecurityPolicies(secmaps=sec_data, sps=self.sps[1])
        self.tgs_info[0]["tgsess"].execute('killall ping')
        self.spsessions[1].execute("active-flows reset-all")
        self.spsessions[1].execute("show sec-map 1_2")
        time.sleep(2)
        self.tgs_info[0]["tgsess"].execute(("nohup ping " + lab_credentials.get('ip_2944') + "  -I %s &") % self.tgb2_vlan_ip, timeout=1)
        # self.verifyTrafficWanLan_2(ips=[self.tgb2_vlan_ip, "<redacted-ip>"], from_tunnel="pass-through",
        #                          to_tunnel="pass-through",
        #                          lan_tx=self.ipsec_tunnel_name, lan_rx=self.ipsec_tunnel_name,
        #                          sec={"Reason": "Implicit", "Action": "Allow"})

        self.verifyTrafficWanLan_2(ips=[self.tgb2_vlan_ip, (lab_credentials.get('ip_2944'))], from_tunnel=self.ipsec_tunnel_name, to_tunnel=self.ipsec_tunnel_name,
                                 sec={"Reason": "Implicit", "Action": "Allow"})
        self.tgs_info[0]["tgsess"].execute('killall ping')

    def tearDown_Case(self):
        try:
            self.unConfigVLANOnVR(self.vrs[0]["vr_sess"], num=1, start=104, interface_name="GigabitEthernet2")
            self.unConfigVLANOnVR(self.vrs[0]["vr_sess"], num=1, start=103, interface_name="GigabitEthernet1")
            self.tgs_info[0]["tgsess"].execute("ip link del eth1.%d" % self.tgb2_vlan_id)
            ret = appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deployment, self.sps[1])
            self.step.genInfo("Post API return value: %s" % ret)

            self.addFirewallZoneByRest(zones={})
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnel_name)
            vr6_unconfig = """
            no interface tunnel66
            no crypto ipsec profile VTI66
            no crypto isakmp profile ecvb-lan1-1
            no crypto isakmp key ecorg address <redacted-ip>
            """
            logging.info("Unconfigure VR6: \n%s" % vr6_unconfig)
            vr6_cmds = ["conf t"]
            for line in vr6_unconfig.splitlines():
                vr6_cmds.append(line)
            vr6_cmds.append("end")
            self.config_vr(self.vrs[0]['vr_sess'], cmd_list=vr6_cmds)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




