import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.dhcp_options_pool,
    pytest.mark.test_verify_dhcp_server_pool_and_options_configured_on_multiple_lan_interfaces
]
class TestVerifyDhcpServerPoolAndOptionsConfiguredOnMultipleLanInterfaces(SystemVxoaDhcpServerISC4NewTemp, DhcpHelpers, TestCase):
    """
    VXOA-59666: Verification of DHCP server options functionality when configured on multiple LAN interfaces
    author: Bharath
    """
    def init(self):
        self.interfaceName = ["eth1", "eth2"]
        self.lanInterfaceNO = [0, 1]
        self.lanInterfaceName = ["lan0", "lan1"]
        self.tgInterface = [1, 2]
        self.dns = [(lab_credentials.get('ip_0385'))]
        self.gw = ""
        self.rangeStart = 120
        self.rangeEnd = 140
        self.lease = 3600
        self.lanVlanId = 0
        self.reboot_required = False
        self.skip_errors = True
        self.ip_pool_range = [[141, 150], [160, 170]]
        self.acquired_ip_list = []
        self.no_of_clients = 10
        ###dhcp_options list format = [(Option,'Name','Type','Value')]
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


    def test_tc6_verify_dhcp_server_pool_and_options_configured_on_multiple_lan_interfaces(self):
        # save init configuration before every changes
        json_data = applianceGet(RestURL.DEPLOYMENT)
        self.orig_deploymentjson = copy.deepcopy(json_data)
        self.step.genInfo(str(json_data))

        self.before()
        sys_info = getSystemInfo(self.spsessions[0])
        acquired_ip_list = []
        for i in (0, 1):
            self.lanIp = sys_info["IP Address (%s)" % self.lanInterfaceName[i]].split("/")[0]
            self.gw = self.lanIp
            self.step.genStep(
                "Configure %s as DHCP server on web deployment page:" % self.lanInterfaceName[i])
            logger.info("json_data:%s*****interfaceNO:%s*****gw:%s****")

            self.setupDHCPServer(json_data=json_data, interfaceNO=self.lanInterfaceNO[i], gw=self.gw,
                                 lanIp=sys_info["IP Address (%s)" % self.lanInterfaceName[i]].split("/")[0],
                                 rangeStart=self.rangeStart, rangeEnd=self.rangeEnd, lease=self.lease, ip_pool_range=self.ip_pool_range,
                                 options=self.dhcp_options)

            ######
            # Check for the Alarms
            ######
            # Sleep time to generate the Alarm if any mis-configs in DHCP
            time.sleep(60)
            alarm_json_data = applianceGet(RestURL.ALARM)
            self.step.genInfo(str(alarm_json_data))
            if "DHCP server mis-configuration" in (str(alarm_json_data)):
                self.step.genInfo("Please check DHCP server configurations")
            else:
                self.step.genInfo("Configuration of DHCP is fine - Proceed")

            self.step.genStep("Verify that DHCP Server process is started")
            applianceCliToShell(self.spsessions[0])
            ret = self.spsessions[0].execute(" ps -ef | grep dhcpd")
            dhcp_config = self.spsessions[0].execute(" cat /etc/dhcpd.conf")
            applianceShellToCli(self.spsessions[0])
            assert_true("/usr/sbin/dhcpd -d -lf /var/opt/tms/dhcpd/dhcpd.leases lan0" in ret)



            # Check for the dhcpd.conf in the appliance
            self.step.genInfo(dhcp_config)
            for j in range(len(self.dhcp_options)):
                if ((self.dhcp_options[j][0]) == 0):
                    self.step.genInfo("Skip as Option 0 is Pad")
                else:
                    for line in dhcp_config.splitlines():
                        if ("option" + " " + self.dhcp_options[j][1] + " ") in line:
                            match = re.findall(r'option (.*);', line)
                            dhcp_configured = match[0].split("%s " % self.dhcp_options[j][1])
                            if (str(self.dhcp_options[j][3]) in dhcp_configured[1]):
                                self.step.genInfo("Option %s name %s type %s and Option value %s" % (
                                self.dhcp_options[j][0], self.dhcp_options[j][1], self.dhcp_options[j][2],
                                dhcp_configured[1]))
                            else:
                                self.step.genInfo("Please check Expected :%s Actual: %s" % (
                                str(self.dhcp_options[j][3]), dhcp_configured[1]))

            logger.info("### Internal Check spsessions:%s, tgs:%s, tgInterface:%s, lanInterfaceName:%s"%(self.spsessions[0],self.tgs[1],self.tgInterface[i],self.lanInterfaceName[i]))
            acquired_ip = self.verifyDHCPRequestPackage(session=self.spsessions[0], tg=self.tgs[1], interfaceNO=self.tgInterface[i],
                                                             sessioninterface=self.lanInterfaceName[i],
                                                             options=self.dhcp_options, mac=[],
                                                             options_check=True, no_of_clients=self.no_of_clients,
                                                             options_expect=self.dhcp_options_expect)
            logger.info(acquired_ip)
            acquired_ip_list.append(acquired_ip)



        self.verifyDHCPReleasePackage(session=self.spsessions[0], tg=self.tgs[1], interfaceNO=self.tgInterface[0],
                                          sessioninterface=self.lanInterfaceName[0], clients=acquired_ip_list[0])


    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.step.genInfo("Restore deployment for appliance.")
            self.step.genInfo(self.orig_deploymentjson)
            ret = appliancePost(RestURL.DEPLOYMENT, self.orig_deploymentjson)
            self.step.genInfo("%s" % ret)
            self.step.genStep("Restore TG network.")
            self.restoreTgNetwork(self.tgs[1], self.defaultRoute, self.orig_interfacecontent,self.interfaceNO,self.interfaceName)

            list([x.close() for x in self.spsessions])
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)