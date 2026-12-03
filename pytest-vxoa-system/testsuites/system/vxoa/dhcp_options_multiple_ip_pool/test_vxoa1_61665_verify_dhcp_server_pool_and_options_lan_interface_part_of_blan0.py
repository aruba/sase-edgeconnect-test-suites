import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.dhcp_options_pool,
    pytest.mark.test_vxoa_61665_verify_dhcp_server_pool_and_options_lan_interface_part_of_blan0
]
class TestVxoa61665VerifyDhcpServerPoolAndOptionsLanInterfacePartOfBlan0(SystemVxoaDhcpServerISC4NewTemp, SystemVxoaVRFTemp, DhcpHelpers, TestCase):
    """
    VXOA-62047: Verify dhcpd server if a LAN interface is re-configured to be part of blan0,
    Automation of CFD VXOA-61665, TE-938 DHCPd Fails if a LAN interface is re-configured to be part of blan0
    1. Configure DHCP server on lan0
    2. make sure DHCP server is up and running
    3. now create a bonded interface blan0 and include lan0
    4. now check dhcpd process in shell prompt, after creating blan0, dhcpd process should not be running
    5. lan0 interface will be deleted from the deployment page and all the LAN interface config will be removed
    6. now go to the deployment page and select blan0 interface  and re-configure all the parameters
    Features Covered: DHCP, blan, Link Aggregation
    author: bharath.g-m
    """
    def init(self):
        self.interfaceNO = 1
        self.interfaceName = "eth1"
        self.lanInterfaceNO = 0
        self.lanInterfaceName = "lan0"
        self.tgInterface = 1
        self.gw = ""
        self.rangeStart = 120
        self.rangeEnd = 140
        self.lease = 3600
        self.dns = [(lab_credentials.get('ip_0385'))]
        self.ntpd = []
        self.lanVlanId = 0
        self.reboot_required = False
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
                             [43, 'vendor-encapsulated-options', 'String', 'f1:08:ac:16:14:2d:0a:41:c0:19'],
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
                                    [43, 'vendor-encapsulated-options', 'String', '241.8.172.22.20.45.10.65.192.25'],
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
        self.blan_interface = self.drive_data['blan_interface'][0]
        self.beyond9200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0412')))


    def test_vxoa_61665_verify_dhcp_server_pool_and_options_lan_interface_part_of_blan0(self):
        # save init configuration before every changes
        self.orig_interfacecontent = self.tgs[1]['tgsess'].execute(
            "cat /etc/sysconfig/network-scripts/ifcfg-%s" % self.interfaceName).splitlines()
        json_data = applianceGet(RestURL.DEPLOYMENT)
        self.orig_deploymentjson = copy.deepcopy(json_data)
        self.step.genInfo(str(json_data))

        self.before()
        sys_info = getSystemInfo(self.spsessions[0])
        self.step.genStep("Configure %s as DHCP server on web deployment page:" % self.lanInterfaceName)
        self.setupDHCPServer(json_data=json_data, interfaceNO=self.lanInterfaceNO, gw=self.gw,
                             lanIp=sys_info["IP Address (%s)" % self.lanInterfaceName].split("/")[0],
                             rangeStart=self.rangeStart, rangeEnd=self.rangeEnd, lease=self.lease,
                             options=self.dhcp_options)

        ######
        # Check for the Alarms
        ######
        # Sleep time to generate the Alarm if any mis-configs in DHCP
        time.sleep(60)
        json_data = applianceGet(RestURL.ALARM)
        self.step.genInfo(str(json_data))
        if "DHCP server mis-configuration" in (str(json_data)):
            self.step.genInfo("Appliance has the Alarm of DHCP server mis-configuration")
        else:
            self.step.genInfo("Configuration of DHCP went on fine")

        self.step.genStep("Verify that DHCP Server process is started")
        applianceCliToShell(self.spsessions[0])
        ret = self.spsessions[0].execute(" ps -ef | grep dhcpd")
        if "defunct" in ret:
            self.step.genInfo("DHCP Server process is NOT started and in Defunct state")
            assert_false("defunct" in ret, "DHCP Server process is NOT started and in Defunct state")
        else:
            self.step.genInfo("DHCP Server process is started and running")
            assert_true("defunct" not in ret, "Check of DHCP Server process is started and running")

        ret = self.spsessions[0].execute(" ps -ef | grep dhcpd")
        assert_true("/usr/sbin/dhcpd -d -lf /var/opt/tms/dhcpd/dhcpd.leases lan0" in ret)

        dhcp_config = self.spsessions[0].execute(" cat /etc/dhcp/dhcpd.conf")
        applianceShellToCli(self.spsessions[0])
        # Check for the dhcpd.conf in the appliance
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
                            self.step.genInfo("Option %s name %s type %s and Option value %s" %
                                              (self.dhcp_options[i][0], self.dhcp_options[i][1],
                                               self.dhcp_options[i][2], dhcp_configured[1]))
                        else:
                            self.step.genInfo("Please check Expected :%s Actual: %s" %
                                              (str(self.dhcp_options[i][3]), dhcp_configured[1]))

        ######
        self.verifyDHCPRequestPackage(session=self.spsessions[0], tg=self.tgs[1], interfaceNO=1,
                                      sessioninterface=self.lanInterfaceName, options=self.dhcp_options,
                                      options_expect=self.dhcp_options_expect, options_check=True)

        for app in getGmsRestSession(GmsRestURL.APPLIANCE):
            if app['ip'] == self.sps[0]['mgmt_addr']:
                self.appliance_nepk = app['nePk']
        logger.info(self.appliance_nepk)
        ###Get VXOA version
        self.vxoa_version = getApplianceVersion(self.spsessions[0], "full")
        if self.beyond9200:
            data_linkBonding = {self.blan_interface:
                                    {"portlist": self.lanInterfaceName,
                                     "mtu": "1500",
                                     "mode": 2,
                                     "lacpRate": "slow",
                                     "lacpSystemPriority": 65535,
                                     "lacpComment": ""},
                                "isforceDelete": True}
        else:
            data_linkBonding = {self.blan_interface: {"portlist": self.lanInterfaceName, "mtu": "1500"},
                            "isforceDelete": True}
        ret = postGmsRestSession(GmsRestURL.APPLIANCE_LINK_BONDING % self.appliance_nepk, data_linkBonding)
        ######
        # Check for the Alarms
        ######
        # Sleep time to generate the Alarm if any mis-configs in DHCP
        time.sleep(60)
        json_data = applianceGet(RestURL.ALARM)
        self.step.genInfo(str(json_data))
        if "DHCP server mis-configuration" in (str(json_data)):
            self.step.genInfo("Appliance has the Alarm of DHCP server mis-configuration")
        else:
            self.step.genInfo("Configuration of DHCP went on fine")

        self.step.genStep("Verify that DHCP Server process is started")
        applianceCliToShell(self.spsessions[0])
        ret = self.spsessions[0].execute(" ps -ef | grep dhcpd")
        if "defunct" in ret:
            self.step.genInfo("DHCP Server process is NOT started and in Defunct state")
            assert_false("defunct" in ret, "DHCP Server process is NOT started and in Defunct state")
        else:
            self.step.genInfo("DHCP Server process is started and running")
            assert_true("defunct" not in ret,
                        "Check of DHCP Server process is not in defunct state and also not running")

        ret = self.spsessions[0].execute(" ps -ef | grep dhcpd")
        assert_false("/usr/sbin/dhcpd -d -lf /var/opt/tms/dhcpd/dhcpd.leases lan0" in ret,
                     "verify dhcpd process should not be running")
        self.blan_deploymentjson = self.orig_deploymentjson
        self.blan_deploymentjson['modeIfs'][0]['ifName'] = self.blan_interface
        ret = appliancePost(RestURL.DEPLOYMENT, self.blan_deploymentjson)
        self.setupDHCPServer(json_data=self.blan_deploymentjson, interfaceNO=self.lanInterfaceNO, gw=self.gw,
                             lanIp=sys_info["IP Address (%s)" % self.lanInterfaceName].split("/")[0],
                             rangeStart=self.rangeStart, rangeEnd=self.rangeEnd, lease=self.lease,
                             options=self.dhcp_options)
        json_data = applianceGet(RestURL.ALARM)
        self.step.genInfo(str(json_data))
        if "DHCP server mis-configuration" in (str(json_data)):
            self.step.genInfo("Appliance has the Alarm of DHCP server mis-configuration")
        else:
            self.step.genInfo("Configuration of DHCP went on fine")
        self.step.genStep("Verify that DHCP Server process is started")
        applianceCliToShell(self.spsessions[0])
        ret = self.spsessions[0].execute(" ps -ef | grep dhcpd")
        if "defunct" in ret:
            self.step.genInfo("DHCP Server process is NOT started and in Defunct state")
            assert_false("defunct" in ret, "DHCP Server process is NOT started and in Defunct state")
        else:
            self.step.genInfo("DHCP Server process is started and running")
            assert_true("defunct" not in ret, "Check of DHCP Server process is started and running")
        time.sleep(30)
        ret = self.spsessions[0].execute(" ps -ef | grep dhcpd")
        assert_true("/usr/sbin/dhcpd -d -lf /var/opt/tms/dhcpd/dhcpd.leases %s" % self.blan_interface in ret)

        dhcp_config = self.spsessions[0].execute(" cat /etc/dhcp/dhcpd.conf")
        applianceShellToCli(self.spsessions[0])
        # Check for the dhcpd.conf in the appliance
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
                            self.step.genInfo("Option %s name %s type %s and Option value %s" %
                                              (self.dhcp_options[i][0], self.dhcp_options[i][1],
                                               self.dhcp_options[i][2], dhcp_configured[1]))
                        else:
                            self.step.genInfo("Please check Expected :%s Actual: %s" %
                                              (str(self.dhcp_options[i][3]), dhcp_configured[1]))

        self.verifyDHCPReleasePackage(session=self.spsessions[0], tg=self.tgs[1], interfaceNO=1,
                                      sessioninterface=self.lanInterfaceName)
        self.after()

    def verifyDhcpClientMessages(self, message):
        acquired_ip = re.findall(r'Acquired IP: (.*)', message)[0].strip()
        self.step.genInfo("IP range start:%s, range end:%s")
        self.step.genInfo("Acquired IP:%s" % acquired_ip)
        assert_true(acquired_ip != "")
        acquired_ip_end = acquired_ip.split(".")[-1]
        assert_true(int(self.rangeStart) <= int(acquired_ip_end) <= int(self.rangeEnd))

    def restoreTgNetwork(self, tg,defaultRoute, orig_interfacecontent, interfaceNO, interfaceName):
        self.step.genInfo("Restore configuration for tg.")
        list(map(lambda x: tg['tgsess'].execute("ip route add %s" % x), defaultRoute))
        tg['tgsess'].execute("echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth%d" %
                             ("\r".join(orig_interfacecontent), interfaceNO))
        self.restartInterface(tg, interfaceName)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.step.genInfo("Restore deployment for appliance.")
            self.del_interface(self.sps[0], "blan0")
            data_linkBonding = {"isforceDelete": True}
            ret = postGmsRestSession(GmsRestURL.APPLIANCE_LINK_BONDING % self.appliance_nepk, data_linkBonding)
            time.sleep(30)
            self.step.genInfo(self.orig_deploymentjson)
            appliancePost(RestURL.DEPLOYMENT, self.orig_deploymentjson)
            self.orig_deploymentjson['modeIfs'][0]['ifName'] = self.lanInterfaceName
            appliancePost(RestURL.DEPLOYMENT, self.orig_deploymentjson)
            self.step.genInfo("%s" % ret)
            self.step.genStep("Restore TG network.")
            self.restoreTgNetwork(self.tgs[1], self.defaultRoute, self.orig_interfacecontent,
                                  self.interfaceNO, self.interfaceName)
            list(map(lambda x: x.close(), self.spsessions))
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)