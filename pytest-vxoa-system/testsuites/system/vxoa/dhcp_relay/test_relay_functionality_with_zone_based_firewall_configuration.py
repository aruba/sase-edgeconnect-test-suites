import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.systest_dhcp_6,
    pytest.mark.dhcp_relay_6,
    pytest.mark.test_relay_functionality_with_zone_based_firewall_configuration
]
class TestDHCPRelayWithZBF(SystemVxoaDhcpRelayTemp1, TestCase):
    """
    dhcp-relay_49:Verify DHCP Relay functionality with zone based firewall configuration
    author: zdai
    """
    def init(self):
        if self.beyond9200:
            self.zones = ["LANzone", "WANzone"]
            self.zone_ids = [1, 2]  # LANzone", "WANzone",  --> from <redacted-ip> Zone name cannot be 'Default', system is creating 'Default' zone by default
        else:
            self.zones = ["LANzone", "WANzone","default"]
            self.zone_ids = [1, 2, 0]  # LANzone", "WANzone", default
        """
        # self.route_priority = '20001'
        self.route_tx_action = "pass-through"  # % (self.sps[2]['name'], self.overlays[0])
        self.route_rx_action = None
        self.security_priority = '10'
        self.security_map = "%s to %s (%s_%s)" % (self.zones[0], self.zones[1], self.zone_ids[0], self.zone_ids[1])
        self.security_action = 'Deny'
        self.security_reason = 'Policy'
        """
        self.interfaceNO = 0
        self.dhcpserver = [self.wm1_eth1]  # , self.tgb_eth1]
        self.tgInterface = 1
        self.dhcprelayip = self.sp1lan0
        self.wanemnxthop = [self.sp1wan0, "eth1"]
        self.howmuch = 1  # not include default
        self.vlanbegin = int(re.split(r'\.', self.dhcprelayip)[1]) + 1  # 13
        self.dhcpclient = self.tgs[0]
        self.severvlan = True
        self.relayvlan = True
        self.clientvlan = True
        self.dhcprelay = self.spsessions[0]

    def __addZones(self, zones):
        zones_dict = {}
        for i, zone in enumerate(zones):
            zones_dict[str(i+1)] = {'name': zone}
        postGmsRestSession(GmsRestURL.ZONES, zones_dict)

    def configOverlay(self, data=""):
        #Add acl
        self.step.genStep("Add acl on both appliances.")
        for spsession in self.spsessions:
            spsession.execute("no access-list %s 10" % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)

        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        deleteTunnel(self.spsessions)
        self.delTunnelGroup()
        self.cancelBuildtunnel()
        zones_rest = getGmsRestSession(GmsRestURL.ZONES)
        business_zoneid = int(list(zones_rest.keys())[list(zones_rest.values()).index({'name': self.zones[1]})])
        if (data == ""):
            data = {"name": "test_relay",
                    "zoneId": business_zoneid,
                    "match": {"acl":self.acl_name},
                    "useBackupOnBrownout": False,  # Blackout:False ; Brownout:True
                    "overlayFallbackOption": 1,  # 1-Pass through, 3-Drop
                    "bondingPolicy": 1,
                    "wanPorts": {"primary": [str(self.wan_labels[self.drive_data['wan_labels'][0]])],
                                "backup": []}
                    }
        self.ol_id = self.gmsrest.addOverlay(data)
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in [self.sp_name[0], self.sp_name[1], self.sp_name[3]]]]
        self.gmsrest.addApplyOverlays(nepk=nepks_selected, overlayid=self.ol_id)
        self.step.genStep("Wait for 15 secs.")
        time.sleep(15)
        self.step.genStep("Verify overlay(count:2)/underlay(count:2) tunnels are applied by overlay.")
        spsession = [self.spsessions[0],self.spsessions[1], self.spsessions[3]]
        self.verifyTunnelsUpCount(spsession, max_tun=4)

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
                "Add zones to interfaces. %s. ('Default': '0', 'LANzone':'1', 'WANzone:'2')" % intf_zone)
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
                }
            }
        }
        list(map(lambda x: appliancePostByIndex(RestURL.SECURITY_MAPS, SecuPolc, x), ['a', 'b']))

    def __addOverlays(self):
        zones_rest = getGmsRestSession(GmsRestURL.ZONES)
        business_zoneid = int(list(zones_rest.keys())[list(zones_rest.values()).index({'name': self.zones[1]})])
        ol_business = {'name': self.ol_name,
                       'wanPorts': {"primary": ["1"], "backup": ["2"]},
                       'boostTraffic': True,
                       'zoneId': business_zoneid,
                       'overlayFallbackOption': '1',
                       'internetPolicy': {"policyList": ["local_breakout", "backhaul_via_overlay"], "localBreakout": {"primary": ["1"], "backup": []}},
                       'match': {"overlayAcl": "{\"data\":{\"Overlay_Business\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.gms_rest.removeApplyOverlay()
        self.gms_rest.delOverlays()
        self.gms_rest.addOverlay(ol_business)

    def relayAdd(self):
        self.step.genStep("Config zone")
        self.intf_zone = {'lan0': self.zone_ids[0], 'wan0': self.zone_ids[1]}  # ["LANzone", "WANzone", "INETzone"]
        self.setInterfaceZone(self.intf_zone, app=self.sps)
        self.intf_zone = {'lan0.13': self.zone_ids[0]}  # ["LANzone", "WANzone", "INETzone"]
        self.setInterfaceZone(self.intf_zone, app=[self.sps[0]])
        self.configSecurityPolicy()

    def test_relay_functionality_with_zone_based_firewall_configuration(self):
        self.step.genStep("Add zones: %s." % self.zones)
        self.__addZones(self.zones)
        # Verify that for Self-Gen traffic (BOOTP), the Security policies are not applicable.
        self.systemVxoaDhcpRelayTemp1()

        # Verify that for WAN to LAN traffic to be successful, the Security policies should be modified (WAN to LAN should be explicitly allowed)
        self.stopDHCPServer(self.wanemsession)
        self.dhcpserver = [self.tgb_eth1]
        self.step.genStep("Config server...")
        self.configServer()
        self.step.genStep("Config relay/vlan on appliance...")
        self.configRelay()
        self.verifyDHCPRelayConfigurationByCLI(session=self.spsessions[0])
        self.step.genStep("Deny the traffic between LAN to WAN zone on ecv_a.")
        SecuTmp = {'data': applianceGetByIndex(RestURL.SECURITY_MAPS, 'a')}
        SecuTmp['data']['map1']['1_2']['prio']['10']['set']['action'] = 'deny'  # 1, 2  LANzone", "WANzone"
        appliancePostByIndex(RestURL.SECURITY_MAPS, SecuTmp, 'a')
        self.dhcpclient['tgsess'].execute("service network restart")
        self.verifyIpAllocation()

    def __delZones(self):
        postGmsRestSession(GmsRestURL.ZONES, {})

    def teardownBefore(self):
        self.__delZones()
        self.dhcpserver = [self.wm1_eth1, self.tgb_eth1]