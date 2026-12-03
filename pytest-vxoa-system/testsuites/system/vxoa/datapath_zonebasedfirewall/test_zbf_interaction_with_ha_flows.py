import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf_ha,
    pytest.mark.systemtest_vxoa_zbf_common_ha,
    pytest.mark.test_zbf_interaction_with_ha_flows
]
class TestZbfInteractionHAFlows(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-43626:Check ZFW interaction with HA flows
    author: zdai
    """

    def init(self):
        self.tgs_name = ['offshore2-tga', 'offshore2-tgb']
        self.ol_name = self.drive_data['overlays'][0]
        self.apply_overlays = {self.overlays[0]: None}  # Overlay Business
        self.tunnelUpCount = 4
        self.zones = ["LANzone", "WANzone", "INETzone", "default"]  # self.drive_data['zones']
        self.zone_ids = [1, 2, 3, 0]  # LANzone", "WANzone", "INETzone", Default

        # self.route_priority = '20000'
        self.route_rx_action = "to_%s_%s" % (self.sps[0]['name'], self.overlays[0])
        self.route_tx_action = "to_%s_%s" % (self.sps[2]['name'], self.overlays[0])
        self.security_priority = '10'
        self.security_map = '%s to %s (%s_%s)' % (self.zones[0], self.zones[2], self.zone_ids[0], self.zone_ids[2])
        self.security_action = 'Allow'
        self.security_reason = 'Policy'

        self.beyond_8192 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0357')))
        self.gms_version = GmsTestGlobals.getGMSVersion()

        self.sys_mode = 'router-inline'

    def __enableOverlayManager(self):
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, {'enable': True})

    def __enableSubnetSharingAndAddLocal(self):
        subents = {"auto_subnet":{"self":True,"add_local_lan":True,"add_local_wan":True}}
        list(map(lambda x: appliancePostByIndex(RestURL.SYSTEM, subents, x), self.sp_names))

    def __addZones(self, zones):
        zones_dict = {}
        for i, zone in enumerate(zones):
            zones_dict[str(i+1)] = {'name': zone}
        postGmsRestSession(GmsRestURL.ZONES, zones_dict)

    def __addOverlays(self):
        zones_rest = getGmsRestSession(GmsRestURL.ZONES)
        business_zoneid = int(list(zones_rest.keys())[list(zones_rest.values()).index({'name': self.zones[1]})])
        ol_business = {'name': self.ol_name,
                       'wanPorts': {"primary": ["2"], "backup": []},
                       'boostTraffic': True,
                       'zoneId': business_zoneid,
                       'overlayFallbackOption': '1',
                       'internetPolicy': {"policyList": ["local_breakout", "backhaul_via_overlay"], "localBreakout": {"primary": ["1"], "backup": []}},
                       'match': {"overlayAcl": "{\"data\":{\"Overlay_Business\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.gms_rest.removeApplyOverlay()
        self.gms_rest.delOverlays()
        self.gms_rest.addOverlay(ol_business)

    def __disableIpsla(self):
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, {'enableIpslaRuleOrchestration': False})

    def setInterfaceZone(self, intf_zone={}, restore=False, app=None):
        """
        Assign zone to interface   #self.sps
        :param intf_zone: {interface: zone_id} e.g. {'lan0':'1'} or {} to reset zones to default
        """
        if app is None:
            app = [self.sps[0]]
        else:
            pass

        for index, sp in enumerate(app):
            spsessions = ApplianceSession(sp)
            self.step.genStep(
                "Add zones to interfaces. %s. ('Default': '0', 'LANzone':'1', 'WANzone:'2', 'INETzone':'3')" % intf_zone)
            init_script = [x for x in sp['init_script'].splitlines() if 'system rout' in x]
            running_config = [x for x in spsessions.execute("show running-config").splitlines() if 'system rout' in x]
            if restore:
                # Restore interfaces with init_script config
                cmds = ['no system router rtr1', 'no system router rtr2', 'no system router rtr3',
                        'no system router rtr4'] + init_script
                list(map(lambda x: spsessions.execute(x), cmds))
            else:
                intf_rest = None
                if intf_zone == {}:
                    intf_zone = {'lan0': '0', 'lan1': '0', 'wan0': '0', 'wan1': '0'}
                for intf, zone in list(intf_zone.items()):
                    # Assign zones to pppoe interface
                    if intf.startswith("ppp"):
                        rtr_name = re.findall(r'rtr\d', [x for x in running_config if intf in x][0])[0]
                        cmd = "system router " + rtr_name + " pppoe " + re.findall(r'\d', intf)[0] + " zone " + zone
                        spsessions.execute(cmd)
                        continue
                    # Assign zones to lan/wan, vlan, sub interface
                    if intf_rest == None:
                        intf_rest = applianceGetBySp(RestURL.NETWORK_INTERFACES, sp)['ifInfo']
                        self.step.genInfo(intf_rest)
                    for ifinfo in intf_rest:
                        if ifinfo['ifname'] == intf:
                            rtr_ip = ifinfo['ipv4']
                            break
                    rtr_name = re.findall(r'rtr\d', [x for x in running_config if rtr_ip in x][0])[0]
                    # cmd = re.findall(r'.*ip [.\d]+ ',filter(lambda x: 'ip' in x and rtr_ip in x, running_config)[0])[0] + "zone " + zone
                    cmd = "system router %s ip %s zone %s" % (rtr_name, rtr_ip, zone)
                    spsessions.execute(cmd)

    def configSecurityPolicy(self):
        SecuPolc = {
            "data": {
                "map1": {
                    "2_1": {
                        "self": "2_1",
                        "prio": {
                            "10": {
                                "match": {
                                    "acl": ""
                                },
                                "self": 10,
                                "misc": {
                                    "rule": "enable",
                                    "logging": "disable",
                                    "logging_priority": "0"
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
                                "self": 65535,
                                "misc": {
                                    "rule": "enable",
                                    "logging": "disable",
                                    "logging_priority": "0"
                                },
                                "comment": "",
                                "gms_marked": False,
                                "set": {
                                    "action": "deny"
                                }
                            }
                        }
                    },
                    "self": "map1",
                    "1_2": {
                        "self": "1_2",
                        "prio": {
                            "10": {
                                "match": {
                                    "acl": ""
                                },
                                "self": 10,
                                "misc": {
                                    "rule": "enable",
                                    "logging": "disable",
                                    "logging_priority": "0"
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
                                "self": 65535,
                                "misc": {
                                    "rule": "enable",
                                    "logging": "disable",
                                    "logging_priority": "0"
                                },
                                "comment": "",
                                "gms_marked": False,
                                "set": {
                                    "action": "deny"
                                }
                            }
                        }
                    },
                    "1_3": {
                        "self": "1_3",
                        "prio": {
                            "10": {
                                "match": {
                                    "acl": ""
                                },
                                "self": 10,
                                "misc": {
                                    "rule": "enable",
                                    "logging": "disable",
                                    "logging_priority": "0"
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
                                "self": 65535,
                                "misc": {
                                    "rule": "enable",
                                    "logging": "disable",
                                    "logging_priority": "0"
                                },
                                "comment": "",
                                "gms_marked": False,
                                "set": {
                                    "action": "deny"
                                }
                            }
                        }
                    },
                    "3_1": {
                        "self": "3_1",
                        "prio": {
                            "10": {
                                "match": {
                                    "acl": ""
                                },
                                "self": 10,
                                "misc": {
                                    "rule": "enable",
                                    "logging": "disable",
                                    "logging_priority": "0"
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
                                "self": 65535,
                                "misc": {
                                    "rule": "enable",
                                    "logging": "disable",
                                    "logging_priority": "0"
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
            }
        }
        list(map(lambda x: appliancePostByIndex(RestURL.SECURITY_MAPS, SecuPolc, x), ['a', 'b', 'c']))

    def configureHA(self):
        self.preConfig()
        self.step.genStep('Configure HA')
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        a_ne = [x for x in appliances if x['hostName'].endswith('A')][0]['id']
        b_ne = [x for x in appliances if x['hostName'].endswith('B')][0]['id']
        c_ne = [x for x in appliances if x['hostName'].endswith('C')][0]['id']
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']

        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % a_ne, {"overlaySettings": {"ipsecUdpPort": "10003"}})
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % c_ne, {"overlaySettings": {"ipsecUdpPort": "10004"}})
        a_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % a_ne)
        b_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % b_ne)
        c_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % c_ne)
        a_deployment['sysConfig']['haIf'] = 'wan1'
        c_deployment['sysConfig']['haIf'] = 'wan1'

        a_deployment['modeIfs'].append({"devNum": "rtr3", "ifName": "wan1", "applianceIPs": [
            {"ip": self.tb_para['vxa1-wan1-ip'], "mask": 30, "wanNexthop": self.tb_para['vxc1-lan1-ip'], "dhcp": False,
             "lanSide": False, "wanSide": True, "label": "", "harden": 0, "behindNAT": "none",
             "maxBW": {"outbound": "50000", "inbound": ""}, "haif": True, "vlan": 100}], "side": "wan"})
        a_deployment['modeIfs'].append({"devNum": "rtr4", "ifName": "wan1", "applianceIPs": [
            {"ip": self.tb_para['vxa1-lan1-ip'], "mask": 30, "wanNexthop": "", "dhcp": False, "lanSide": True,
             "wanSide": False, "label": "", "harden": 0, "behindNAT": "none", "maxBW": {}, "haif": True,
             "vlan": 101}], "side": "lan"})
        c_deployment['modeIfs'].append({"devNum": "rtr3", "ifName": "wan1", "applianceIPs": [
            {"ip": self.tb_para['vxc1-wan1-ip'], "mask": 30, "wanNexthop": self.tb_para['vxa1-lan1-ip'], "dhcp": False,
             "lanSide": False, "wanSide": True, "label": "", "harden": 0, "behindNAT": "none",
             "maxBW": {"outbound": "50000", "inbound": ""}, "haif": True, "vlan": 101}], "side": "wan"})
        c_deployment['modeIfs'].append({"devNum": "rtr4", "ifName": "wan1", "applianceIPs": [
            {"ip": self.tb_para['vxc1-lan1-ip'], "mask": 30, "wanNexthop": "", "dhcp": False, "lanSide": True,
             "wanSide": False, "label": "", "harden": 0, "behindNAT": "none", "maxBW": {}, "haif": True,
             "vlan": 100}], "side": "lan"})

        a_deployment['modeIfs'][1]['applianceIPs'][0]["behindNAT"] = 'auto'
        if 'brifs' in list(b_deployment['modeIfs'][0]['applianceIPs'][0].keys()):
            b_deployment['modeIfs'][0]['applianceIPs'][0]['brifs']['wan0']["behindNAT"] = 'auto'
        else:
            b_deployment['modeIfs'][0]['applianceIPs'][0]["behindNAT"] = 'auto'
            self.step.genInfo("b_deployment:%s" % b_deployment)

        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % a_ne, a_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % b_ne, b_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % c_ne, c_deployment)
        postGmsRestSession(GmsRestURL.HAGROUPS, {
            "0": {"appliances": [{"nePk": a_ne, "haIf": "wan1"}, {"nePk": c_ne, "haIf": "wan1"}],
                  "subnet": self.tb_para['ha_subnet']}})

        self.step.genInfo("Sleep 60 seconds.")
        time.sleep(60)

        self.step.genInfo("Modify label on deployment for HA deployment")
        self.spsessions[0].execute("no cli session paging enable")
        output = self.spsessions[0].execute("show running-config")
        interface = [x for x in output.split('\r\n') if x.strip().startswith('system router rtr') and x.strip().endswith('create interface wan1 wan')][0].split()[2]
        self.spsessions[0].execute(("system router %s ip " + lab_credentials.get('ip_0871') + " label 2") % interface)
        self.spsessions[1].execute("no cli session paging enable")
        output = self.spsessions[1].execute("show running-config")
        interface = \
            [x for x in output.split('\r\n') if x.strip().startswith('system router rtr') and x.strip().endswith('create interface wan1 wan')][0].split()[2]
        self.spsessions[1].execute(("system router %s ip " + lab_credentials.get('ip_0873') + " label 1") % interface)

        self.step.genStep("Config Overlay Manager Settings  tunnel to ipsec_udp")
        manager_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)

        if self.gms_version.startswith('8.8.3') and manager_data['overwriteExistingTunnels'] is False:
            manager_data = {
                "enableInterRegionRouting": False,
                "settings": {
                    "1": {
                        "admin": "up",
                        "retryCount": 30,
                        "dscp": "be",
                        "autoMaxBandwidthEnabled": True,
                        "mode": "ipsec_udp",
                        "udpDestinationPort": 4163,
                        "udpFlows": 256,
                        "ipsecAntiReplayWindow": "1024",
                        "authenticationAlgorithm": "sha1",
                        "encryptionAlgorithm": "",
                        "autoMtu": True,
                        "mtu": 900,
                        "reorderWait": 100,
                        "selectedFec": "disable",
                        "fecMaxRatio": 10,
                        "fecMinRatio": 0,
                        "dhgroup": "14",
                        "dpdDelay": 10,
                        "dpdRetry": 5,
                        "exchangeMode": "main",
                        "fastfailWaitBase": 150,
                        "fastfailWaitRtt": 5,
                        "idStr": "",
                        "idType": "address",
                        "ikeAuthenticationAlgorithm": "sha1",
                        "ikeEncryptionAlgorithm": "default",
                        "ikeLifetime": 360,
                        "jitter": 0,
                        "latency": 0,
                        "lifebytes": 0,
                        "lifetime": 360,
                        "lossVal": 0,
                        "ikeVersion": 1,
                        "ikeIdLocal": "",
                        "ikeIdRemote": "",
                        "pfs": True,
                        "pfsgroup": "14",
                        "selectedFastfail": 1
                    },
                    "2": {
                        "admin": "up",
                        "retryCount": 30,
                        "dscp": "be",
                        "autoMaxBandwidthEnabled": True,
                        "mode": "ipsec_udp",
                        "udpDestinationPort": 4163,
                        "udpFlows": 256,
                        "ipsecAntiReplayWindow": "1024",
                        "authenticationAlgorithm": "sha1",
                        "encryptionAlgorithm": "",
                        "autoMtu": True,
                        "mtu": 900,
                        "reorderWait": 100,
                        "selectedFec": "disable",
                        "fecMaxRatio": 10,
                        "fecMinRatio": 0,
                        "dhgroup": "14",
                        "dpdDelay": 10,
                        "dpdRetry": 5,
                        "exchangeMode": "main",
                        "fastfailWaitBase": 150,
                        "fastfailWaitRtt": 5,
                        "idStr": "",
                        "idType": "address",
                        "ikeAuthenticationAlgorithm": "sha1",
                        "ikeEncryptionAlgorithm": "default",
                        "ikeLifetime": 360,
                        "jitter": 0,
                        "latency": 0,
                        "lifebytes": 0,
                        "lifetime": 360,
                        "lossVal": 0,
                        "ikeVersion": 1,
                        "ikeIdLocal": "",
                        "ikeIdRemote": "",
                        "pfs": True,
                        "pfsgroup": "14",
                        "selectedFastfail": 1
                    },
                    "3": {
                        "admin": "up",
                        "retryCount": 30,
                        "dscp": "be",
                        "autoMaxBandwidthEnabled": True,
                        "mode": "ipsec_udp",
                        "udpDestinationPort": 4163,
                        "udpFlows": 256,
                        "ipsecAntiReplayWindow": "1024",
                        "authenticationAlgorithm": "sha1",
                        "encryptionAlgorithm": "",
                        "autoMtu": True,
                        "mtu": 900,
                        "reorderWait": 100,
                        "selectedFec": "disable",
                        "fecMaxRatio": 10,
                        "fecMinRatio": 0,
                        "dhgroup": "14",
                        "dpdDelay": 10,
                        "dpdRetry": 5,
                        "exchangeMode": "main",
                        "fastfailWaitBase": 150,
                        "fastfailWaitRtt": 5,
                        "idStr": "",
                        "idType": "address",
                        "ikeAuthenticationAlgorithm": "sha1",
                        "ikeEncryptionAlgorithm": "default",
                        "ikeLifetime": 360,
                        "jitter": 0,
                        "latency": 0,
                        "lifebytes": 0,
                        "lifetime": 360,
                        "lossVal": 0,
                        "ikeVersion": 1,
                        "ikeIdLocal": "",
                        "ikeIdRemote": "",
                        "pfs": True,
                        "pfsgroup": "14",
                        "selectedFastfail": 1
                    }
                },
                "ipsecUdpPortIncrement": 10,
                "pollingInterval": 60,
                "ipsecUdpGlobalPort": 12000,
                "enableIpslaRuleOrchestration": False,
                "overwriteExistingTunnels": True,
                "autoReclassifyValues": 60,
                "enable": False,
                "enableAutoSaveOnVXOA": True,
                "enableTemplateApply": False,
                "resetAllFlows": False
            }
            ret = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)
            time.sleep(10)
        else:
            manager_data['settings']['1']['mode'] = "ipsec_udp"
            manager_data['settings']['2']['mode'] = "ipsec_udp"
            manager_data['settings']['3']['mode'] = "ipsec_udp"
            ret = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)

        self.__configurePublic()
        self.__configureTG()

    def __configureTG(self):
        self.step.genInfo("Change network on tg")
        if self.sys_mode == 'router-inline':
            dest_mode = 'inline'
        else:
            dest_mode = 'bridge'
        self.tgs[1]['tgsess'].execute(
            "yes | cp -rf /root/network_backup/%s/*eth* /etc/sysconfig/network-scripts/" % dest_mode)
        self.tgs[1]['tgsess'].execute("service network restart")

    def preConfig(self, restore=False):
        if restore:
            for num, sess in enumerate(self.spsessions):
                cmds = [x for x in self.sps[num]['init_script'].split('\r\n') if "label" in x]
                list(map(lambda x: sess.execute(x), cmds))
                sess.execute('write memory')
        else:
            spb_command = ['system bandwidth wan0 max 50000',
                           'system router rtr1 create interface wan0 wan',
                           ('system router rtr1 ip ' + lab_credentials.get('ip_0867') + ' /24 nexthop ' + lab_credentials.get('ip_0866') + ' vlan 0'),
                           ('system router rtr1 ip ' + lab_credentials.get('ip_0867') + ' inbound-max-bw 0'),
                           ('system router rtr1 ip ' + lab_credentials.get('ip_0867') + ' label 1'),
                           ('system router rtr1 ip ' + lab_credentials.get('ip_0867') + ' outbound-max-bw 50000'),
                           'system router rtr2 create interface lan0 lan',
                           ('system router rtr2 ip ' + lab_credentials.get('ip_0869') + ' /24 nexthop 0.0.0.0 vlan 0'),
                           ('system router rtr2 ip ' + lab_credentials.get('ip_0869') + ' inbound-max-bw 0'),
                           ('system router rtr2 ip ' + lab_credentials.get('ip_0869') + ' label 4'),
                           ('system router rtr2 ip ' + lab_credentials.get('ip_0869') + ' outbound-max-bw 0'),
                           'system router rtr3 create interface wan1 wan',
                           ('system router rtr3 ip ' + lab_credentials.get('ip_0878') + ' /24 nexthop ' + lab_credentials.get('ip_0877') + ' vlan 0'),
                           ('system router rtr3 ip ' + lab_credentials.get('ip_0878') + ' inbound-max-bw 0'),
                           ('system router rtr3 ip ' + lab_credentials.get('ip_0878') + ' label 2'),
                           ('system router rtr3 ip ' + lab_credentials.get('ip_0878') + ' outbound-max-bw 50000'),
                           'system router rtr4 create interface lan1 lan',
                           ('system router rtr4 ip ' + lab_credentials.get('ip_0881') + ' /24 nexthop 0.0.0.0 vlan 0'),
                           ('system router rtr4 ip ' + lab_credentials.get('ip_0881') + ' inbound-max-bw 0'),
                           ('system router rtr4 ip ' + lab_credentials.get('ip_0881') + ' label 4'),
                           ('system router rtr4 ip ' + lab_credentials.get('ip_0881') + ' outbound-max-bw 0'),
                           'system routing inline',
                           'write memory',
                           'reboot']
            list(map(lambda x: self.spsessions[1].execute(x), spb_command))
            self.step.genInfo("Waiting 60s rebooting...")
            time.sleep(60)
            for i in range(30):
                try:
                    self.sps[1] = ApMgmGlobals.getApplianceByIndex('b')
                    self.spb_session = ApplianceSession(self.sps[1])
                    self.spsessions[1] = ApplianceSession(self.sps[1])
                    break
                except Exception as e:
                    self.step.genInfo("Exception:%s" % e)
                    self.step.genInfo("Sleep 10s, try again.")
                    time.sleep(10)
                i += 1
                if i == 29:
                    raise Exception(e)

    def __configurePublic(self):
        wan0_ips = [self.tb_para['SP1_APPIP'], self.tb_para['SP2_APPIP']]
        wan0_pips = [self.tb_para['SP1_WAN0_PUBLICIP'], self.tb_para['SP2_WAN0_PUBLICIP']]
        for i, app in enumerate([0, 2]):
            self.sys_mode = getSystemMode(self.spsessions[app])
            if self.sys_mode == 'router-inline':
                dev = 'wan0'
            elif self.sys_mode == 'bridge':
                dev = 'bvi0'
            configure_content = (
                    '{\n'
                    '"cache": {\n'
                    '    "%s": {\n'
                    '        "localIpAddress": "%s",\n'
                    '        "publicIpAddress": "%s"\n'
                    '            }\n'
                    '        }\n'
                    '}\n'
                    % (dev, wan0_ips[i], wan0_pips[i])
            )
            applianceCliToShell(self.spsessions[app])
            self.spsessions[app].execute("echo '%s' > /var/opt/tms/.public_ips" % configure_content)
            applianceShellToCli(self.spsessions[app])

    def removeHA(self):
        a_deployment = {
          "sysConfig": {
            "mode": "router",
            "bonding": False,
            "tenG": False,
            "maxBW": "4000",
            "maxInBWEnabled": False,
            "maxInBW": "",
            "useMgmt0": False,
            "propagateLinkDown": False,
            "singleBridge": False,
            "inline": True,
            "license": {
              "ecMini": False,
              "ecPlus": False,
              "ecBoost": False,
              "ecBoostBW": 0
            }
          },
          "modeIfs": [
            {
              "devNum": "rtr1",
              "ifName": "lan0",
              "ifSide": "lan",
              "applianceIPs": [
                {
                  "ip": (lab_credentials.get('ip_0860')),
                  "mask": "24",
                  "subif": None,
                  "wanNexthop": "",
                  "wanSide": False,
                  "lanSide": True,
                  "dhcp": False,
                  "harden": 0,
                  "behindNAT": "none",
                  "label": "4",
                  "maxBW": {},
                  "zone": 0,
                  "comment": ""
                }
              ]
            },
            {
              "devNum": "rtr2",
              "ifName": "wan0",
              "ifSide": "wan",
              "applianceIPs": [
                {
                  "ip": (lab_credentials.get('ip_0865')),
                  "mask": "24",
                  "subif": None,
                  "wanNexthop": (lab_credentials.get('ip_0864')),
                  "wanSide": True,
                  "lanSide": False,
                  "dhcp": False,
                  "harden": 0,
                  "behindNAT": "auto",
                  "label": "1",
                  "maxBW": {
                    "outbound": "50000"
                  },
                  "zone": 0,
                  "comment": ""
                }
              ]
            }
          ],
          "dpRoutes": []
        }
        c_deployment = {
          "sysConfig": {
            "mode": "router",
            "bonding": False,
            "tenG": False,
            "maxBW": "4000",
            "maxInBWEnabled": False,
            "maxInBW": "",
            "useMgmt0": False,
            "propagateLinkDown": False,
            "singleBridge": False,
            "inline": True
          },
          "modeIfs": [
            {
              "devNum": "rtr1",
              "ifName": "lan0",
              "ifSide": "lan",
              "applianceIPs": [
                {
                  "ip": (lab_credentials.get('ip_0861')),
                  "mask": "24",
                  "subif": None,
                  "wanNexthop": "",
                  "wanSide": False,
                  "lanSide": True,
                  "dhcp": False,
                  "harden": 0,
                  "behindNAT": "none",
                  "label": "4",
                  "maxBW": {},
                  "zone": 0,
                  "comment": ""
                }
              ]
            },
            {
              "devNum": "rtr2",
              "ifName": "wan0",
              "ifSide": "wan",
              "applianceIPs": [
                {
                  "ip": (lab_credentials.get('ip_0876')),
                  "mask": "24",
                  "subif": None,
                  "wanNexthop": (lab_credentials.get('ip_0875')),
                  "wanSide": True,
                  "lanSide": False,
                  "dhcp": False,
                  "harden": 0,
                  "behindNAT": "none",
                  "label": "2",
                  "maxBW": {
                    "outbound": "50000"
                  },
                  "zone": 0,
                  "comment": ""
                }
              ]
            }
          ]
        }
        self.step.genStep('Unconfigure HA')
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        a_ne = [x for x in appliances if x['hostName'].endswith('A')][0]['id']
        c_ne = [x for x in appliances if x['hostName'].endswith('C')][0]['id']

        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % a_ne, a_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % c_ne, c_deployment)
        postGmsRestSession(GmsRestURL.HAGROUPS, {})

        self.step.genInfo("Sleep 60 seconds.")
        time.sleep(60)

        self.step.genInfo("Verify inbound port forwarding rules gone after HA deployment unconfigured")
        self.spsessions[0].execute("no cli session paging enable")
        output = self.spsessions[0].execute("show system dnat-rules")
        assert_false((lab_credentials.get('ip_0865') + "/32") in output)

    def configVRRP(self,restore=False):
        if restore:
            self.step.genStep('Restore VRRP')
            spa_commands = ['no interface lan0 vrrp 50']
            list(map(lambda x: self.spsessions[0].execute(x), spa_commands))

            spc_commands = ['no interface lan0 vrrp 50']
            list(map(lambda x: self.spsessions[2].execute(x), spc_commands))
        else:
            self.step.genStep('Config VRRP')
            spa_commands = [('interface lan0 vrrp 50 ip ' + lab_credentials.get('ip_0859')),
                            'interface lan0 vrrp 50 admin up',
                            'no interface lan0 vrrp 50 debug packet-trace',
                            'interface lan0 vrrp 50 description ""',
                            'interface lan0 vrrp 50 preempt',
                            'interface lan0 vrrp 50 priority 130',
                            'interface lan0 vrrp 50 timers advertise 1',
                            'interface lan0 vrrp 50 timers holddown 10']
            list(map(lambda x: self.spsessions[0].execute(x), spa_commands))

            spc_commands = [('interface lan0 vrrp 50 ip ' + lab_credentials.get('ip_0859')),
                            'interface lan0 vrrp 50 admin up',
                            'no interface lan0 vrrp 50 debug packet-trace',
                            'interface lan0 vrrp 50 description ""',
                            'interface lan0 vrrp 50 preempt',
                            'interface lan0 vrrp 50 priority 120',
                            'interface lan0 vrrp 50 timers advertise 1',
                            'interface lan0 vrrp 50 timers holddown 10']
            list(map(lambda x: self.spsessions[2].execute(x), spc_commands))

    def changeVRRPPriority(self, priority, role, sp_index):
        self.step.genStep("Change VRRP priority to %s." % priority)
        self.spsessions[sp_index].execute("interface lan0 vrrp 50 priority %s" % priority)
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)
        self.step.genStep("Verify appliance role is changed to %s." % role)
        response = self.spsessions[sp_index].execute("show vrrp brief")
        return (role in response)

    def sendTraffic(self):
        """
        Send icmp, tcp, udp traffic
        """
        self.step.genStep("Send ping traffic, src: %s, dst: %s." % (self.src_ip, self.dst_ip))
        self.src_sess.execute("nohup ping %s > /dev/null &" % self.dst_ip)
        time.sleep(5)

    def test_zbf_interaction_with_ha_flows(self):
        """
        1. ecv_A and ecv_C are edge HA with ecv_A as VRRP master
        2. Make the tunnel traffic goes through the wan0 of ecv_C and internet breakout traffic goes through ecv_A
        3. Lan interfaces are in LAN zone, overlay is in WAN zone and internet breakout interface is INET zone.
           Make sure that LAN to WAN and LAN to INET zone traffic is allowed bidirectionally.
        4. Ping from tgA to tgB and make sure that it's succesful [tga to ecv_A to ecv_C to overlay tunnel]
        5. Now deny the traffic between LAN to WAN zone on ecv_A
        6. Make sure that ping from tgA to tgB is not going through
        7. Now make ecv_C as VRRP master
        8. ping from tgA to gmail.com, make sure that it's succesful [tga to ecv_C to ecv_A to pass_through tunnel]
        9. Now deny the traffic between LAN to INET zone on ecv_C
        10.  ping from tgA to gmail.com, make sure that it's not succesful

        Notes:
        SSH session is getting dropped, when the flow is reclassified from overlay1 to overlay2, specifically when overlay1 and overlay2 are in different zones.
        :return:
        """

        self.step.genStep("Enable Overlay Manager.")
        self.__enableOverlayManager()
        self.step.genStep("Enable subnet sharing and add local subnets.")
        self.__enableSubnetSharingAndAddLocal()
        self.step.genStep("Add zones: %s." % self.zones)
        self.__addZones(self.zones)
        # self.step.genStep("Add service name: %s." % self.service_name)
        # self.__addServiceName()
        self.step.genStep("Add Overlays: %s." % self.ol_name)
        self.__addOverlays()
        self.step.genStep("Disable ipsla.")
        self.__disableIpsla()
        # ecv_A and ecv_C are edge HA with ecv_A as VRRP master
        self.configureHA()
        self.configVRRP()

        # Apply overlay to SP1,SP2 and SP3
        self.applyOverlays()
        self.verifyTunnelsUpCount([self.spb_session], self.tunnelUpCount, interval=10)
        # Make the tunnel traffic goes through the wan0 of ecv_C and internet breakout traffic goes through ecv_A
        # Lan interfaces are in LAN zone, overlay is in WAN zone and internet breakout interface is INET zone.
        self.step.genStep("Config zone")
        self.intf_zone = {'lan0': self.zone_ids[0], 'wan0': self.zone_ids[2]}  # ["LANzone", "WANzone", "INETzone"]
        self.setInterfaceZone(self.intf_zone, app=self.sps)
        self.intf_zone = {'lan1': self.zone_ids[0], 'wan1': self.zone_ids[2]}  # ["LANzone", "WANzone", "INETzone"]
        self.setInterfaceZone(self.intf_zone, app=[self.sps[1]])
        # Make sure that LAN to WAN and LAN to INET zone traffic is allowed bidirectionally.
        self.configSecurityPolicy()

        # Ping from tgA to tgB and make sure that it's successful [tga -> ecv_A -> ecv_C ->tunnel -> ecv_B]
        self.dst_ip = (lab_credentials.get('ip_0870'))
        self.sendTraffic()
        self.verifyFlowDetail(app="c")  # tga -> tgb
        self.abortTraffic()

        # Now deny the traffic between LAN to WAN zone on ecv_A

        # Make sure that ping from tgA to tgB is not going through

        # Now make ecv_C as VRRP master
        self.changeVRRPPriority(priority=160, role="master", sp_index=2)
        # ping from tgA to gmail.com, make sure that it's successful [tga to ecv_C to ecv_A to pass_through tunnel]

        # Now deny the traffic between LAN to INET zone on ecv_C
        # ping from tgA to gmail.com, make sure that it's not successful

    def __delZones(self):
        postGmsRestSession(GmsRestURL.ZONES, {})

    def tearDown(self):
        self.sys_mode = 'bridge'
        self.__delZones()
        if self.src_sess != None and self.dst_sess != None:
            self.abortTraffic()
            list(map(lambda x: x.close(), [self.src_sess, self.dst_sess]))
        self.changeVRRPPriority(priority=120, role="backup", sp_index=2)
        self.gms_rest.removeApplyOverlay()
        self.removeHA() 
        self.configVRRP(restore=True)