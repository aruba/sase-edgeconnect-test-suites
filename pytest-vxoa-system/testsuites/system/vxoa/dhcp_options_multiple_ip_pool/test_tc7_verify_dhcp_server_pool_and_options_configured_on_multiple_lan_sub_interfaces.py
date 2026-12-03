import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.dhcp_options_pool,
    pytest.mark.test_verify_dhcp_server_pool_and_options_configured_on_multiple_lan_sub_interfaces
]
class TestVerifyDhcpServerPoolAndOptionsConfiguredOnMultipleLanSubInterfaces(SystemVxoaDhcpServerISC4NewTemp, DhcpHelpers, TestCase):
    """
    VXOA-59734: Verification of DHCP server functionality when configured on LAN sub-interfaces
    author: <redacted>
    """
    def init(self):
        self.interfaceName = ["eth1", "eth2"]
        self.lanInterfaceNO = [0, 1]
        self.lanInterfaceName = ["lan0", "lan1"]
        self.tgInterface = [1, 2]
        self.dns = [(lab_credentials.get('ip_0385'))]
        self.gw = ""
        self.vlanIdStart = [20, 30]
        self.vlanIdNum = 4
        self.rangeStart = 120
        self.rangeEnd = 140
        self.lease = 60
        self.lanVlanId = 0
        self.reboot_required = False
        self.ip_pool_range = [[141, 150], [160, 170]]
        self.acquired_ip_list= []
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
                             [61, 'dhcp-client-identifier','ASCII/Binary',"\"hpe\""],
                             [62, 'nwip-domain','String','test'],
                             [64, 'nisplus-domain','String','test'],
                             [65, 'nisplus-servers','IP Addresses',(lab_credentials.get('ip_0013'))],
                             [66, 'tftp-server-name','String','test'],
                             [67, 'bootfile-name','String','test'],
                             [68, 'mobile-ip-home-agent','IP Addresses',(lab_credentials.get('ip_0013'))],
                             [69, 'smtp-server','IP Addresses',(lab_credentials.get('ip_0013'))],
                             [70, 'pop-server','IP Addresses',(lab_credentials.get('ip_0013'))],
                             [71, 'nntp-server','IP Addresses',(lab_credentials.get('ip_0013'))],
                             [72, 'www-server','IP Addresses',(lab_credentials.get('ip_0013'))],
                             [73, 'finger-server','IP Addresses',(lab_credentials.get('ip_0013'))],
                             [74, 'irc-server','IP Addresses',(lab_credentials.get('ip_0013'))],
                             [75, 'streettalk-server','IP Addresses',(lab_credentials.get('ip_0013'))],
                             [76, 'streettalk-directory-assistance-server','IP Addresses',(lab_credentials.get('ip_0013'))],
                             [77, 'user-class','String','test'],
                             [78, 'slp-directory-agent','String',('TRUE ' + lab_credentials.get('ip_0013'))],
                             [79, 'slp-service-scope','String','TRUE'],
                             [81, 'fqdn','String',"\"test\""],
                             [85, 'nds-servers','IP Addresses',(lab_credentials.get('ip_0013'))],
                             [86, 'nds-tree-name','String','test'],
                             [87, 'nds-context','String','test'],
                             [88, 'bcms-controller-names','ASCII/Binary',"\"test\""],
                             [89, 'bcms-controller-address','IP Addresses',(lab_credentials.get('ip_0013'))],
                             [91, 'client-last-transaction-time','Number',1000],
                             [93, 'pxe-system-type','Numbers',1000],
                             [98, 'uap-servers','String','test'],
                             [99, 'geoconf-civic','ASCII/Binary',"\"hpe\""],
                             [100, 'pcode','String','test'],
                             [101, 'tcode','String','test'],
                             [112, 'netinfo-server-address','IP Addresses',(lab_credentials.get('ip_0013'))],
                             [113, 'netinfo-server-tag','String','test'],
                             [114, 'default-url','String','test'],
                             [116, 'auto-config','Number','16'],
                             [117, 'name-service-search','Numbers',1000],
                             [118, 'subnet-selection','IP Address','test'],
                             [119, 'domain-search', 'ASCII/Binary','\"hpe.com\"'],
                             [124, 'vivco','ASCII/Binary',"\"100\""],
                             [125, 'vivso','ASCII/Binary',"\"100\""],
                             [136, 'pana-agent','IP Addresses',(lab_credentials.get('ip_0013'))],
                             [138, 'capwap-ac-v4','IP Addresses',(lab_credentials.get('ip_0013'))],
                             [141, 'sip-ua-cs-domains','ASCII/Binary','\"104 112 101\"'],
                             [142, 'ipv4-addresses-andsf','IP Addresses',(lab_credentials.get('ip_0013'))],
                             [150, 'tftp-server-address', 'IP Addresses', (lab_credentials.get('ip_0013'))],
                             [160, 'v4-captive-portal','String','test'],
                             [209, 'loader-configfile','String','test'],
                             [210, 'loader-pathprefix','String','test'],
                             [211, 'loader-reboottime','Number',1000],
                             [214, ' ','ASCII/Binary','\"104 112 101\"'],
                             [215, ' ','ASCII/Binary','\"104 112 101\"']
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
                             [61, 'dhcp-client-identifier','ASCII/Binary','hardware-type 104, 70:65'],
                             [62, 'nwip-domain','String','1952805748'],
                             [64, 'nisplus-domain','String','29797,29556'],
                             [65, 'nisplus-servers','IP Addresses','one.one.one.one'],
                             [66, 'tftp-server-name','String','test'],
                             [67, 'bootfile-name','String','test'],
                             [68, 'mobile-ip-home-agent','IP Addresses','one.one.one.one'],
                             [69, 'smtp-server','IP Addresses','one.one.one.one'],
                             [70, 'pop-server','IP Addresses','one.one.one.one'],
                             [71, 'nntp-server','IP Addresses','one.one.one.one'],
                             [72, 'www-server','IP Addresses','one.one.one.one'],
                             [73, 'finger-server','IP Addresses','one.one.one.one'],
                             [74, 'irc-server','IP Addresses','one.one.one.one'],
                             [75, 'streettalk-server','IP Addresses','one.one.one.one'],
                             [76, 'streettalk-directory-assistance-server','IP Addresses','one.one.one.one'],
                             [77, 'user-class','String',''],
                             [78, 'slp-directory-agent','String',(lab_credentials.get('ip_0013'))],
                             [79, 'slp-service-scope','String','1'],
                             [81, 'fqdn','String','[E] 101/115 "t"'],
                             [85, 'nds-servers','IP Addresses','16843009'],
                             [86, 'nds-tree-name','String','1952805748'],
                             [87, 'nds-context','String','1952805748'],
                             [88, 'bcms-controller-names','ASCII/Binary','"^Dtest^@"'],
                             [89, 'bcms-controller-address','IP Addresses',(lab_credentials.get('ip_0013'))],
                             [91, 'client-last-transaction-time','Number',(lab_credentials.get('ip_0007'))],
                             [93, 'pxe-system-type','Numbers',1000],
                             [98, 'uap-servers','String','test'],
                             [99, 'geoconf-civic','ASCII/Binary','104.112.101'],
                             [100, 'pcode','String','test'],
                             [101, 'tcode','String','test'],
                             [112, 'netinfo-server-address','IP Addresses',(lab_credentials.get('ip_0013'))],
                             [113, 'netinfo-server-tag','String','test'],
                             [114, 'default-url','String','test'],
                             [116, 'auto-config','Number','16'],
                             [117, 'name-service-search','Numbers',1000],
                             [118, 'subnet-selection','IP Address','test'],
                             [119, 'domain-search', 'ASCII/Binary','\"hpe.com\"'],
                             [124, 'vivco','ASCII/Binary',"\"100\""],
                             [125, 'vivso','ASCII/Binary',"\"100\""],
                             [136, 'pana-agent','IP Addresses',(lab_credentials.get('ip_0013'))],
                             [138, 'capwap-ac-v4','IP Addresses',(lab_credentials.get('ip_0013'))],
                             [141, 'sip-ua-cs-domains','ASCII/Binary','\"104 112 101\"'],
                             [142, 'ipv4-addresses-andsf','IP Addresses',(lab_credentials.get('ip_0013'))],
                             [150, 'tftp-server-address', 'IP Addresses', (lab_credentials.get('ip_0013'))],
                             [160, 'v4-captive-portal','String','test'],
                             [209, 'loader-configfile','String','test'],
                             [210, 'loader-pathprefix','String','test'],
                             [211, 'loader-reboottime','Number',1000],
                             [214, ' ','ASCII/Binary','\"104 112 101\"'],
                             [215, ' ','ASCII/Binary','\"104 112 101\"']
                             ]

    def test_tc7_verify_dhcp_server_pool_and_options_configured_on_multiple_lan_sub_interfaces(self):
        # save init configuration before every changes
        json_data = applianceGet(RestURL.DEPLOYMENT)
        self.orig_deploymentjson = copy.deepcopy(json_data)
        self.step.genInfo(str(json_data))
        self.before()

        for i in (0, 1):
            self.unConfigVlanOnTG(self.interfaceName[i], self.vlanIdNum, self.vlanIdStart[i])
            self.step.genStep(
                "Configure %s as DHCP server on web deployment page or with CLI commands:" % self.lanInterfaceName[i])
            self.configureSubInterfaceFromAppliance(json_data=json_data, interface_name=self.lanInterfaceName[i],
                                                    num=self.vlanIdNum, vlanIdStart=self.vlanIdStart[i], options =self.dhcp_options, ip_pool_range = self.ip_pool_range)
        ######
        # Check for the Alarms
        ######
        # Sleep time to generate the Alarm if any mis-configs in DHCP
        time.sleep(60)
        alarm_json_data = applianceGet(RestURL.ALARM)
        self.step.genInfo(str(alarm_json_data))
        if "DHCP server mis-configuration" in (str(alarm_json_data)):
            self.step.genInfo("DHCP server mis-configuration Alarm seen Please check DHCP server configurations")
        else:
            self.step.genInfo("No Alarm - Configuration of DHCP is fine - Proceed")

        for i in (0, 1):
            self.step.genStep("Configure vlan and verify dhcp client on TG for %s" % self.interfaceName[i])
            self.configVlanAndVerifyDhcpClientOnTG(self.interfaceName[i], self.vlanIdNum, self.vlanIdStart[i], self.lanInterfaceName[i], options=self.dhcp_options, options_check=True, options_expect=self.dhcp_options_expect)

    def verifyDhcpServer(self):
        self.step.genStep("Verify that DHCP Server process is started")
        applianceCliToShell(self.spsessions[0])
        ret = self.spsessions[0].execute(" ps -ef | grep dhcpd")
        applianceShellToCli(self.spsessions[0])
        assert_true("/usr/sbin/dhcpd -d -lf /var/opt/tms/dhcpd/dhcpd.leases" in ret)


    def configVlanAndVerifyDhcpClientOnTG(self, interface_name, num, start, lan_interface_name, options=[], options_check=True, options_expect=[]):
        for vlan in range(start, start + num):
            self.step.genInfo("Add vlan: %s.%d" %(interface_name, vlan))
            self.tgs[1]["tgsess"].execute("ip link add link %s name %s.%d type vlan id %d"
                                          % (interface_name, interface_name, vlan, vlan))
            self.tgs[1]["tgsess"].execute("killall dhclient")

            self.step.genStep("Verify DHCP Server functionality: Discover,Offer,Request,Ack")
            applianceCliToShell(self.spsessions[0])
            self.spsessions[0].execute("killall tcpdump")
            self.step.genInfo("lan_interface_name is :%s" % lan_interface_name)
            lan_sub_interface_name = str(lan_interface_name) + "." + str(vlan)
            self.step.genInfo("lan_sub_interface_name is :%s" % lan_sub_interface_name)
            self.spsessions[0].execute(
                "tcpdump -i %s -s 0 -w ~/111target.cap udp and port 67 and port 68 &" % lan_sub_interface_name)

            self.step.genInfo("DHCP client to get ip address")
            # response = self.tgs[0]["tgsess"].execute("dhclient %s.%d -v -T 300" % (interface_name, vlan))
            response = self.tgs[1]["tgsess"].execute("dhclient %s.%d -v" % (interface_name, vlan))
            logger.info("response is : %s" % response)
            acquired_ip = re.findall(r'DHCPACK of ([0-9]+.[0-9]+.[0-9]+.[0-9]+)', response)
            self.step.genInfo("DHCP client ip address: %s" % acquired_ip)
            assert_true(len(acquired_ip) > 0)

            self.spsessions[0].execute("killall tcpdump")
            self.spsessions[0].execute("cd ~")
            self.spsessions[0].execute("ls")
            messResult = self.spsessions[0].execute("tcpdump -r 111target.cap -vvv")
            applianceShellToCli(self.spsessions[0])
            logger.info("#####")
            self.step.genInfo(options)
            logger.info("#####")
            self.verifyDhcpServerMessage1(messResult, options, options_check, options_expect)
            self.step.genInfo("Type of acquired_ip %s is:%s " % (acquired_ip, type(acquired_ip)))
            self.step.genInfo("acquired_ip[0] is:%s " % acquired_ip[0])
            self.acquired_ip_list.append(acquired_ip[0])
            for ip in self.acquired_ip_list:
                self.verifyDhcpLeaseState(acuired_ip=ip, state='active')

            # self.tgs[1]["tgsess"].execute("dhclient %s.%d -r -v -T 30" % (interface_name, vlan))
            self.tgs[1]["tgsess"].execute("dhclient %s.%d -r -v" % (interface_name, vlan))
            time.sleep(5)
            res = self.tgs[1]["tgsess"].execute("ps aux |grep dhclient | grep -v grep")
            assert_true('dhclient' not in res)

            self.step.genInfo("DHCP client to get ip address")
            # response = self.tgs[1]["tgsess"].execute("dhclient %s.%d -v -T 300" % (interface_name, vlan))
            response = self.tgs[1]["tgsess"].execute("dhclient %s.%d -v" % (interface_name, vlan))
            acquired_ip2 = re.findall(r'DHCPACK of ([0-9]+.[0-9]+.[0-9]+.[0-9]+)', response)
            self.step.genInfo("DHCP client ip address: %s" % acquired_ip2)
            assert_true((acquired_ip == acquired_ip2))

            # self.tgs[1]["tgsess"].execute("dhclient %s.%d -r -v -T 300" % (interface_name, vlan))
            self.tgs[1]["tgsess"].execute("dhclient %s.%d -r -v" % (interface_name, vlan))
            time.sleep(5)
            res = self.tgs[1]["tgsess"].execute("ps aux |grep dhclient | grep -v grep")
            assert_true('dhclient' not in res)

            self.step.genInfo("DHCP client to get ip address")
            # response = self.tgs[1]["tgsess"].execute("dhclient %s.%d -v -T 30" % (interface_name, vlan))
            response = self.tgs[1]["tgsess"].execute("dhclient %s.%d -v" % (interface_name, vlan))
            acquired_ip3 = re.findall(r'DHCPACK of ([0-9]+.[0-9]+.[0-9]+.[0-9]+)', response)
            self.step.genInfo("DHCP client ip address: %s" % acquired_ip3)
            assert_true((acquired_ip == acquired_ip3))

    def unConfigVlanOnTG(self, interface_name, num, start):
        for vlan in range(start, start + num):
            self.tgs[1]["tgsess"].execute("ip link del %s.%d" % (interface_name, vlan))

    def verifyDhcpServerMessage1(self, message, options, options_check, options_expect):
        self.step.genInfo(options)
        self.step.genInfo(options_check)
        self.step.genInfo(message)
        if options_check:
            for line in message.splitlines():
                match = re.findall(r'Option ([0-9]+), length [0-9]+: (.*)', line)
                if match:
                    for i in range(len(options)):
                        if (options[i][0] == int(match[0][0])):
                            if (str(options_expect[i][3]) in str(match[0][1])):
                                self.step.genInfo("Configured Option %s Value %s and Actual Option %s Value %s" % (options[i][0], options_expect[i][3], match[0][0], match[0][1]))
                            else:
                                self.step.genInfo("###########Configured Option %s Value %s NOT same as Actual Option %s Value %s" % (options[i][0], options_expect[i][3], match[0][0], match[0][1]))
                        # else:
                            # self.step.genInfo("Configured Option %s Value '%s' is NOT there" % (options[i][0], options[i][3]))


    def restoreConfigforTg(self):
        self.tgs[1]["tgsess"].execute("killall dhclient")
        for i in (0, 1):
            self.unConfigVlanOnTG(self.interfaceName[i], self.vlanIdNum, self.vlanIdStart[i])

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.step.genInfo("Restore configuration for tg.")
            self.restoreConfigforTg()
            self.step.genInfo("Restore deployment for appliance.")
            ret = appliancePost(RestURL.DEPLOYMENT, self.orig_deploymentjson)
            list([x.close() for x in self.spsessions])
            clearAllTgInfos(self.tgs)

        except Exception as e:
            self.step.genWarning("Exception: %s" % e)