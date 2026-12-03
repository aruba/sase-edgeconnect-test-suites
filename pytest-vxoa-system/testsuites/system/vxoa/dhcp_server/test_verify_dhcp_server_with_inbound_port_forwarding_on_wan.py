import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.gms_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
from api.cli.flowscli import FlowsCli
import ipaddress

pytestmark = [
    pytest.mark.system_dhcp_server,
    pytest.mark.test_verify_dhcp_server_with_inbound_port_forwarding_on_wan,
    pytest.mark.skip()
]
class TestVerifyDhcpServerWithInboundPortForwardingOnWan(SystemVxoaDhcpServerISC4Temp, DhcpHelpers, TestCase):
    """
    VXOA-51554: Verification of DHCP Server feature with Inbound Port forwarding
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
        self.vlanId1 = 20
        self.vlanId2 = 21
        self.reboot_required = False
        self.skip_errors = True

        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        self.wanemsession = createWanemCliSession(0)
        self.wanemsession1 = createWanemCliSession(1)
        self.tgsession = self.tgs[0]['tgsess']
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.wan0_subnet = re.findall(r'.*\.', self.tb_para['SP1_APPIP'])[0] + '0'
        self.vlan_ip_prefix = '.'.join(re.split(r'\.', self.tb_para['SP1_APPIP'])[0:2])
        self.bonding_policy = 2
        self.max_bw = applianceGet(RestURL.DEPLOYMENT)['sysConfig']['maxBW']
        self.port = 2000  # int
        self.protocol = "tcp"
        self.fCli = FlowsCli()
        self.sps_num = 0

        self.wanem_ip = self.tb_para['WANEM_DPIP1']
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.a_ne = [x for x in appliances if x['hostName'].endswith('A')][0]['id']
        self.b_ne = [x for x in appliances if x['hostName'].endswith('B')][0]['id']

    def before(self):
        self.restoreConfigforTg()
        self.tg_ip = self.tgsession.execute(
            "ip addr show eth1 |grep 'inet ' | sed 's/^.*inet //g'|sed 's#/24.*$##g'")
        self.tg_ip = (lab_credentials.get('ip_0847'))
        self.port_configuration = [
            {
                "srcSubnet": "%s/32" % self.wanem_ip,
                "destSubnet": "%s/32" % self.tg_ip,
                "destPort": "",
                "protocol": "",
                "targetIp": "",
                "targetPort": "",
                "comment": ""
            }
        ]

    def test_verify_dhcp_server_with_inbound_port_forwarding_on_wan(self):
        # save init configuration before every changes
        json_data = applianceGet(RestURL.DEPLOYMENT)
        self.orig_deploymentjson = copy.deepcopy(json_data)
        self.step.genInfo(str(json_data))
        self.before()

        # Only run test on SPA
        i = 0
        self.step.genStep(
            "Configure %s as DHCP server on web deployment page or with CLI commands:" % self.lanInterfaceName[i])
        self.configureSubInterfaceOnLanFromAppliance(json_data=json_data, interface_name=self.lanInterfaceName[i])

        self.step.genStep("From the TGA sub-interfaces initiate tool to simulate DHCP requests to appliance.")
        self.configVlanDhcpClientOnTG(interface_name=self.interfaceName[i], vlanId1=self.vlanId1, vlanId2=self.vlanId2)

        self.step.genStep("Configure an Inbound Port forwarding rule")
        self.step.genInfo("nepk:%s, port_configuration: %s" % (self.b_ne, self.port_configuration))
        self.configure_port_forwarding(nepk=self.a_ne, port_configuration=self.port_configuration)

        self.step.genStep("Initiate traffic from the TGA to TGB")
        self.sendTrafficAndVerifyFlowsCount(expect=1)

    def configure_port_forwarding(self, nepk, port_configuration):

        if self.beyond819:
            postGmsRestSession(GmsRestURL.GMS_PORTFORWARDING2 % nepk, port_configuration)
        else:
            postGmsRestSession(GmsRestURL.GMS_PORTFORWARDING % nepk, port_configuration)
        time.sleep(5)
        assert_true(self.verify_port_forwarding(nepk, port_configuration))

    def verify_port_forwarding(self, nepk, port_configuration):
        logging.info("Verify DMZ configuration.")
        for i in range(20):
            current_port_forwarding = getGmsRestSession(GmsRestURL.GMS_PORTFORWARDING % nepk)
            destSubnet = [x['destSubnet'] for x in current_port_forwarding]
            self.step.genInfo("Current portForwarding: %s, expected portForwarding: %s" % (current_port_forwarding, port_configuration))
            if len(port_configuration) == 0:
                if len(destSubnet) == 0:
                    self.step.genInfo("Pass: expected no portForwarding configured")
                    return True
            elif destSubnet[0] == port_configuration[0]['destSubnet']:
                self.step.genInfo("Pass: portForwarding configured")
                return True
            time.sleep(5)
        self.step.genInfo("Fail: portForwarding is not configured correctly")
        return False

    def sendTrafficAndVerifyFlowsCount(self, expect):
        self.step.genStep("Stop traffic from WanEm")
        self.wanemsession.execute("killall iperf")
        self.tgsession.execute('killall iperf')
        self.spsessions[self.sps_num].execute('active-flows reset-all')
        time.sleep(10)
        self.step.genStep("Start traffic from WanEm")
        self.sendTraffic(prot=self.protocol)
        self.step.genInfo("Expected flow count: %s" % expect)
        assert_true(self.fCli.verifyFlowsCount(expected=expect, loops=10, spsession=self.spsessions[self.sps_num],
                                               ports=[str(self.port)], dst_ip=self.tg_ip))
        if expect == 1:
            self.verifyFlowDetails(port=self.port, protocol=self.protocol)
        self.step.genStep("Stop traffic from WanEm")
        self.wanemsession.execute("killall iperf")
        self.tgsession.execute('killall iperf')
        self.spsessions[self.sps_num].execute('active-flows reset-all')
        time.sleep(10)

    def sendTraffic(self, prot):
        if prot == "udp":
            self.step.genInfo('nohup iperf -s -u -p %d &' % self.port)
            self.tgsession.execute('nohup iperf -s -u -p %d &' % self.port)
            time.sleep(2)
            self.step.genInfo('nohup iperf -c %s -u -p %d -t 120 &' % (self.tg_ip, self.port))
            self.wanemsession.execute('nohup iperf -c %s -u -p %d -t 120 &' % (self.tg_ip, self.port))
        elif prot == "tcp":
            self.step.genInfo('nohup iperf -s -p %d &' % self.port)
            self.tgsession.execute('nohup iperf -s -p %d &' % self.port)
            time.sleep(2)
            self.step.genInfo('nohup iperf -c %s -p %d -t 120 &' % (self.tg_ip, self.port))
            self.wanemsession.execute('nohup iperf -c %s -p %d -t 120 &' % (self.tg_ip, self.port))

        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

    def verifyFlowDetails(self, port, protocol):
        self.step.genStep('Verify the flow traffic size in the current flow')
        loop_times = 0
        self.step.genInfo("Check flow details")
        for loop_times in range(6):
            details = self.getFlowDetailRestByColumns(columns={17: '%s' % port, 26: '%s' % protocol}, other_app='no')
            self.step.genInfo("Flow details: %s" % details)
            if len(details) > 0:
                outbound_lan_bytes = details['General']['Stats']['Outbound LAN bytes']
                inbound_lan_bytes = details['General']['Stats']['Inbound LAN bytes']
                self.step.genInfo('Outbound LAN bytes: %s' % outbound_lan_bytes)
                self.step.genInfo('Inbound LAN bytes: %s' % inbound_lan_bytes)
                outbound_lan_bytes.replace(',', '')
                inbound_lan_bytes.replace(',', '')
                # outbound greater than 2MB
                # Skip for UDP protocol
                if protocol == "tcp":
                    assert_true(int(outbound_lan_bytes) > 2 * 1024 * 1024)
                    # inbound greater than 200MB
                    assert_true(int(inbound_lan_bytes) > 200 * 1024 * 1024)
                else:
                    # inbound greater than 2MB
                    assert_true(int(inbound_lan_bytes) > 2 * 1024 * 1024)

                break
            else:
                time.sleep(2)
        assert_true(loop_times < 5)

    def configureDhcpClient(self):
        self.step.genStep("Enable DHCP for wan0.")
        # Defined in class DhcpHelpers, enable dhcp for wan0 on spa
        self.enableDHCP(self.spsessions[0], self.sps[0], 'wan0')
        time.sleep(60)
        self.step.genStep("Verify wan0 is able to receive IP from DHCP server.")
        self.step.genInfo("Output of 'show system'.")
        response = self.spsessions[0].execute("show system")
        # Sign 'dhcp' will follow the IP if the interface is dhcp enabled
        dhcp_ip = re.findall(r'IP Address \(wan0\):\s+([.0-9]+).*?dhcp', response)[0]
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

    def __enableLocalSubnets(self, status='enable'):
        for sess in self.spsessions:
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)
        self.step.genInfo("Sleep 20 seconds.")
        time.sleep(20)

    def configureSubInterfaceOnLanFromAppliance(self, json_data, interface_name="lan0"):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                for vlan in (self.vlanId1, self.vlanId2):
                    if vlan == 20:
                        vlan_ip = "10.8.%d.10" % vlan
                        mask = "24"
                        prefix = "10.8.%d.0/%s" % (vlan, mask)
                        ipStart = "10.8.%d.%s" % (vlan, self.rangeStart)
                        ipEnd = "10.8.%d.%s" % (vlan, self.rangeEnd)
                        gw = "10.8.%d.12" % vlan
                    else:
                        vlan_ip = "10.8.%s.10" % vlan
                        mask = "24"
                        prefix = "10.8.%s.0/%s" % (vlan, mask)
                        ipStart = "10.8.%s.%s" % (vlan, self.rangeStart)
                        ipEnd = "10.8.%s.%s" % (vlan, self.rangeEnd)
                        gw = "10.8.%s.12" % vlan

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
                    mIf["applianceIPs"].append(subInterface_data)

        self.step.genInfo(json_data)
        validate = appliancePost(RestURL.DEPLOYMENT_VALIDATE, json_data)
        ret = appliancePost(RestURL.DEPLOYMENT, json_data)

    def configVlanDhcpClientOnTG(self, interface_name, vlanId1, vlanId2):
        vlan_sub_interfaces_list = []
        self.step.genStep("Config Vlan on TG")
        for vlan in (vlanId1, vlanId2):
            self.step.genInfo("Add vlan: %s.%d on tg" % (interface_name, vlan))
            self.tgs[0]["tgsess"].execute("ip link add link %s name %s.%d type vlan id %d"
                                          % (interface_name, interface_name, vlan, vlan))
            vlan_sub_interfaces_list.append("%s.%d" % (interface_name, vlan))
        self.vlan_sub_interfaces = " ".join(vlan_sub_interfaces_list)
        self.step.genInfo("Vlan sub interfaces: %s" % self.vlan_sub_interfaces)
        self.tgs[0]["tgsess"].execute("killall dhclient")

        self.step.genStep("DHCP client to get ip addresses")
        self.tgs[0]["tgsess"].execute("dhclient %s -v" % self.vlan_sub_interfaces)
        res = self.tgs[0]["tgsess"].execute("ps aux |grep dhclient | grep -v grep")
        assert_true('dhclient %s -v' % self.vlan_sub_interfaces in res)
        self.step.genInfo("Acquiring IP Address, waiting for 10s")
        time.sleep(10)
        self.step.genStep("Verify DHCP clients acquired IP Address")
        for vlan in (vlanId1, vlanId2):
            self.verifyDhcpClientGetIpAddress(tg=self.tgs[0], interface_name=interface_name, vlan=vlan,
                                              range_start=self.rangeStart, range_end=self.rangeEnd)
    def unConfigVlanOnTG(self, interface_name, num, start):
        for vlan in range(start, start + num):
            self.step.genInfo("Remove vlan: %s.%d on tg" % (interface_name, vlan))
            self.tgs[0]["tgsess"].execute("ip link del %s.%d" % (interface_name, vlan))

    def restoreConfigforTg(self):
        self.tgs[0]["tgsess"].execute("killall dhclient")
        for i in (0, 1):
            self.unConfigVlanOnTG(self.interfaceName[i], self.vlanIdNum, self.vlanIdStart[i])

    def after(self):
        self.wanemsession.execute("killall iperf")
        self.tgsession.execute('killall iperf')
    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.after()
            self.step.genInfo("Restore configuration for tg.")
            self.restoreConfigforTg()
            self.step.genInfo("Restore deployment for appliance.")
            appliancePost(RestURL.DEPLOYMENT, self.orig_deploymentjson)
            list(map(lambda x: x.close(), self.spsessions))
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)