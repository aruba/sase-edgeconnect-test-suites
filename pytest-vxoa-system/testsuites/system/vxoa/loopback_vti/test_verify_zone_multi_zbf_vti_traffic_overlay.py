import lab_credentials
import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.zone_loopback_vti,
    pytest.mark.loopback,
    pytest.mark.test_verify_zone_multi_zbf_vti_traffic_overlay
]
class TestVerifyZoneMultiZBFVTITrafficOverlay(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52979: Zone_vti_048 Verify appliance stability with multiple ZBFs applied to VTI and traffic matching the Overlays are being generated from TGs
    author: ytan
    """
    def init(self):
        self.tCli = TunnelsCli()
        self.spsession_shell = ApplianceSession(self.sps[0])
        applianceCliToShell(self.spsession_shell)
        self.tgs_info = createSpecificTgInfos(['auto6-tga'], params_match_rule='full')
        self.orig_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.ipsec_tunnel_name = ["ipsec_vr6", "ipsec_200", "ipsec_201", "ipsec_202"]
        deleteTunnel(self.spsessions)
        self.vrs = createSpecificVRInfo(["auto6-vr6", "auto6-vr7"])
        self.step.genStep("Configure VR6")
        self.config_vr6(self.vrs[0]['vr_sess'])
        self.step.genStep("Configure VR7")
        self.config_vr7(self.vrs[1]['vr_sess'])
        self.spsessions[0].execute(("system router rtr3 ip " + lab_credentials.get('ip_1511') + " label 2"))
        self.spsessions[0].execute(("system router rtr4 ip " + lab_credentials.get('ip_1517') + " label 1"))
        self.spsessions[1].execute(("system router rtr5 ip " + lab_credentials.get('ip_1492') + " label 2"))
        self.spsessions[1].execute(("system router rtr6 ip " + lab_credentials.get('ip_1497') + " label 1"))

        output = self.spsession_shell.execute(
            "sc show running-config full | grep default_rtmap_to_subsh | grep src_proto:local")
        self.cmd_deny = " ".join(output.split()[:3]) + " set setstr action:deny"
        self.cmd_permit = " ".join(output.split()[:3]) + " set setstr action:permit"
        self.step.genInfo("Run command '%s'" % self.cmd_deny)

        self.spsessions[0].execute(self.cmd_permit)
        self.spsessions[1].execute(self.cmd_permit)

        self.createOverlay()

    def test_verify_zone_multi_zbf_vti_traffic_overlay(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.step.genStep("Configure multiple Sub-interfaces with IPSec tunnels to Cisco and BGP running over VTI and Loopback interfaces. ")
        self.step.genInfo("Configure firewall zone on gms")
        self.addFirewallZoneByRest(zones={"1": {"name": "LAN_VTI_Zone"}, "2": {"name": "LAN_LO_Zone"}, "3": {"name": "WAN_VTI_Zone"}})

        time.sleep(200)
        self.step.genStep(
            "Associate physical, VTI and Loopback interfaces to different Zones on LAN and WAN segment of appliance.")
        all_zones = ["1_2", "2_1", "0_2", "2_0", "0_1", "1_0", "0_3", "3_0"]
        self.configureFirewallZones(self.sps[1], zones_list=all_zones)
        self.configureFirewallZones(self.sps[0], zones_list=all_zones)

        self.step.genStep("Configure loopback interface on Cisco VR6 and ECVB")
        self.createLoopbackInterface(self.spsessions[1], interface_name='lo2', ip_address=(lab_credentials.get('ip_0013')), netmask=('255.255.255.0'), zone=2)
        time.sleep(2)
        self.config_Loopback_VR(self.vrs[0]["vr_sess"])

        self.step.genInfo("Configure ip route on appliance to vr loopback")
        self.spsessions[1].execute(("subnet " + lab_credentials.get('ip_2509') + "/32 nexthop " + lab_credentials.get('ip_2894') + " interface vti0"))

        self.step.genInfo("Configure ipsec tunnel on VR6 and ecvb")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnel_name[0], s_ip=(lab_credentials.get('ip_1499')), d_ip=(lab_credentials.get('ip_1500')), key="ecorg")
        time.sleep(60)
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel=self.ipsec_tunnel_name[0])

        self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
        self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti1")
        self.step.genInfo("Configure vti on ecvb")
        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2893')), ipsec_tunnel=self.ipsec_tunnel_name[0],
                                   vti_interface="vti0", interface_type="lan", zone=1)
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti0", ip_address=(lab_credentials.get('ip_2893')))

        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2894') + " -c 5"), timeout=10)
        time.sleep(10)
        val = self.before

        self.spsessions[1].execute("show tunnel %s ipsec sas" % self.ipsec_tunnel_name[0])
        self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")

        self.spsessions[1].execute("show tunnel %s ipsec sas" % self.ipsec_tunnel_name[0])
        self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")

        self.step.genStep("Configure BGP between Cisco VR8 and ECVB")
        self.configBGPVR(self.vrs[0]['vr_sess'], neighbor=(lab_credentials.get('ip_0013')), asn=20, remote_asn=20)

        self.configVRRoute(self.vrs[0]['vr_sess'], routes=[("ip route " + lab_credentials.get('ip_0013') + " 255.255.255.255 Tunnel1")])

        self.configBGPAppliance(self.spsessions[1], router_id=(lab_credentials.get('ip_0013')), neighbor=(lab_credentials.get('ip_2509')), asn=20, remote_asn=20, vti_interface="lo2")

        time.sleep(20)
        self.step.genStep(("Check BGP peer state, local IP " + lab_credentials.get('ip_0013')))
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

        assert_true(num == 1, "BGP neighbor not connected")

        self.step.genStep("Configure vlan interfaces on ecvb")
        self.b_deploymentjson = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.configureSubInterfaceFromAppliance(self.b_deploymentjson, interface_name="wan2", from_vlan=200,
                                                to_vlan=203, appliance_name="spb")

        self.step.genStep("Configure vlan interfaces on VR7")
        self.configureVLANOnVR(self.vrs[1]["vr_sess"], from_vlan=200, to_vlan=203)
        self.configureTunnelOnVR(self.vrs[1]["vr_sess"], from_vlan=200, to_vlan=203)

        self.step.genInfo("Configure ipsec tunnels and vtis on ecvb")
        self.configureTunnelVTIOnApp(self.spsessions[1], from_vlan=200, to_vlan=203)

        self.configVRRoute(self.vrs[1]['vr_sess'], routes=[("no ip route " + lab_credentials.get('ip_1515') + " 255.255.255.255 Tunnel1"),
                                                           ("ip route %s 255.255.255.255 Tunnel200") % self.tb_para["ecva-lan0-ip"],
                                                           ("ip route %s 255.255.255.255 Tunnel201") % self.tb_para["ecva-lan1-ip"],
                                                           ("ip route " + lab_credentials.get('ip_1515') + " 255.255.255.255 Tunnel202")])

        json_data = {"prefix": {
            "%s/32" % self.tb_para["tgb2-eth1"]: {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
                self.tb_para["VR6-G1"]: {"interface": {"vti0": {"dir": "ANY", "metric": 50}}}}},
            "%s/32" % self.tb_para["tgb3-eth1"]: {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
                (lab_credentials.get('ip_1565')): {"interface": {"vti202": {"dir": "ANY", "metric": 50}}}}},
            "%s/32" % (lab_credentials.get('ip_1560')): {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
                (lab_credentials.get('ip_1560')): {"interface": {"vti200": {"dir": "ANY", "metric": 50}}}}},
            "%s/32" % (lab_credentials.get('ip_1562')): {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
                (lab_credentials.get('ip_1562')): {"interface": {"vti201": {"dir": "ANY", "metric": 50}}}}}
        }}
        self.step.genInfo(str(json_data))
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])

        self.step.genStep("From TGs initiate traffic matching the overlay and over all IPSec tunnels over VTI.")
        src_ips = [self.tb_para["tga-eth1"], self.tb_para["tga-eth1"], self.tb_para["ecva-lan0-ip"], self.tb_para["ecva-lan1-ip"]]
        des_ips = [self.tb_para["tgb2-eth1"], self.tb_para["tgb3-eth1"], (lab_credentials.get('ip_1560')), (lab_credentials.get('ip_1562'))]
        for i, ip in enumerate(des_ips):
            if i < 2:
                self.tgs_info[0]["tgsess"].execute("nohup ping %s &" % ip)
            else:
                self.spsession_shell.execute("nohup ping %s -I %s &" % (ip, src_ips[i]))

        self.step.genInfo("Check flow is expected.")

        for i, ip in enumerate(des_ips):
            self.step.genInfo("Verify flow between %s and %s" % (src_ips[i], ip))
            self.verifyTrafficWanLan_2(ips=[src_ips[i], ip],
                                     from_tunnel=self.ol_name, to_tunnel=self.ol_name,
                                     lan_tx="", lan_rx="",
                                     sec={"Action": "Allow", "Priority in Map": "10"})

        time.sleep(10)
        if i < 2:
            self.tgs_info[0]["tgsess"].execute("nohup ping %s &" % ip)
        else:
            self.spsession_shell.execute("nohup ping %s -I %s &" % (ip, src_ips[i]))
        for i, ip in enumerate(des_ips):
            self.step.genInfo("Verify flow between %s and %s" % (src_ips[i], ip))
            self.verifyTrafficWanLan_2(ips=[src_ips[i], ip],
                                     from_tunnel=self.ol_name, to_tunnel=self.ol_name,
                                     lan_tx="", lan_rx="",
                                     sec={"Action": "Allow", "Priority in Map": "10"})

    def config_Loopback_VR(self, vrsession):
        # interface Loopback0
        # ip address <redacted-ip> 255.255.255.0
        loopback_cli = ["conf t", "no interface Loopback0", "interface Loopback0", ("ip address " + lab_credentials.get('ip_2509') + " 255.255.255.0"), "end", "write"]
        for x in loopback_cli:
            vrsession.execute(x)

    def configureFirewallZones(self, sps, zones_list=[]):

        if self.beyond9460:
            sec_data = {
                "data": {
                    "map1": {
                    }
                },
                "options": {
                    "merge": False,
                    "templateApply": False
                }
            }
            for item in zones_list:
                sec_data["data"]["map1"][item] = {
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

        else:
            sec_data = {
                "data": {
                    "map1": {
                    }
                },
                "options": {
                    "merge": False,
                    "templateApply": False
                }
            }
            for item in zones_list:
                sec_data["data"]["map1"][item] = {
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
        self.configureSecurityPolicies(secmaps=sec_data, sps=sps)

    def configureSubInterfaceFromAppliance(self, json_data, interface_name="wan2", from_vlan=200, to_vlan=231,
                                           appliance_name="spb"):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                for i in range(from_vlan, to_vlan):
                    vlan_ip = "10.22.%d.10" % i
                    vlan_id = str(i)
                    vlan_next = "10.22.%d.254" % i
                    subInterface_data = {
                        "ip": vlan_ip,
                        "mask": "24",
                        "vlan": vlan_id,
                        "subif": None,
                        "wanNexthop": vlan_next if interface_name.startswith("wan") else "",
                        "wanSide": False if interface_name.startswith("lan") else True,
                        "lanSide": False if interface_name.startswith("wan") else True,
                        "dhcp": False,
                        "harden": 0,
                        "behindNAT": "none",
                        "label": "",
                        "zone": 1,
                        "maxBW": {"outbound": "4000"}
                    }
                    mIf["applianceIPs"].append(subInterface_data)
        self.step.genInfo(json.dumps(json_data))
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data,
                                self.sps[1] if appliance_name.startswith("spb") else self.sps[0])
        return ret

    def configureTunnelOnVR(self, session, from_vlan=1, to_vlan=200):
        for i in range(from_vlan, to_vlan):
            local_ip = "10.22.%d.254" % i
            remote_ip = "10.22.%d.10" % i
            profile = "ecvbwan-%d" % i
            profile_name = "ecvbvti-%d" % i
            tunnel_name = "Tunnel%d" % i
            desc = "VTI-ecvb-wan2-%d" % i
            tunnel_ip = "172.2.%d.254" % i
            self.step.genInfo("Configure tunnel configuration: %s on VR" % tunnel_name)
            self.configVRRoute(session, routes=["crypto isakmp key ecorg address %s" % remote_ip])
            self.configVRRoute(session, routes=["crypto isakmp profile  %s" % profile, "keyring default",
                                                "self-identity address",
                                                ("match identity address %s 255.255.255.255") % remote_ip])
            self.configVRRoute(session, routes=["crypto ipsec profile %s" % profile_name,
                                                "set security-association lifetime seconds 21600",
                                                "set transform-set strong strong1", "set isakmp-profile %s" % profile])
            self.configVRRoute(session, routes=["interface %s" % tunnel_name, "description %s" % desc,
                                                ("ip address %s 255.255.255.0") % tunnel_ip,
                                                "tunnel source %s" % local_ip,
                                                "tunnel mode ipsec ipv4", "tunnel destination %s" % remote_ip,
                                                "tunnel protection ipsec profile %s" % profile_name])

    def removeTunnelOnVR(self, session, from_vlan=1, to_vlan=200):
        for i in range(to_vlan, from_vlan, -1):
            remote_ip = "10.22.%d.10" % i
            profile = "ecvbwan-%d" % i
            profile_name = "ecvbvti-%d" % i
            tunnel_name = "Tunnel%d" % i
            self.step.genInfo("Remove tunnel configuration: %s on VR" % tunnel_name)
            self.configVRRoute(session, routes=["no interface %s" % tunnel_name])
            self.configVRRoute(session, routes=["no crypto ipsec profile %s" % profile_name])
            self.configVRRoute(session, routes=["no crypto isakmp profile  %s" % profile])
            self.configVRRoute(session, routes=["no crypto isakmp key ecorg address %s" % remote_ip])

    def configureTunnelVTIOnApp(self, spsession, from_vlan=1, to_vlan=200):
        for i in range(from_vlan, to_vlan):
            ipsec_tunnel_name = "ipsec_%d" % i
            vti_name = "vti%d" % i
            vti_ip = "172.2.%d.2" % i
            self.step.genInfo("Create ipsec tunnel: %s and related vti: %s" % (ipsec_tunnel_name, vti_name))
            self.createIpsecTunnelCLI(spsession, tunnel_name=ipsec_tunnel_name, s_ip="10.22.%d.10" % i,
                                      d_ip="10.22.%d.254" % i, key="ecorg")
            time.sleep(100)
            self.verifyIpsecTunnelUp(spsession, tunnel=ipsec_tunnel_name)

            self.createVTIInterfaceCLI(self.spsessions[1], local_ip=vti_ip, ipsec_tunnel=ipsec_tunnel_name,
                                       vti_interface=vti_name, interface_type="wan", zone=3)
            self.verifyVTIInterface(self.spsessions[1], vti_interface=vti_name, ip_address=vti_ip)

    def removeTunnelVTIOnApp(self, from_vlan=1, to_vlan=200):
        for i in range(to_vlan, from_vlan, -1):
            ipsec_tunnel_name = "ipsec_%d" % i
            vti_name = "vti%d" % i
            self.step.genInfo("Remove ipsec tunnel: %s and related vti: %s" % (ipsec_tunnel_name, vti_name))
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface=vti_name)
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name=ipsec_tunnel_name)

    def configureVLANOnVR(self, session, from_vlan=1, to_vlan=200, interface_name="GigabitEthernet1"):
        self.step.genStep("Config VLANs on VR")
        session.execute('conf t')
        for vlan_id in range(from_vlan, to_vlan):
            vlan_name = "%s.%d" % (interface_name, vlan_id)
            vlan_ip = "10.22.%d.254" % vlan_id
            session.execute('no interface %s' % vlan_name)
            session.execute('interface %s' % vlan_name)
            # NOTE: make sure to execute 'encapsulation dot1Q ...' before the 'ip address ...'
            session.execute('encapsulation dot1Q %s' % vlan_id)
            session.execute('no shut')
            session.execute(('ip address %s 255.255.255.0') % vlan_ip)
            session.execute('exit')
        session.execute('end')
        session.execute('write mem')
        time.sleep(10)
        session.execute("term len 0")
        ret = session.execute('show run | section interface %s' % interface_name)
        self.step.genInfo("\r\n" + ret + "\r\n")

    def removeVLANOnVR(self, session, from_vlan=1, to_vlan=200, interface_name="GigabitEthernet1"):
        self.step.genStep("Remove VLAN on VR")
        session.execute('conf t')
        for vlan_id in range(to_vlan, from_vlan, -1):
            vlan_name = "%s.%d" % (interface_name, vlan_id)
            tunnel_name = "Tunnel%d" % vlan_id
            session.execute('no interface %s' % vlan_name)
            session.execute(('no ip route %s 255.255.255.255 %s') % (self.tb_para["tgb-eth1"], tunnel_name))
        session.execute('exit')
        session.execute('end')
        session.execute('write mem')
        time.sleep(10)
        session.execute("term len 0")
        ret = session.execute('show run | section interface %s' % interface_name)
        self.step.genInfo("\r\n" + ret + "\r\n")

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

    def tearDown_Case(self):
        try:
            self.deleteLoopbackInterface(self.spsessions[1], interface_name='lo2')
            self.unconfig_Loopback_VR(self.vrs[0]['vr_sess'])
            self.configVRRoute(self.vrs[0]['vr_sess'], routes=[("no ip route " + lab_credentials.get('ip_0013') + " 255.255.255.255 Tunnel1")])
            self.configVRRoute(self.vrs[1]['vr_sess'], routes=[("no ip route " + lab_credentials.get('ip_1515') + " 255.255.255.255 Tunnel202"),
                                                               ("no ip route %s 255.255.255.255 Tunnel200") % self.tb_para["ecva-lan0-ip"],
                                                               ("no ip route %s 255.255.255.255 Tunnel201") % self.tb_para["ecva-lan1-ip"],
                                                               ])
            self.unconfigBGPVR(self.vrs[0]['vr_sess'], asn=20)
            self.unconfigBGPAppliance(self.spsessions[1])
            self.addFirewallZoneByRest(zones={})
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnel_name[0])

            self.removeTunnelVTIOnApp(from_vlan=199, to_vlan=202)
            self.removeTunnelOnVR(self.vrs[1]['vr_sess'], from_vlan=199, to_vlan=202)
            self.removeVLANOnVR(self.vrs[1]["vr_sess"], from_vlan=199, to_vlan=202)
            ret = appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deployment, self.sps[1])
            self.step.genInfo("Post API return value: %s" % ret)
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.spsession_shell.execute("killall ping")
            self.spsession_shell.close()
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




