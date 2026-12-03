import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers, DhcpHelpers
import ipaddress


pytestmark = [
    pytest.mark.system_dhcp_server,
    pytest.mark.test_verify_dhcp_server_and_dhcp_client_and_dhcp_relay_with_overlay_traffic
]
class TestVerifyDhcpServerAndDhcpCLientAndDhcpRelayWithOverlayTraffic(SystemVxoaDhcpServerISC4Temp, FlowsHelpers, DhcpHelpers,
                                                               TestCase):
    """
    VXOA-51914:
    Verify the appliance stability with DHCP Server, Relay and DHCP Client configured on LAN and WAN interfaces
    author: lyang
    """

    def init(self):
        self.interfaceName = ["eth1", "eth2"]
        self.lanInterfaceNO = [0, 1]
        self.lanInterfaceName = ["lan0", "lan1"]
        self.tgInterface = [1, 2]
        self.dns = [(lab_credentials.get('ip_0385'))]
        self.gw = ""
        self.vlanIdStart = [20, 30]
        self.vlanIdNum = 2
        self.rangeStart = 120
        self.rangeEnd = 140
        self.lease = 60
        self.vlan_ids = [20, 21]
        self.dhcp_server_vlans = [self.vlan_ids[0]]
        self.dhcp_server_relays = [self.vlan_ids[1]]
        self.vlan_start_ip = 30
        self.vlan_end_ip = 100
        self.reboot_required = False
        self.skip_errors = True

        self.wanemsession0 = createWanemCliSession(0)
        self.wanemsession1 = createWanemCliSession(1)
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.wan0_subnet = re.findall(r'.*\.', self.tb_para['SP1_APPIP'])[0] + '0'
        self.vlan_ip_prefix = '.'.join(re.split(r'\.', self.tb_para['SP1_APPIP'])[0:2])
        self.max_bw = applianceGet(RestURL.DEPLOYMENT)['sysConfig']['maxBW']
        self.port = self.drive_data['port']
        self.policy = ["append", "replace", "forward", "discard"]
        self.relay_server = [self.tb_para["WANEM_DPIP1"]]
        self.lanInterfaceIndex = [0]
        self.wanem_ip = self.tb_para['WANEM_DPIP1']
        self.lan0_subnet = re.findall(r'.*\.', self.tb_para['SP1_LAN0'])[0] + '0'
        self.bonding_policy = 2
        self.sp = self.sps[0]

    def before(self):
        self.step.genStep("Restore TG configuration to remove vlans")
        self.restoreConfigforTg(vlan_ids=self.vlan_ids)
        self.step.genStep("Configure BIO with appliances ECVA and ECVB with Match traffic/WAN bonding policies")
        self.overlaySetup()

    def test_verify_dhcp_server_and_dhcp_client_and_dhcp_relay_with_overlay_traffic(self):
        ####update deployment
        if self.beyond9010:
            self.seg_id=self.get_segment_id(segment="Default")
            self.Update_vrf_deployment(self.sps[0], "lan0", self.seg_id)
            self.Update_vrf_deployment(self.sps[1], "lan0", self.seg_id)

        # save init configuration before every changes
        json_data = applianceGet(RestURL.DEPLOYMENT)
        self.orig_deploymentjson = copy.deepcopy(json_data)
        self.step.genInfo(str(json_data))
        self.before()

        self.step.genStep("Configure DHCP Server on WANEM")
        for vlan in self.dhcp_server_relays:
            vlan_ip = "%s.%d.10" % (self.vlan_ip_prefix, vlan)
        dhcpConfiguration_vlan = self.getDhcpConfigurationFromIp(ip=vlan_ip, startIp=self.vlan_start_ip,
                                                                 endIp=self.vlan_end_ip)
        dhcpConfiguration = self.getDhcpConfigurationFromIp(self.tb_para['SP1_APPIP'])
        self.step.genStep("Setup DHCP server on wanem and start dhcpd service.")
        configure_content = (
                "ddns-update-style interim;\n"
                "ignore client-updates;\n"
                "subnet %s netmask %s {\n"
                "range %s %s;\n"
                "option subnet-mask %s;\n"
                "option broadcast-address %s;\n"
                "option routers %s;\n"
                "option domain-name-servers %s;\n"
                "option ntp-servers %s;\n"
                "default-lease-time %s;\n"
                "max-lease-time %s;\n"
                "}\n"
                "subnet %s netmask %s {\n"
                "range %s %s;\n"
                "option subnet-mask %s;\n"
                "option broadcast-address %s;\n"
                "option routers %s;\n"
                "option domain-name-servers %s;\n"
                "option ntp-servers %s;\n"
                "default-lease-time %s;\n"
                "max-lease-time %s;\n"
                "}\n"
                % (dhcpConfiguration_vlan['dhcp_subnet'],
                   dhcpConfiguration_vlan['dhcp_netmask'],
                   dhcpConfiguration_vlan['dhcp_range_from'],
                   dhcpConfiguration_vlan['dhcp_range_to'],
                   dhcpConfiguration_vlan['dhcp_subnet_mask'],
                   dhcpConfiguration_vlan['dhcp_boardcast'],
                   dhcpConfiguration_vlan['dhcp_router'],
                   dhcpConfiguration_vlan['dhcp_dns'],
                   dhcpConfiguration_vlan['dhcp_ntp'],
                   dhcpConfiguration_vlan['dhcp_default_lease_time'],
                   dhcpConfiguration_vlan['dhcp_max_lease_time'],
                   dhcpConfiguration['dhcp_subnet'],
                   dhcpConfiguration['dhcp_netmask'],
                   dhcpConfiguration['dhcp_range_from'],
                   dhcpConfiguration['dhcp_range_to'],
                   dhcpConfiguration['dhcp_subnet_mask'],
                   dhcpConfiguration['dhcp_boardcast'],
                   dhcpConfiguration['dhcp_router'],
                   dhcpConfiguration['dhcp_dns'],
                   dhcpConfiguration['dhcp_ntp'],
                   dhcpConfiguration['dhcp_default_lease_time'],
                   dhcpConfiguration['dhcp_max_lease_time']
                   )
        )
        self.step.genInfo("dhcpd conf: %s" % configure_content)
        self.wanemsession0.execute("mv -f /etc/dhcpd.conf /etc/dhcpd.conf.bak")
        self.wanemsession0.execute("echo '%s' > /etc/dhcpd.conf" % configure_content)
        self.wanemsession0.execute("echo '%s' > /etc/dhcp/dhcpd.conf" % configure_content)
        self.wanemsession0.execute("service dhcpd restart")

        # Add this line to keep ip route on wanem1 right
        self.wanemsession0.execute_async("service network restart")
        while True:
            res = self.wanemsession0.execute_completed()
            if res:
                break
            time.sleep(1)
        self.step.genInfo(res)

        self.step.genStep("Configure DHCP Client on SPA WAN interface")
        self.configureDhcpClientOnWan()

        # Only run test on SPA
        self.step.genStep(
            "Configure lan0 sub-interface as DHCP Server and DHCP Relay on web deployment page ")
        deployment_json_data = applianceGet(RestURL.DEPLOYMENT)
        ret = self.configureSubInterfaceFromAppliance(json_data=deployment_json_data, interface_name=self.lanInterfaceName[0])
        self.step.genInfo("%s" % ret)

        self.step.genStep("Add ip route for DHCP Relay configuration")
        applianceCliToShell(self.spsessions[0])
        self.spsessions[0].execute('ip route add %s.0.0/16 via %s dev wan0' % (self.vlan_ip_prefix, self.wanem_ip))
        self.spsessions[0].execute("ip route")
        applianceShellToCli(self.spsessions[0])

        time.sleep(2)
        self.step.genInfo("Add ip route for vlan")
        for vlan in self.vlan_ids:
            lan0_vlan_subnet = "%s.%d.0/24" % (self.vlan_ip_prefix, vlan)
            # we need to add ip route for vlan with acquired dhcp ip address
            self.step.genInfo(
                "ip route add %s via %s dev eth1" % (lan0_vlan_subnet, self.dhcp_ip))
            self.wanemsession0.execute(
                "ip route add %s via %s dev eth1" % (lan0_vlan_subnet, self.dhcp_ip))

        self.step.genStep("From the TGA sub-interfaces initiate tool to simulate DHCP requests to appliance.")
        for i in self.lanInterfaceIndex:
            self.configVlanDhcpClientOnTG(interface_name=self.interfaceName[i], vlans=self.vlan_ids)

        self.step.genStep("Initiate traffic from the TGA to TGB matching the Overlay")
        self.step.genStep('Use tcpperf to send traffic through from %s to %s ports %s.' % (
            self.port, self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']))

        self.step.genStep('Send tcp flows from TG1 to TG2.')
        sendTrafficsOnPortsByTcpPerf(self.tgs[1], self.tgs[0], ports=self.port)
        self.step.genInfo('waiting for sleep: 5s.')
        time.sleep(5)

        self.step.genStep("Verify flow count should be 1.")
        assert_true(self.verifyFlowsCount(expected=1, ports=self.port,src_ip=self.tgs[1]['datapath_ip'],dst_ip=self.tgs[0]['datapath_ip']))

        abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
        time.sleep(5)

    def overlaySetup(self):
        self.step.genStep('Get Interface labels from GMS and push labels to appliances')
        gmsrest = GmsRest()
        gmsrest.renameInterfaceLabels()
        gmsrest.pushLabels()
        self.step.genStep('Configure interface labels')
        self.restoreInterfaces(self.spsessions, self.sps)
        self.step.genStep("Enable option 'Automatically include local subnets'.")
        self.__enableLocalSubnets('enable')
        list(map(lambda x: x.execute('write memory'), self.spsessions))

        self.configureOverlayBondingPolicy()

    def __enableLocalSubnets(self, status='enable'):
        for sess in self.spsessions:
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)
        self.step.genInfo("Sleep 20 seconds.")
        time.sleep(20)

    def configureOverlayBondingPolicy(self):
        self.step.genStep("Use the system network-memory command to erase system network memory.")
        list(map(lambda x: x.execute("system network-memory erase"), self.spsessions))
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)

        self.step.genStep("Enable option 'Automatically include local subnets'.")
        list(map(lambda x: x.execute("system auto-subnet add-local enable"), self.spsessions))
        list(map(lambda x: x.execute("system auto-subnet add-local-lan enable"), self.spsessions))
        list(map(lambda x: x.execute("system auto-subnet add-local-wan enable"), self.spsessions))
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        bonding_policy_map = {"1": "High availability",
                              "2": "High quality",
                              "3": "High throughput",
                              "4": "High efficiency"}
        deleteTunnel(self.spsessions)
        ol = genRandomChar("alphabet", 8)
        self.step.genStep("Add a new overlay '%s' with link bonding policy set as %s and apply it to appliances."
                          % (ol, bonding_policy_map[str(self.bonding_policy)]))
        lan_labels = self.gmsrest.getLANLabels()
        wan_labels = self.gmsrest.getWANLabels()
        data = {"name": ol, "match": {"interfaceLabel": lan_labels[self.drive_data['lan_labels'][0]]},
                "bondingPolicy": self.bonding_policy,
                "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]],
                                         wan_labels[self.drive_data['wan_labels'][1]]], "backup": []}}
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.step.genStep("Wait for 15 secs.")
        time.sleep(15)

        self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=3)
        self.step.genStep("Wait for 60 secs.")
        time.sleep(60)

        # Set max bandwidth to be 4000
        self.setTunnelBandwidth()
        self.step.genStep("Wait for 15 secs.")
        time.sleep(15)

        # Set shaper outbound wan max bandwidth to be 100%, otherwise the flow data rate will be affected.
        self.step.genStep("Set shaper outbound wan traffic-class 1 max bandwidth to be 100.")
        list(map(lambda x: x.execute("shaper outbound wan traffic-class 1 max-bandwidth 100"), self.spsessions))
        list(map(lambda x: x.execute("write memory"), self.spsessions))
        time.sleep(15)

    def configureDhcpClientOnWan(self):
        self.step.genStep("Enable DHCP for wan0.")
        # Defined in class DhcpHelpers, enable dhcp for wan0 on spa
        self.enableDHCP(self.spsessions[0], self.sps[0], 'wan0')
        time.sleep(60)
        self.step.genStep("Verify wan0 is able to receive IP from DHCP server.")
        self.step.genInfo("Output of 'show system'.")
        response = self.spsessions[0].execute("show system")
        # Sign 'dhcp' will follow the IP if the interface is dhcp enabled
        dhcp_ip = re.findall(r'IP Address \(wan0\):\s+([.0-9]+).*?dhcp', response)[0]
        self.dhcp_ip = dhcp_ip
        self.step.genInfo("Received dhcp IP is '%s'." % dhcp_ip)
        self.step.genInfo("Verify IP is in the expected subnet %s/24." % self.wan0_subnet)
        # Verify dhcp IP is in the expected network
        # 0.0.0.0/0 means interface is trying to acquire IP from DHCP server
        assert_true(ipaddress.ip_address(str(dhcp_ip)) in ipaddress.ip_network(str(self.wan0_subnet + '/24')))
        self.step.genInfo("Output of 'show interface wan0'.")
        response = self.spsessions[0].execute("show interface wan0")
        assert_true(dhcp_ip in response)
        self.step.genStep("Wait for 60 seconds to ensure tunnel rebuilt using the new IP.")
        # Overlay will rebuild the tunnel using the new IP from DHCP server
        # It needs some time
        time.sleep(60)
        self.step.genInfo("Output of 'show tunnel <primary_underlay_tunnel>'.")
        tunnel = "to_%s_MPLS-MPLS" % self.sps[1]['name']
        response = self.spsessions[0].execute("show tunnel %s" % tunnel)
        assert_true(dhcp_ip in response)

    def configureSubInterfaceFromAppliance(self, json_data, interface_name="lan0"):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                for i, vlan in enumerate(self.vlan_ids):
                    vlan_ip = "%s.%d.10" % (self.vlan_ip_prefix, vlan)
                    mask = "24"
                    prefix = "%s.%d.0/%s" % (self.vlan_ip_prefix, vlan, mask)
                    ipStart = "%s.%d.%s" % (self.vlan_ip_prefix, vlan, self.rangeStart)
                    ipEnd = "%s.%d.%s" % (self.vlan_ip_prefix, vlan, self.rangeEnd)
                    gw = "%s.%d.12" % (self.vlan_ip_prefix, vlan)
                    if vlan in self.dhcp_server_vlans:
                        subInterface_data = {
                            "ip": vlan_ip,
                            "mask": "%s" % mask,
                            "vlan": "%s" % vlan,
                            "subif": None,
                            "wanNexthop": "",
                            "wanSide": False if interface_name.startswith("lan") else True,
                            "lanSide": False if interface_name.startswith("wan") else True,
                            "dhcp": False,
                            "harden": 0,
                            "behindNAT": "none",
                            "label": "",
                            "maxBW": {},
                            "dhcpd": {
                                "type": "server",
                                "server": {
                                    "prefix": "%s" % prefix,
                                    "ipStart": "%s" % ipStart,
                                    "ipEnd": "%s" % ipEnd,
                                    "gw": [
                                        "%s" % gw
                                    ],
                                    "dns": [],
                                    "ntpd": [],
                                    "netbios": [],
                                    "netbiosNodeType": "B",
                                    "maxLease": "3600",
                                    "defaultLease": "3600",
                                    "options": {},
                                    "host": {},
                                    "mask": "",
                                    "startOffset": "",
                                    "endOffset": "",
                                    "defGwEnable": False
                                },
                                "relay": {
                                    "dhcpserver": [],
                                    "option82": False,
                                    "option82_policy": "append"
                                }
                            }
                        }
                    else:
                        subInterface_data = {
                            "ip": vlan_ip,
                            "mask": "%s" % mask,
                            "vlan": "%s" % vlan,
                            "subif": None,
                            "wanNexthop": "",
                            "wanSide": False if interface_name.startswith("lan") else True,
                            "lanSide": False if interface_name.startswith("wan") else True,
                            "dhcp": False,
                            "harden": 0,
                            "behindNAT": "none",
                            "label": "",
                            "maxBW": {},
                            "dhcpd": {
                                "type": "relay",
                                "server": {
                                    "ipStart": ("0.0.0.0"),
                                    "ipEnd": ("0.0.0.0"),
                                    "gw": [],
                                    "dns": [],
                                    "ntpd": [],
                                    "netbios": [],
                                    "netbiosNodeType": "B",
                                    "maxLease": "0",
                                    "defaultLease": "0",
                                    "options": {},
                                    "host": {},
                                    "mask": "",
                                    "startOffset": "",
                                    "endOffset": "",
                                    "defGwEnable": False
                                },
                                "relay": {
                                    "dhcpserver": self.relay_server,
                                    "option82": True,
                                    "option82_policy": "append"
                                }
                            }
                        }
                    if self.beyond9500:
                        subInterface_data['dhcpd']['relay']['opt82SubOpt1']=True
                        subInterface_data['dhcpd']['relay']['opt82SubOpt5']=True
                        subInterface_data['dhcpd']['relay']['opt82SubOpt10'] = True
                        subInterface_data['dhcpd']['relay']['opt82SubOpt11'] = True
                        subInterface_data['dhcpd']['relay']['opt82SubOpt150'] = False
                        subInterface_data['dhcpd']['relay']['opt82SubOpt151'] = True
                        subInterface_data['dhcpd']['relay']['opt82SubOpt152'] = True
                    mIf["applianceIPs"].append(subInterface_data)

        self.step.genInfo(json_data)
        validate = appliancePost(RestURL.DEPLOYMENT_VALIDATE, json_data)
        self.step.genInfo("Valadate result: %s" % validate)
        assert_true(validate['err'] is None)
        result = appliancePost(RestURL.DEPLOYMENT, json_data)
        time.sleep(10)
        return result

    def configVlanDhcpClientOnTG(self, interface_name, vlans=[]):
        vlan_sub_interfaces_list = []
        self.step.genStep("Config Vlan on TG")
        for vlan in (vlans):
            self.step.genInfo("Add vlan: %s.%d on tg" % (interface_name, vlan))
            self.step.genInfo("ip link add link %s name %s.%d type vlan id %d"
                              % (interface_name, interface_name, vlan, vlan))
            self.tgs[0]["tgsess"].execute("ip link add link %s name %s.%d type vlan id %d"
                                          % (interface_name, interface_name, vlan, vlan))
            vlan_sub_interfaces_list.append("%s.%d" % (interface_name, vlan))
        time.sleep(3)
        self.vlan_sub_interfaces = " ".join(vlan_sub_interfaces_list)
        self.step.genInfo("Vlan sub interfaces: %s" % self.vlan_sub_interfaces)
        self.tgs[0]["tgsess"].execute("killall dhclient")

        time.sleep(3)
        self.step.genStep("DHCP client to get ip addresses")
        self.step.genInfo("dhclient %s -v" % self.vlan_sub_interfaces)
        self.tgs[0]["tgsess"].execute("dhclient %s -v" % self.vlan_sub_interfaces)
        res = self.tgs[0]["tgsess"].execute("ps aux |grep dhclient | grep -v grep")
        assert_true('dhclient %s -v' % self.vlan_sub_interfaces in res)
        self.step.genInfo("Acquiring IP Address, waiting for 60s")
        time.sleep(20)
        self.step.genStep("Verify DHCP clients acquired IP Address")
        self.verifyDhcpClientGetIpAddress(tg=self.tgs[0], interface_name=interface_name, vlan=self.dhcp_server_vlans[0],
                                          range_start=self.rangeStart, range_end=self.rangeEnd)
        self.verifyDhcpClientGetIpAddress(tg=self.tgs[0], interface_name=interface_name,
                                          vlan=self.dhcp_server_relays[0],
                                          range_start=self.vlan_start_ip, range_end=self.vlan_end_ip)

    def unConfigVlanOnTG(self, interface_name, vlan_ids=[]):
        for i, vlan_id in enumerate(vlan_ids):
            self.step.genInfo("Remove vlan: %s.%d on tg" % (interface_name, vlan_id))
            self.tgs[0]["tgsess"].execute("ip link del %s.%d" % (interface_name, vlan_id))

    def restoreConfigforTg(self, vlan_ids=[]):
        self.tgs[0]["tgsess"].execute("killall dhclient")
        for i in (self.lanInterfaceIndex):
            self.unConfigVlanOnTG(interface_name=self.interfaceName[i], vlan_ids=vlan_ids)

    def after(self):
        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])

        self.step.genStep("Stop service dhcpd on wanem.")
        self.wanemsession0.execute("mv -f /etc/dhcpd.conf.bak /etc/dhcpd.conf")
        self.wanemsession0.execute("service dhcpd stop")
        self.step.genInfo(self.wanemsession0.execute("service dhcpd status"))
        self.step.genStep("Delete ip route for DHCP Relay configuration")
        applianceCliToShell(self.spsessions[0])
        self.spsessions[0].execute('ip route del %s.0.0/16 via %s dev wan0' % (self.vlan_ip_prefix, self.wanem_ip))
        applianceShellToCli(self.spsessions[0])
        for vlan in self.vlan_ids:
            self.step.genInfo("del ip route for vlan")
            lan0_vlan_subnet = "%s.%d.0/24" % (self.vlan_ip_prefix, vlan)
            self.wanemsession0.execute(
                "ip route del %s via %s dev eth1" % (lan0_vlan_subnet, self.dhcp_ip))

        closeWanemCliSession(self.wanemsession0)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
            self.step.genInfo("Restore deployment for appliance.")
            ret = appliancePost(RestURL.DEPLOYMENT, self.orig_deploymentjson)
            self.step.genInfo("%s" % ret)
            self.step.genInfo("Restore configuration for tg.")
            self.restoreConfigforTg(vlan_ids=self.vlan_ids)
            self.after()

            resetTunnel(self.spsessions, self.sps)
            list(map(lambda x: x.close(), self.spsessions))
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
