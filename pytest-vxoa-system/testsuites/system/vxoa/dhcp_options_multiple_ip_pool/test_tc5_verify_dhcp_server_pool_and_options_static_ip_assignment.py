import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.dhcp_options_pool,
    pytest.mark.test_verify_static_ip_assignment
]
class TestVerifyDhcpServerStaticIpAssignment(SystemVxoaDhcpServerISC4NewTemp, DhcpHelpers, TestCase):
    """
    VXOA-59665: Verify the "static IP assignment" functionality of DHCP server
    author: <redacted>
    """
    def init(self):
        self.interfaceNO = 1
        self.interfaceName = "eth1"
        self.lanInterfaceNO = 0
        self.lanInterfaceName = "lan0"
        self.tgInterface = 1
        self.dns = [(lab_credentials.get('ip_0385'))]
        sys_info = getSystemInfo(self.spsessions[0])
        self.lanIp = sys_info["IP Address (%s)" % self.lanInterfaceName].split("/")[0]
        self.gw = self.lanIp
        self.rangeStart = 120
        self.rangeEnd = 140
        self.lease = 60
        self.lanVlanId = 0
        self.reboot_required = False
        self.skip_errors = True
        self.tg_ip_address = self.getInterfaceIP(tg=self.tgs[1], interfaceName=self.interfaceName)
        self.step.genInfo("TG IP: %s" % self.tg_ip_address)

        self.ipStart = self.gw.rsplit('.', 1)[0] + '.' + str(self.rangeStart)
        self.ipEnd = self.gw.rsplit('.', 1)[0] + '.' + str(self.rangeEnd)
        self.mac = self.getMacAddress(self.interfaceName)

        self.ip_pool_range = [[141, 150], [160, 170]]
        self.static_1 = self.ip_pool_range[len(self.ip_pool_range) - 1][1] + 1
        self.static_2 = self.ip_pool_range[len(self.ip_pool_range) - 1][1] + 2
        self.static_ip_1 = self.gw.rsplit('.', 1)[0] + '.' + str(self.static_1)
        self.static_ip_2 = self.gw.rsplit('.', 1)[0] + '.' + str(self.static_2)
        self.acquired_ip_list = []
        self.dhcp_options = [[0, 'pad', 'None', ''],
                             [1, 'subnet-mask', 'IP address', ('255.255.255.0')],
                             [2, 'time-offset', 'Number', 0],
                             [4, 'time-servers', 'IP addresses', (lab_credentials.get('ip_0013'))],
                             [5, 'ien116-name-servers', 'IP addresses', (lab_credentials.get('ip_0013'))],
                             [7, 'log-servers', 'IP addresses', (lab_credentials.get('ip_0013'))],
                             [8, 'cookie-servers', 'IP addresses', (lab_credentials.get('ip_0013'))],
                             [9, 'lpr-servers', 'IP addresses', (lab_credentials.get('ip_0013'))],
                             [10, 'impress-servers', 'IP addresses', (lab_credentials.get('ip_0013'))],
                             [11, 'resource-location-servers', 'IP addresses', (lab_credentials.get('ip_0013'))],
                             [12, 'host-name', 'String', 'test'],
                             [13, 'boot-size', 'Number', 1000],
                             [14, 'merit-dump', 'String', 'test'],
                             [15, 'domain-name', 'String', "test"],
                             [16, 'swap-server', 'IP address', (lab_credentials.get('ip_0013'))],
                             [17, 'root-path', 'String', 'test'],
                             [18, 'extensions-path', 'String', 'test'],
                             [19, 'ip-forwarding', 'Boolean', 'True'],
                             [20, 'non-local-source-routing', 'Boolean', 'True'],
                             [22, 'max-dgram-reassembly', 'Number', 1000],
                             [23, 'default-ip-ttl', 'Number', 255],
                             [24, 'path-mtu-aging-timeout', 'Number', 1000],
                             [25, 'path-mtu-plateau-table', 'Number', 1000],
                             [26, 'interface-mtu', 'Number', 1000],
                             [27, 'all-subnets-local', 'Boolean', 'True'],
                             [29, 'perform-mask-discovery', 'Boolean', 'True'],
                             [30, 'mask-supplier', 'Boolean', 'True'],
                             [31, 'router-discovery', 'Boolean', 'True'],
                             [32, 'router-solicitation-address', 'IP Address', (lab_credentials.get('ip_0013'))],
                             [34, 'trailer-encapsulation', 'Boolean', 'True'],
                             [35, 'arp-cache-timeout', 'Number', 1000],
                             [36, 'ieee802-3-encapsulation', 'Boolean', 'True'],
                             [37, 'default-tcp-ttl', 'Number', 255],
                             [38, 'tcp-keepalive-interval', 'Number', '255'],
                             [39, 'tcp-keepalive-garbage', 'Boolean', 'True'],
                             [40, 'nis-domain', 'String', 'test'],
                             [41, 'nis-servers', 'IP Addresses', (lab_credentials.get('ip_0013'))],
                             [45, 'netbios-dd-server', 'IP Addresses', (lab_credentials.get('ip_0013'))],
                             [47, 'netbios-scope', 'String', 'test'],
                             [48, 'font-servers', 'IP Addresses', (lab_credentials.get('ip_0013'))],
                             [49, 'x-display-manager', 'IP Addresses', (lab_credentials.get('ip_0013'))],
                             [51, 'dhcp-lease-time', 'Number', 3600],
                             [52, 'dhcp-option-overload', 'Number', 255],
                             [56, 'dhcp-message', 'String', 'test'],
                             [57, 'dhcp-max-message-size', 'Number', 1000],
                             [58, 'dhcp-renewal-time', 'Number', 1000],
                             [59, 'dhcp-rebinding-time', 'Number', 1000],
                             [60, 'vendor-class-identifier', 'ASCII/Binary', "\"hpe\""],
                             [61, 'dhcp-client-identifier', 'ASCII/Binary', "\"hpe\""],
                             [62, 'nwip-domain', 'String', 'test'],
                             [64, 'nisplus-domain', 'String', 'test'],
                             [65, 'nisplus-servers', 'IP Addresses', (lab_credentials.get('ip_0013'))],
                             [66, 'tftp-server-name', 'String', 'test'],
                             [67, 'bootfile-name', 'String', 'test'],
                             [68, 'mobile-ip-home-agent', 'IP Addresses', (lab_credentials.get('ip_0013'))],
                             [69, 'smtp-server', 'IP Addresses', (lab_credentials.get('ip_0013'))],
                             [70, 'pop-server', 'IP Addresses', (lab_credentials.get('ip_0013'))],
                             [71, 'nntp-server', 'IP Addresses', (lab_credentials.get('ip_0013'))],
                             [72, 'www-server', 'IP Addresses', (lab_credentials.get('ip_0013'))],
                             [73, 'finger-server', 'IP Addresses', (lab_credentials.get('ip_0013'))],
                             [74, 'irc-server', 'IP Addresses', (lab_credentials.get('ip_0013'))],
                             [75, 'streettalk-server', 'IP Addresses', (lab_credentials.get('ip_0013'))],
                             [76, 'streettalk-directory-assistance-server', 'IP Addresses', (lab_credentials.get('ip_0013'))],
                             [77, 'user-class', 'String', 'test'],
                             [78, 'slp-directory-agent', 'String', ('TRUE ' + lab_credentials.get('ip_0013'))],
                             [79, 'slp-service-scope', 'String', 'TRUE'],
                             [81, 'fqdn', 'String', "\"test\""],
                             [85, 'nds-servers', 'IP Addresses', (lab_credentials.get('ip_0013'))],
                             [86, 'nds-tree-name', 'String', 'test'],
                             [87, 'nds-context', 'String', 'test'],
                             [88, 'bcms-controller-names', 'ASCII/Binary', "\"test\""],
                             [89, 'bcms-controller-address', 'IP Addresses', (lab_credentials.get('ip_0013'))],
                             [91, 'client-last-transaction-time', 'Number', 1000],
                             [93, 'pxe-system-type', 'Numbers', 1000],
                             [98, 'uap-servers', 'String', 'test'],
                             [99, 'geoconf-civic', 'ASCII/Binary', "\"hpe\""],
                             [100, 'pcode', 'String', 'test'],
                             [101, 'tcode', 'String', 'test'],
                             [112, 'netinfo-server-address', 'IP Addresses', (lab_credentials.get('ip_0013'))],
                             [113, 'netinfo-server-tag', 'String', 'test'],
                             [114, 'default-url', 'String', 'test'],
                             [116, 'auto-config', 'Number', '16'],
                             [117, 'name-service-search', 'Numbers', 1000],
                             [118, 'subnet-selection', 'IP Address', 'test'],
                             [119, 'domain-search', 'ASCII/Binary', '\"hpe.com\"'],
                             [124, 'vivco', 'ASCII/Binary', "\"100\""],
                             [125, 'vivso', 'ASCII/Binary', "\"100\""],
                             [136, 'pana-agent', 'IP Addresses', (lab_credentials.get('ip_0013'))],
                             [138, 'capwap-ac-v4', 'IP Addresses', (lab_credentials.get('ip_0013'))],
                             [141, 'sip-ua-cs-domains', 'ASCII/Binary', '\"104 112 101\"'],
                             [142, 'ipv4-addresses-andsf', 'IP Addresses', (lab_credentials.get('ip_0013'))],
                             [150, 'tftp-server-address', 'IP Addresses', (lab_credentials.get('ip_0013'))],
                             [160, 'v4-captive-portal', 'String', 'test'],
                             [209, 'loader-configfile', 'String', 'test'],
                             [210, 'loader-pathprefix', 'String', 'test'],
                             [211, 'loader-reboottime', 'Number', 1000],
                             [214, ' ', 'ASCII/Binary', '\"104 112 101\"'],
                             [215, ' ', 'ASCII/Binary', '\"104 112 101\"']
                             ]
        self.dhcp_options_expect = [[0, 'pad', 'None', ''],
                                    [1, 'subnet-mask', 'IP address', ('255.255.255.0')],
                                    [2, 'time-offset', 'Number', 0],
                                    [4, 'time-servers', 'IP addresses', 'one.one.one.one'],
                                    [5, 'ien116-name-servers', 'IP addresses', 'one.one.one.one'],
                                    [7, 'log-servers', 'IP addresses', 'one.one.one.one'],
                                    [8, 'cookie-servers', 'IP addresses', 'one.one.one.one'],
                                    [9, 'lpr-servers', 'IP addresses', 'one.one.one.one'],
                                    [10, 'impress-servers', 'IP addresses', 'one.one.one.one'],
                                    [11, 'resource-location-servers', 'IP addresses', 'one.one.one.one'],
                                    [12, 'host-name', 'String', 'test'],
                                    [13, 'boot-size', 'Number', 1000],
                                    [14, 'merit-dump', 'String', 'test'],
                                    [15, 'domain-name', 'String', "test"],
                                    [16, 'swap-server', 'IP address', 'one.one.one.one'],
                                    [17, 'root-path', 'String', 'test'],
                                    [18, 'extensions-path', 'String', 'test'],
                                    [19, 'ip-forwarding', 'Boolean', 'Y'],
                                    [20, 'non-local-source-routing', 'Boolean', 'Y'],
                                    [22, 'max-dgram-reassembly', 'Number', 1000],
                                    [23, 'default-ip-ttl', 'Number', 255],
                                    [24, 'path-mtu-aging-timeout', 'Number', 1000],
                                    [25, 'path-mtu-plateau-table', 'Number', 1000],
                                    [26, 'interface-mtu', 'Number', 1000],
                                    [27, 'all-subnets-local', 'Boolean', 'Y'],
                                    [29, 'perform-mask-discovery', 'Boolean', 'Y'],
                                    [30, 'mask-supplier', 'Boolean', 'Y'],
                                    [31, 'router-discovery', 'Boolean', 'Y'],
                                    [32, 'router-solicitation-address', 'IP Address', 'one.one.one.one'],
                                    [34, 'trailer-encapsulation', 'Boolean', 'Y'],
                                    [35, 'arp-cache-timeout', 'Number', 1000],
                                    [36, 'ieee802-3-encapsulation', 'Boolean', 'Y'],
                                    [37, 'default-tcp-ttl', 'Number', 255],
                                    [38, 'tcp-keepalive-interval', 'Number', '255'],
                                    [39, 'tcp-keepalive-garbage', 'Boolean', 'Y'],
                                    [40, 'nis-domain', 'String', 'test'],
                                    [41, 'nis-servers', 'IP Addresses', 'one.one.one.one'],
                                    [45, 'netbios-dd-server', 'IP Addresses', 'one.one.one.one'],
                                    [47, 'netbios-scope', 'String', 'test'],
                                    [48, 'font-servers', 'IP Addresses', 'one.one.one.one'],
                                    [49, 'x-display-manager', 'IP Addresses', 'one.one.one.one'],
                                    [51, 'dhcp-lease-time', 'Number', 3600],
                                    [52, 'dhcp-option-overload', 'Number', 255],
                                    [56, 'dhcp-message', 'String', 'test'],
                                    [57, 'dhcp-max-message-size', 'Number', 1000],
                                    [58, 'dhcp-renewal-time', 'Number', 1000],
                                    [59, 'dhcp-rebinding-time', 'Number', 1000],
                                    [60, 'vendor-class-identifier', 'ASCII/Binary', "\"hpe\""],
                                    [61, 'dhcp-client-identifier', 'ASCII/Binary', 'hardware-type 104, 70:65'],
                                    [62, 'nwip-domain', 'String', '1952805748'],
                                    [64, 'nisplus-domain', 'String', '29797,29556'],
                                    [65, 'nisplus-servers', 'IP Addresses', 'one.one.one.one'],
                                    [66, 'tftp-server-name', 'String', 'test'],
                                    [67, 'bootfile-name', 'String', 'test'],
                                    [68, 'mobile-ip-home-agent', 'IP Addresses', 'one.one.one.one'],
                                    [69, 'smtp-server', 'IP Addresses', 'one.one.one.one'],
                                    [70, 'pop-server', 'IP Addresses', 'one.one.one.one'],
                                    [71, 'nntp-server', 'IP Addresses', 'one.one.one.one'],
                                    [72, 'www-server', 'IP Addresses', 'one.one.one.one'],
                                    [73, 'finger-server', 'IP Addresses', 'one.one.one.one'],
                                    [74, 'irc-server', 'IP Addresses', 'one.one.one.one'],
                                    [75, 'streettalk-server', 'IP Addresses', 'one.one.one.one'],
                                    [76, 'streettalk-directory-assistance-server', 'IP Addresses', 'one.one.one.one'],
                                    [77, 'user-class', 'String', ''],
                                    [78, 'slp-directory-agent', 'String', (lab_credentials.get('ip_0013'))],
                                    [79, 'slp-service-scope', 'String', '1'],
                                    [81, 'fqdn', 'String', '[E] 101/115 "t"'],
                                    [85, 'nds-servers', 'IP Addresses', '16843009'],
                                    [86, 'nds-tree-name', 'String', '1952805748'],
                                    [87, 'nds-context', 'String', '1952805748'],
                                    [88, 'bcms-controller-names', 'ASCII/Binary', '"^Dtest^@"'],
                                    [89, 'bcms-controller-address', 'IP Addresses', (lab_credentials.get('ip_0013'))],
                                    [91, 'client-last-transaction-time', 'Number', (lab_credentials.get('ip_0007'))],
                                    [93, 'pxe-system-type', 'Numbers', 1000],
                                    [98, 'uap-servers', 'String', 'test'],
                                    [99, 'geoconf-civic', 'ASCII/Binary', '104.112.101'],
                                    [100, 'pcode', 'String', 'test'],
                                    [101, 'tcode', 'String', 'test'],
                                    [112, 'netinfo-server-address', 'IP Addresses', (lab_credentials.get('ip_0013'))],
                                    [113, 'netinfo-server-tag', 'String', 'test'],
                                    [114, 'default-url', 'String', 'test'],
                                    [116, 'auto-config', 'Number', '16'],
                                    [117, 'name-service-search', 'Numbers', 1000],
                                    [118, 'subnet-selection', 'IP Address', 'test'],
                                    [119, 'domain-search', 'ASCII/Binary', '\"hpe.com\"'],
                                    [124, 'vivco', 'ASCII/Binary', "\"100\""],
                                    [125, 'vivso', 'ASCII/Binary', "\"100\""],
                                    [136, 'pana-agent', 'IP Addresses', (lab_credentials.get('ip_0013'))],
                                    [138, 'capwap-ac-v4', 'IP Addresses', (lab_credentials.get('ip_0013'))],
                                    [141, 'sip-ua-cs-domains', 'ASCII/Binary', '\"104 112 101\"'],
                                    [142, 'ipv4-addresses-andsf', 'IP Addresses', (lab_credentials.get('ip_0013'))],
                                    [150, 'tftp-server-address', 'IP Addresses', (lab_credentials.get('ip_0013'))],
                                    [160, 'v4-captive-portal', 'String', 'test'],
                                    [209, 'loader-configfile', 'String', 'test'],
                                    [210, 'loader-pathprefix', 'String', 'test'],
                                    [211, 'loader-reboottime', 'Number', 1000],
                                    [214, ' ', 'ASCII/Binary', '\"104 112 101\"'],
                                    [215, ' ', 'ASCII/Binary', '\"104 112 101\"']
                                    ]



    def test_tc5_verify_dhcp_server_pool_and_options_static_ip_assignment(self):
        # save init configuration before every changes
        json_data = applianceGet(RestURL.DEPLOYMENT)
        self.orig_deploymentjson = copy.deepcopy(json_data)
        self.step.genInfo(str(json_data))

        self.before()
        self.host = ["systes3-tga"]
        self.staticMac = ["%s" % self.mac]
        self.staticIp = ["%s" % self.static_ip_1]
        sys_info = getSystemInfo(self.spsessions[0])
        self.step.genStep(
            "Configure %s as DHCP server on web deployment page:" % self.lanInterfaceName)
        self.step.genInfo("Static ip: %s" % self.staticIp)
        self.setupDHCPServer(json_data=json_data, interfaceNO=self.lanInterfaceNO, gw=self.gw,
                             lanIp=sys_info["IP Address (%s)" % self.lanInterfaceName].split("/")[0],
                             rangeStart=self.rangeStart, rangeEnd=self.rangeEnd, ip_pool_range=self.ip_pool_range,
                             lease=self.lease, static_ip = True, options=self.dhcp_options)

        time.sleep(30)
        self.step.genStep("Verify that DHCP Server process is started")
        applianceCliToShell(self.spsessions[0])
        ret = self.spsessions[0].execute(" ps -ef | grep dhcpd")
        applianceShellToCli(self.spsessions[0])
        assert_true("/usr/sbin/dhcpd -d -lf /var/opt/tms/dhcpd/dhcpd.leases lan0" in ret)

        dhcp_config = self.spsessions[0].execute(" cat /etc/dhcp/dhcpd.conf")

        self.step.genInfo(dhcp_config)
        for i in range(len(self.dhcp_options)):
            if ((self.dhcp_options[i][0]) == 0):
                self.step.genInfo("Skip as Option 0 is Pad")
            else:
                for line in dhcp_config.splitlines():
                    if ("option" + " " + self.dhcp_options[i][1] + " ") in line:
                        match = re.findall(r'option (.*);', line)
                        dhcp_configured = match[0].split("%s " % self.dhcp_options[i][1])
                        if (str(self.dhcp_options[i][3]) in dhcp_configured[1]):
                            self.step.genInfo("Option %s name %s type %s and Option value %s" % (
                            self.dhcp_options[i][0], self.dhcp_options[i][1], self.dhcp_options[i][2],
                            dhcp_configured[1]))
                        else:
                            self.step.genInfo("Please check Expected :%s Actual: %s" % (
                            str(self.dhcp_options[i][3]), dhcp_configured[1]))

        res_static_ip_01 = self.verifyDHCPRequestPackage(session=self.spsessions[0], tg=self.tgs[1], interfaceNO=1,
                                      sessioninterface=self.lanInterfaceName, options=self.dhcp_options,
                                      options_check=True, mac=self.staticMac, no_of_clients = 1, options_expect=self.dhcp_options_expect, static_ip = True)

        #res_static_ip_01 = self.verifyDHCPRequestPackage(session=self.spsessions[0], tg=self.tgs[1], mac=self.mac,
        #                                           sessioninterface=self.lanInterfaceName)
        self.step.genInfo(res_static_ip_01)

        assert_true("%s" % self.static_ip_1 in res_static_ip_01[0])
        self.verifyDHCPReleasePackage(session=self.spsessions[0], tg=self.tgs[1], mac=self.staticMac, interfaceNO=1,
                                      sessioninterface=self.lanInterfaceName, clients = res_static_ip_01, static_ip = True)

        self.step.genStep(
            "Configure %s as DHCP server on web deployment page:" % self.lanInterfaceName)

        self.staticIp = ["%s" % self.static_ip_2]
        self.step.genInfo("Static ip: %s" % self.staticIp)
        self.setupDHCPServer(json_data=json_data, interfaceNO=self.lanInterfaceNO, gw=self.gw,
                             lanIp=sys_info["IP Address (%s)" % self.lanInterfaceName].split("/")[0],
                             rangeStart=self.rangeStart, rangeEnd=self.rangeEnd, lease=self.lease, static_ip = True)
        time.sleep(3)
        res_static_ip_02 = self.verifyDHCPRequestPackage(session=self.spsessions[0], tg=self.tgs[1], interfaceNO=1,
                                      sessioninterface=self.lanInterfaceName, options=self.dhcp_options,
                                      options_check=True, mac=self.staticMac, no_of_clients = 1, options_expect=self.dhcp_options_expect, static_ip = True)
        self.step.genInfo(res_static_ip_02)
        assert_true("%s" % self.static_ip_2 in res_static_ip_02[0])
        self.verifyDHCPReleasePackage(session=self.spsessions[0], tg=self.tgs[1], mac=self.staticMac, interfaceNO=1,
                                      sessioninterface=self.lanInterfaceName, clients=res_static_ip_02, static_ip = True)

        self.after()

        def restoreTgNetwork(self, tg, defaultRoute, orig_interfacecontent, interfaceNO, interfaceName):
            self.step.genInfo("Restore configuration for tg.")
            list([tg['tgsess'].execute("ip route add %s" % x) for x in defaultRoute])
            tg['tgsess'].execute("echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth%d" % (
                "\r".join(orig_interfacecontent), interfaceNO))

            self.restartInterface(tg, interfaceName)

        def tearDown(self):
            try:
                self.step.genStep('Restore settings.')
                self.step.genInfo("Restore deployment for appliance.")
                self.step.genInfo(self.orig_deploymentjson)
                ret = appliancePost(RestURL.DEPLOYMENT, self.orig_deploymentjson)
                self.step.genInfo("%s" % ret)
                self.step.genStep("Restore TG network.")
                self.restoreTgNetwork(self.tgs[0], self.defaultRoute, self.orig_interfacecontent, self.interfaceNO,
                                      self.interfaceName)

                list([x.close() for x in self.spsessions])
                clearAllTgInfos(self.tgs)
            except Exception as e:
                self.step.genWarning("Exception: %s" % e)