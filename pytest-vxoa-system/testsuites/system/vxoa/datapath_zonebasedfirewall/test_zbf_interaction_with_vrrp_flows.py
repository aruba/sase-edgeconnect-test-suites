import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf_ha,
    pytest.mark.systemtest_vxoa_zbf_common_ha,
    pytest.mark.test_zbf_interaction_with_vrrp_flows
]
class TestZbfInteractionHAFlows(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-43626:Check ZFW interaction with HA flows
    author: zdai
    """

    def init(self):
        self.tgs_name = ['tga', 'tgb']
        self.ol_name = self.drive_data['overlays'][0]
        self.apply_overlays = {self.overlays[0]: ['a', 'b', 'c']}  # Overlay Business
        self.tunnelUpCount = 4
        self.zones = ["LANzone", "WANzone", "INETzone", "default"]  # self.drive_data['zones']
        self.zone_ids = [1, 2, 3, 0]  # LANzone", "WANzone", "INETzone", Default

        self.route_priority = '20001'
        self.route_rx_action = "to_%s_%s" % (self.sps[1]['name'], self.overlays[0])
        self.route_tx_action = "to_%s_%s" % (self.sps[1]['name'], self.overlays[0])
        self.security_priority = '10'
        self.security_map = '%s to %s (%s_%s)' % (self.zones[0], self.zones[1], self.zone_ids[0], self.zone_ids[1])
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
                       'wanPorts': {"primary": ["2", "1"], "backup": []},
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
                           'no system router rtr1',
                           'no system router rtr2',
                           'no system router rtr3',
                           'no system router rtr4',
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
            self.__configureTG()

            self.step.genInfo("Waiting 60s rebooting...")
            time.sleep(60)
            self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in ['a', 'b', 'c']]
            self.spb_session = ApplianceSession(self.sps[1])
            self.spsessions = []
            self.spsessions = [ApplianceSession(x) for x in self.sps]

            self.step.genStep("Config NAT")
            self.__configurePublic()
            appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
            self.a_ne = [x for x in appliances if x['hostName'].endswith('A')][0]['id']
            self.b_ne = [x for x in appliances if x['hostName'].endswith('B')][0]['id']
            a_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.a_ne)
            b_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.b_ne)
            for index, tmp in enumerate([{self.a_ne: a_deployment}, {self.b_ne: b_deployment}]):
                for i, info in enumerate(list(tmp.values())[0]['modeIfs']):
                    if list(tmp.values())[0]['modeIfs'][i]['ifName'] == 'wan0':
                        if 'brifs' in list(tmp.values())[0]['modeIfs'][i]['applianceIPs'][0].keys():
                            list(tmp.values())[0]['modeIfs'][i]['applianceIPs'][0]['brifs']['wan0']["behindNAT"] = 'auto'
                        else:
                            list(tmp.values())[0]['modeIfs'][i]['applianceIPs'][0]["behindNAT"] = 'auto'
                self.step.genInfo("key:%s" % list(tmp.keys())[0])
                self.step.genInfo("value:%s" % list(tmp.values())[0])
                postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % list(tmp.keys())[0], list(tmp.values())[0])

    def __configurePublic(self):
        wan0_ips = [self.tb_params['SP1_APPIP'], self.tb_params['SP2_APPIP']]
        wan0_pips = [self.tb_params['SP1_WAN0_PUBLICIP'], self.tb_params['SP2_WAN0_PUBLICIP']]
        for i, app in enumerate([0, 1]):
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
        time.sleep(10)

    def verifyFlowDetail(self, app='b'):
        """
        Verify flow detail is consistent with what is given
        """
        for i,port in enumerate(self.ports):
            assert_true(self.verifyFlowsCount(self.flow_count, app, ports=[port]))
            if self.flow_count != 0:
                act_details = self.getFlowDetailRest(port, app, self.flow_index)
                act_details_general = act_details['General']
                if port not in self.udp_ports:
                    if self.route_priority != None:
                        if self.beyond830 and self.route_priority == '20000':
                            self.route_priority = '20001'
                        pri_key = 'Priority in Map' if "Priority in Map" in act_details_general['Route'] else 'Priority in Map (ACL)'
                        act_details_general['Route'][pri_key] = re.sub(r"\s.*\)", "", act_details_general['Route'][pri_key])
                        self.step.genInfo("Route-Priority, act: %s, exp: %s." % (act_details_general['Route'][pri_key], self.route_priority))
                        assert_equal(act_details_general['Route'][pri_key], self.route_priority)
                    if self.route_rx_action != None:
                        self.step.genInfo("Route-Rx Action, act: %s, exp: %s." % (act_details_general['Route']['Rx Action'], self.route_rx_action))
                        assert_equal(act_details_general['Route']['Rx Action'], self.route_rx_action)
                    if self.route_tx_action != None:
                        self.step.genInfo("Route-Tx Action, act: %s, exp: %s." % (act_details_general['Route']['Tx Action'], self.route_tx_action))
                        assert_equal(act_details_general['Route']['Tx Action'], self.route_tx_action)
                    if self.route_internet_flow != None:
                        self.step.genInfo("Route-Internet flow, act: %s, exp: %s." % (act_details_general['Route']['Internet flow'], self.route_internet_flow))
                        assert_equal(act_details_general['Route']['Internet flow'], self.route_internet_flow)
                    if self.route_wan_routing != None:
                        self.step.genInfo("Route-WAN Routing, act: %s, exp: %s." % (act_details_general['Route']['WAN routing'], self.route_wan_routing))
                        assert_equal(act_details_general['Route']['WAN routing'], self.route_wan_routing)
                    if self.route_lan_routing != None:
                        self.step.genInfo("Route-LAN Routing, act: %s, exp: %s." % (act_details_general['Route']['LAN routing'], self.route_lan_routing))
                        assert_equal(act_details_general['Route']['LAN routing'], self.route_lan_routing)
                if self.security_priority != None:
                    sec_key = 'Priority in Map' if "Priority in Map" in act_details_general['Security'] else 'Priority in Map (ACL)'
                    act_details_general['Security'][sec_key] = re.sub(r"\s.*\)", "", act_details_general['Security'][sec_key])
                    self.step.genInfo("Security-Priority, act: %s, exp: %s." % (act_details_general['Security'][sec_key], self.security_priority))
                    assert_equal(act_details_general['Security'][sec_key], self.security_priority)
                if self.security_map != None:
                    self.step.genInfo("Security-Map, act: %s, exp: %s." % (act_details_general['Security']['Map Name'], self.security_map))
                    assert_equal(act_details_general['Security']['Map Name'], self.security_map)
                if self.security_action != None:
                    self.step.genInfo("Security-Action, act: %s, exp: %s." % (act_details_general['Security']['Action'], self.security_action))
                    assert_equal(act_details_general['Security']['Action'], self.security_action)
                if self.security_reason != None:
                    self.step.genInfo("Security-Reason, act: %s, exp: %s." % (act_details_general['Security']['Reason'], self.security_reason))
                    assert_equal(act_details_general['Security']['Reason'], self.security_reason)
                if self.security_egress_zone != None:
                    self.step.genInfo("Security-Egress Zone, act: %s, exp: %s." % (act_details_general['Security']['Egress Zone'], self.security_egress_zone))
                    assert_equal(act_details_general['Security']['Egress Zone'], self.security_egress_zone)
                if self.security_ingress_zone != None:
                    self.step.genInfo("Security-Ingress Zone, act: %s, exp: %s." % (act_details_general['Security']['Ingress Zone'], self.security_ingress_zone))
                    assert_equal(act_details_general['Security']['Ingress Zone'], self.security_ingress_zone)
                if self.opt_accel_status != None:
                    self.step.genInfo("Optimization-TCP Acceleration Status, act: %s, exp: %s." % (act_details_general['Optimization']['TCP Acceleration Status'], self.opt_accel_status))
                    assert_equal(act_details_general['Optimization']['TCP Acceleration Status'], self.opt_accel_status)
                if self.opt_accel_info != None:
                    self.step.genInfo("Optimization-TCP Acceleration Info, act: %s, exp: %s." % (act_details_general['Optimization']['TCP Acceleration Info'], self.opt_accel_info))
                    assert_equal(act_details_general['Optimization']['TCP Acceleration Info'], self.opt_accel_info)
                if self.opt_accel_configured != None:
                    self.step.genInfo("Optimization-TCP Acceleration Configured, act: %s, exp: %s." % (act_details_general['Optimization']['TCP Acceleration Configured'], self.opt_accel_configured))
                    assert_equal(act_details_general['Optimization']['TCP Acceleration Configured'], self.opt_accel_configured)
                if self.nat_type != None:
                    if self.beyond819:
                        self.step.genInfo("NAT-NAT type, act: %s, exp: %s." % (act_details['NAT']['NAT']['NAT type'], self.nat_type))
                        assert_equal(act_details['NAT']['NAT']['NAT type'], self.nat_type)
                    else:
                        self.step.genInfo("NAT-NAT type, act: %s, exp: %s." % (act_details['NAT']['WAN DNAT']['NAT type'], self.nat_type))
                        assert_equal(act_details['NAT']['WAN DNAT']['NAT type'], self.nat_type)
                if self.nat_direction != None:
                    if self.beyond819:
                        self.step.genInfo("NAT-NAT direction, act: %s, exp: %s." % (act_details['NAT']['NAT']['NAT direction'], self.nat_direction))
                        assert_equal(act_details['NAT']['NAT']['NAT direction'], self.nat_direction)
                    else:
                        self.step.genInfo("NAT-NAT direction, act: %s, exp: %s." % (act_details['NAT']['WAN DNAT']['NAT direction'], self.nat_direction))
                        assert_equal(act_details['NAT']['WAN DNAT']['NAT direction'], self.nat_direction)
                if self.nat_ip != None:
                    if self.beyond819:
                        self.step.genInfo("NAT-NAT IP, act: %s, exp: %s." % (act_details['NAT']['NAT']['NAT IP'], self.nat_ip))
                        assert_equal(act_details['NAT']['NAT']['NAT IP'], self.nat_ip)
                    else:
                        self.step.genInfo("NAT-NAT IP, act: %s, exp: %s." % (act_details['NAT']['WAN DNAT']['NAT IP'], self.nat_ip))
                        assert_equal(act_details['NAT']['WAN DNAT']['NAT IP'], self.nat_ip)
                #self.step.genInfo("Optimization-TCP Acceleration Info, act: %s, exp: %s." % (act_details_general['Optimization']['TCP Acceleration Status'], 'Yes' if port in self.tcp_opt_ports and self.security_action == 'Allow' else 'No'))
                #assert_equal(act_details_general['Optimization']['TCP Acceleration Status'], 'Yes' if port in self.tcp_opt_ports and self.security_action == 'Allow' else 'No')

    def verifyFlowsCount(self, expected, app, loops=10, interval=10, ports=['0'], protocol=None):
        """
        Verify count for flow with specified src/dst ips and port is as expected.
        """
        self.step.genStep("Verify %s flows are generated(src: %s, dst:%s, ports: %s, protocol: %s)." % (expected, self.src_ip, self.dst_ip, ports, protocol))
        for i in range(loops):
            flows_rest = applianceGetByIndex(RestURL.FLOWS, app)['flows']
            self.step.genInfo(flows_rest)
            self.flows = []
            if ports == None:
                self.flows += [x for x in flows_rest if sorted([self.src_ip, self.dst_ip]) == sorted([x[9], x[16]])]
            else:
                for port in ports:
                    self.flows += [x for x in flows_rest if port in [str(x[10]), str(x[17])] and sorted([self.src_ip, self.dst_ip]) == sorted([x[9], x[16]])]
            if protocol != None:
                self.flows = [x for x in self.flows if protocol == x[26]]
            if expected == None:
                return True
            if len(self.flows) == expected:
                return True
            logging.info("---------Loop %s: %s." % (i+1,self.flows))
            time.sleep(interval)
        return False

    def getFlowDetailRest(self, port, app, index=0):
        """
        Get flow details from rest api by specifying src/dst ip and port.
        """
        self.step.genStep("Get flow details(src: %s, dst: %s, port: %s)." % (self.src_ip, self.dst_ip, port))
        flow = sorted(self.flows, key=lambda x: x[0])[index]
        details = {}
        raw_info = applianceGetByIndex(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), app)
        for info in raw_info:
            for tab in list(info.keys()):
                tab = str(tab).strip()
                details[tab] = {}
                for sec in list(info[tab].keys()):
                    sec = str(sec).strip()
                    details[tab][sec] = {}
                    for dtl in info[tab][sec]:
                        for key in list(dtl.keys()):
                            details[tab][sec][str(key).strip()] = ' '.join(str(dtl[key]).replace('<br>', ' ').split())
        self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details

    def test_zbf_interaction_with_vrrp_flows(self):
        """
        1. Have the zones as mentioned in HA case, with ecv_A as VRRP master
        2. ping from tgA to tgB, make sure that ping is going through ecv_A
        3. make ecv_C as VRRP master
        4. ping from tgA to tgB, make sure that ping is going through ecv_C
        5. shut down lan0 on ecv_C
        6. ping from tgA to tgB, make sure that ping is succesful through ecv_A
        7. unshut lan0 on ecv_C
        8. ping from tgA to tgB, make sure that ping goes through ecv_C [due to preemption]

        Notes:
        :return:
        """
        self.dst_sess = self.tgs[1]['tgsess']
        self.dst_ip = "<redacted-ip>"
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

        # Have the zones as mentioned in HA case, with ecv_A as VRRP master
        self.preConfig()
        """
        self.configVRRP()

        # Apply overlay to SP1,SP2 and SP3
        self.applyOverlays()
        self.verifyTunnelsUpCount([self.spb_session], self.tunnelUpCount, interval=10)
        # Make the tunnel traffic goes through the wan0 of ecv_C and internet breakout traffic goes through ecv_A
        # Lan interfaces are in LAN zone, overlay is in WAN zone and internet breakout interface is INET zone.
        self.step.genStep("Config zone")
        self.intf_zone = {'lan0': self.zone_ids[0], 'wan0': self.zone_ids[2]}  # ["LANzone", "WANzone", "INETzone"]
        self.setInterfaceZone(self.intf_zone, app=self.sps)
        # Make sure that LAN to WAN and LAN to INET zone traffic is allowed bidirectionally.
        self.configSecurityPolicy()

        # ping from tgA to tgB, make sure that ping is going through ecv_A
        self.sendTraffic()
        self.verifyFlowDetail(app='a')
        self.abortTraffic()

        # make ecv_C as VRRP master
        self.changeVRRPPriority(priority=160, role="master", sp_index=2)

        self.route_priority = '20001'
        self.route_rx_action = "to_%s_%s" % (self.sps[1]['name'], self.overlays[0])
        self.route_tx_action = "to_%s_%s" % (self.sps[1]['name'], self.overlays[0])
        self.security_priority = '10'
        self.security_map = '%s to %s (%s_%s)' % (self.zones[0], self.zones[1], self.zone_ids[0], self.zone_ids[1])
        self.security_action = 'Allow'
        self.security_reason = 'Policy'

        # ping from tgA to tgB, make sure that ping is going through ecv_C
        self.sendTraffic()
        self.verifyFlowDetail(app='c')
        self.abortTraffic()

        # shut down lan0 on ecv_C
        self.spsessions[2].execute('interface lan0 shutdown')

        self.route_priority = '20001'
        self.route_rx_action = "to_%s_%s" % (self.sps[1]['name'], self.overlays[0])
        self.route_tx_action = "to_%s_%s" % (self.sps[1]['name'], self.overlays[0])
        self.security_priority = '10'
        self.security_map = '%s to %s (%s_%s)' % (self.zones[0], self.zones[1], self.zone_ids[0], self.zone_ids[1])
        self.security_action = 'Allow'
        self.security_reason = 'Policy'

        # ping from tgA to tgB, make sure that ping is succesful through ecv_A
        self.sendTraffic()
        self.verifyFlowDetail(app='a')
        self.abortTraffic()

        # unshut lan0 on ecv_C
        self.spsessions[2].execute('no interface lan0 shutdown')

        self.route_priority = '20001'
        self.route_rx_action = "to_%s_%s" % (self.sps[1]['name'], self.overlays[0])
        self.route_tx_action = "to_%s_%s" % (self.sps[1]['name'], self.overlays[0])
        self.security_priority = '10'
        self.security_map = '%s to %s (%s_%s)' % (self.zones[0], self.zones[1], self.zone_ids[0], self.zone_ids[1])
        self.security_action = 'Allow'
        self.security_reason = 'Policy'

        # ping from tgA to tgB, make sure that ping goes through ecv_C [due to preemption]
        self.sendTraffic()
        self.verifyFlowDetail(app='c')
        self.abortTraffic()

    def __delZones(self):
        postGmsRestSession(GmsRestURL.ZONES, {})

    def tearDown_Case(self):
        self.spsessions[2].execute('no interface lan0 shutdown')
        """
        self.sys_mode = 'bridge'
        self.__delZones()
        self.gms_rest.removeApplyOverlay()
        self.configVRRP(restore=True)
        self.abortTraffic()
        """