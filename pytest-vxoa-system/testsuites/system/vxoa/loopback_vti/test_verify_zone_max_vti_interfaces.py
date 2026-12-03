import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import copy

pytestmark = [
    pytest.mark.zone_loopback_vti,
    pytest.mark.vti,
    pytest.mark.test_verify_zone_max_vti_interfaces
]
class TestVerifyZoneMaxVTIInterfaces(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52973: Zone_vti_037 Verify the max number of IPv4 VTIs configurable on appliance and the zones associations for all
    author: ytan
    """
    def init(self):
        self.orig_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.tgs_info = createSpecificTgInfos(['auto6-tgb'], params_match_rule='full')
        self.vrs = createSpecificVRInfo(["auto6-vr7"])
        self.step.genStep("Configure VR7")
        self.config_vr7(self.vrs[0]['vr_sess'])

    def test_verify_zone_max_vti_interfaces(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        #There are 32 interfaces created after vxoa booted, so supports less than 103 vlan/sub interface
        self.configureZones(from_id=103, to_id=115)
        self.configureFirewallZones(self.sps[1], from_vlan=103, to_vlan=113)
        self.step.genStep("Configure vlan interfaces on ecvb")
        self.b_deploymentjson = copy.deepcopy(self.orig_deployment)
        self.configureSubInterfaceFromAppliance(self.b_deploymentjson, interface_name="wan2", from_vlan=103, to_vlan=113, appliance_name="spb")

        self.step.genStep("Configure vlan interfaces on VR7")
        self.configureVLANOnVR(self.vrs[0]["vr_sess"], from_vlan=103, to_vlan=113)
        self.configureTunnelOnVR(self.vrs[0]["vr_sess"], from_vlan=103, to_vlan=113)

        self.step.genInfo("Configure ipsec tunnels and vtis on ecvb")
        self.configureTunnelVTIOnApp(self.spsessions[1], from_vlan=103, to_vlan=113)

        for i in range(103, 114, 1):
            self.spsessions[1].execute("ping 172.2.%s.254 -c 5" % i, timeout=10)
            val = self.before
        time.sleep(10)
        val = self.before

        self.step.genStep("Keep 10 vti to verify traffic")
        self.sendFlows(from_vlan=103, to_vlan=113)

    def sendFlows(self, from_vlan=103, to_vlan=113):
        for i in range(from_vlan, to_vlan + 1):
            vlan_next = "10.22.%d.254" % i
            vti_name = "vti%d" % i
            ipsec_tunnel_name = "ipsec_%d" % i
            self.step.genInfo("Test flow on vti: %s" % vti_name)
            self.configVRRoute(self.vrs[0]['vr_sess'], routes=["ip route %s 255.255.255.255 Tunnel%d" % (self.tb_para["tgb-eth1"], i)])
            json_data = {"prefix": {"%s/32" % self.tb_para["tgb3-eth1"]: {"advert": False, "advert_bgp": False, "advert_ospf": False,
                                                      "nhop": {vlan_next: {"interface": {vti_name: {"dir": "ANY", "metric": 50}}}}}}}
            appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])
            time.sleep(5)

            self.tgs_info[0]["tgsess"].execute("nohup ping %s &" % self.tb_para["tgb3-eth1"])
            time.sleep(10)
            self.verifyTraffic(ips=[self.tb_para["tgb3-eth1"], self.tb_para["tgb-eth1"]], from_tunnel=ipsec_tunnel_name, to_tunnel=ipsec_tunnel_name, sec={"Map Name": str(i), "Action": "Allow"})

            self.tgs_info[0]["tgsess"].execute("killall ping")
            self.spsessions[1].execute("active-flows reset-all")
            time.sleep(5)
            self.configVRRoute(self.vrs[0]['vr_sess'], routes=["no ip route %s 255.255.255.255 Tunnel%d" % (self.tb_para["tgb-eth1"], i)])

    def configureFirewallZones(self, sps, from_vlan=1, to_vlan=103):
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
        time.sleep(200)
        if self.beyond9460:
            for i in range(from_vlan, to_vlan+1):
                sec_data["data"]["map1"]["0_%d" % i] = {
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
            for i in range(from_vlan, to_vlan + 1):
                    sec_data["data"]["map1"]["0_%d" % i] = {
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

    def configureSubInterfaceFromAppliance(self, json_data, interface_name="wan2", from_vlan=103, to_vlan=131, appliance_name="spb"):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                for i in range(from_vlan, to_vlan + 1):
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
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[1] if appliance_name.startswith("spb") else self.sps[0])
        return ret

    def configureZones(self, from_id=1, to_id=103):
        self.step.genInfo("Configure firewall zone on gms")
        data = {}
        data['1'] = {"name": "WAN_Zone"}
        for i in range(from_id, to_id):
            data[str(i)] = {"name": "WAN_VTI_Zone%d" % i}
        self.addFirewallZoneByRest(zones=data)
        time.sleep(10)

    def configureTunnelOnVR(self, session, from_vlan=1, to_vlan=103):
        for i in range(from_vlan, to_vlan + 1):
            local_ip = "10.22.%d.254" % i
            remote_ip = "10.22.%d.10" % i
            profile = "ecvbwan-%d" % i
            profile_name = "ecvbvti-%d" % i
            tunnel_name = "Tunnel%d" % i
            desc = "VTI-ecvb-wan2-%d" % i
            tunnel_ip = "172.2.%d.254" % i
            self.step.genInfo("Configure tunnel configuration: %s on VR" % tunnel_name)
            self.configVRRoute(session, routes=["crypto isakmp key ecorg address %s" % remote_ip])
            self.configVRRoute(session, routes=["crypto isakmp profile  %s" % profile, "keyring default", "self-identity address", "match identity address %s 255.255.255.255" % remote_ip])
            self.configVRRoute(session, routes=["crypto ipsec profile %s" % profile_name,"set security-association lifetime seconds 21600","set transform-set strong strong1",
                                                "set pfs group2", "set isakmp-profile %s" % profile, "responder-only"])
            self.configVRRoute(session, routes=["interface %s" % tunnel_name, "description %s" % desc, "ip address %s 255.255.255.0" % tunnel_ip, "tunnel source %s" % local_ip,
                               "tunnel mode ipsec ipv4", "tunnel destination %s" % remote_ip, "tunnel protection ipsec profile %s" % profile_name])

    def removeTunnelOnVR(self, from_vlan=1, to_vlan=103):
        for i in range(from_vlan, to_vlan + 1):
            remote_ip = "10.22.%d.10" % i
            profile = "ecvbwan-%d" % i
            profile_name = "ecvbvti-%d" % i
            tunnel_name = "Tunnel%d" % i
            self.step.genInfo("Remove tunnel configuration: %s on VR" % tunnel_name)
            self.configVRRoute(self.vrs[0]['vr_sess'], routes=["no interface %s" % tunnel_name])
            self.configVRRoute(self.vrs[0]['vr_sess'], routes=["no crypto ipsec profile %s" % profile_name])
            self.configVRRoute(self.vrs[0]['vr_sess'], routes=["no crypto isakmp key ecorg address %s" % remote_ip])
            self.configVRRoute(self.vrs[0]['vr_sess'], routes=["no crypto isakmp profile  %s" % profile])

    def configureTunnelVTIOnApp(self, spsession, from_vlan=1, to_vlan=103):
        for i in range(from_vlan, to_vlan + 1):
            ipsec_tunnel_name = "ipsec_%d" % i
            vti_name = "vti%d" % i
            vti_ip = "172.2.%d.2" % i
            self.step.genInfo("Create ipsec tunnel: %s and related vti: %s" % (ipsec_tunnel_name, vti_name))
            self.createIpsecTunnelCLI(spsession, tunnel_name=ipsec_tunnel_name, s_ip="10.22.%d.10" % i, d_ip="10.22.%d.254" % i, key="ecorg")
            time.sleep(60)
            self.verifyIpsecTunnelUp(spsession, tunnel=ipsec_tunnel_name)

            self.createVTIInterfaceCLI(self.spsessions[1], local_ip=vti_ip, ipsec_tunnel=ipsec_tunnel_name, vti_interface=vti_name, interface_type="wan", zone=i)
            self.verifyVTIInterface(self.spsessions[1], vti_interface=vti_name, ip_address=vti_ip)
            self.spsessions[1].execute("show tunnel %s ipsec sas" % ipsec_tunnel_name)
            self.vrs[0]['vr_sess'].execute("show ip interface brief Tunnel%s" % i)
            self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel%s" % i)

    def removeTunnelVTIOnApp(self, from_vlan=1, to_vlan=103):
        for i in range(from_vlan, to_vlan + 1):
            ipsec_tunnel_name = "ipsec_%d" % i
            vti_name = "vti%d" % i
            self.step.genInfo("Remove ipsec tunnel: %s and related vti: %s" % (ipsec_tunnel_name, vti_name))
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface=vti_name)
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name=ipsec_tunnel_name)

    def configureVLANOnVR(self, session, from_vlan=1, to_vlan=103, interface_name="GigabitEthernet1"):
        self.step.genStep("Config VLANs on VR")
        session.execute('conf t')
        for vlan_id in range(from_vlan, to_vlan + 1):
            vlan_name = "%s.%d" % (interface_name, vlan_id)
            vlan_ip = "10.22.%d.254" % vlan_id
            session.execute('no interface %s' % vlan_name)
            session.execute('interface %s' % vlan_name)
            # NOTE: make sure to execute 'encapsulation dot1Q ...' before the 'ip address ...'
            session.execute('encapsulation dot1Q %s' % vlan_id)
            session.execute('no shut')
            session.execute('ip address %s 255.255.255.0' % vlan_ip)
            session.execute('exit')
        session.execute('end')
        session.execute('write mem')
        time.sleep(10)
        session.execute("term len 0")
        ret = session.execute('show run | section interface %s' % interface_name)
        self.step.genInfo("\r\n" + ret + "\r\n")

    def removeVLANOnVR(self, session, from_vlan=1, to_vlan=103, interface_name="GigabitEthernet1"):
        self.step.genStep("Remove VLAN on VR")
        session.execute('conf t')
        for vlan_id  in range(from_vlan, to_vlan + 1):
            vlan_name = "%s.%d" % (interface_name, vlan_id)
            tunnel_name = "Tunnel%d" % vlan_id
            session.execute('no interface %s' % vlan_name)
            session.execute('no ip route %s 255.255.255.255 %s' % (self.tb_para["tgb-eth1"], tunnel_name))
        session.execute('exit')
        session.execute('end')
        session.execute('write mem')
        time.sleep(10)
        session.execute("term len 0")
        ret = session.execute('show run | section interface %s' % interface_name)
        self.step.genInfo("\r\n" + ret + "\r\n")

    def tearDown_Case(self):
        try:
            ret = appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deployment, self.sps[1])
            self.step.genInfo("Post API return value: %s" % ret)
            self.removeTunnelVTIOnApp(from_vlan=103, to_vlan=113)
            self.removeTunnelOnVR(from_vlan=103, to_vlan=113)
            self.removeVLANOnVR(self.vrs[0]["vr_sess"], from_vlan=103, to_vlan=113)

            self.addFirewallZoneByRest(zones={})

            json_data = {}
            appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




