import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_dhcp_failover,
    pytest.mark.datapath_dhcp_failover,
    pytest.mark.test_dhcp_failover_yy_role_primary_with_options_configured
]
class TestDhcpFailoverYyRolePrimaryWithOptionsConfigured(SystemVxoaDhcpFailoverNewTemp, SystemVxoaDhcpServerISC4Temp, TestCase):
    """
    VXOA-59735: test_dhcp_failover_yy_role_primary_with_options_configured

    author: Bharath, <redacted>
    """

    def init(self):
        self.tg_names = ['tga']
        self.lanInterfaceName = ["lan0", "lan1"]
        self.tgInterface = [1]
        self.mclt = 60
        self.my_ip = self.tb_params['ecva-lan0-ip']
        self.peer_ip = self.tb_params['ecvc-lan0-ip']
        self.eth1_dhcp_ip = (lab_credentials.get('ip_1614'))
        self.backup_ip_range = list(range(21, 120))
        self.free_ip_range = list(range(121, 139))
        self.mac_address = self.drive_data['mac_address'][0]
        self.dhcp_server = self.tb_params['ecva-lan0-ip']
        self.ip_pool_range = [[140, 150], [160, 170], [180, 190]]
        self.no_of_clients = 3
        self.exp_dhcp_exchange_msgs = [r'%s.*%s.*Connect xid: 0' % (self.my_ip, self.peer_ip),
                                       r'%s.*%s.*State xid: 0' % (self.peer_ip, self.my_ip),
                                       r'%s.*%s.*Update request all' % (self.my_ip, self.peer_ip),
                                       r'%s.*%s.*Binding update' % (self.peer_ip, self.my_ip),
                                       r'%s.*%s.*Binding acknowledge' % (self.my_ip, self.peer_ip),
                                       r'%s.*%s.*Update done' % (self.peer_ip, self.my_ip),
                                       r'%s.*%s.*State' % (self.my_ip, self.peer_ip),
                                       r'%s.*%s.*State' % (self.peer_ip, self.my_ip),
                                       r'%s.*%s.*Contact' % (self.my_ip, self.peer_ip),
                                       r'%s.*%s.*Contact' % (self.peer_ip, self.my_ip),
                                       r'%s.*%s.*DHCP Discover' % (('0.0.0.0'), ('255.255.255.255')),
                                       r'%s.*%s.*DHCP Offer' % (self.dhcp_server, ('255.255.255.255')),
                                       r'%s.*%s.*DHCP Request' % (('0.0.0.0'), ('255.255.255.255')),
                                       r'%s.*%s.*DHCP ACK' % (self.dhcp_server, ('255.255.255.255')),
                                       r'%s.*%s.*Binding update' % (self.my_ip, self.peer_ip),
                                       r'%s.*%s.*Binding acknowledge' % (self.peer_ip, self.my_ip)]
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

    def test_dhcp_failover_yy_role_primary_with_options_configured(self):
        try:
            self.setupTcpdump()
            #sys_info = getSystemInfo(self.spsessions[0])
            a_sys_info = getSystemInfo(self.spsessions[0])
            c_sys_info = getSystemInfo(self.spsessions[1])
            self.alanIp = a_sys_info["IP Address (%s)" % self.lanInterfaceName[0]].split("/")[0]
            self.clanIp = c_sys_info["IP Address (%s)" % self.lanInterfaceName[0]].split("/")[0]
            self.configureDhcpServerOnLan(nepk=self.ecva_ne, interface='lan0', lan_ip=self.alanIp)
            self.configureDhcpServerOnLan(nepk=self.ecvc_ne, interface='lan0', lan_ip=self.clanIp)
            self.lanIp = self.alanIp
            self.configureDhcpFailoverOnLan(nepk=self.ecva_ne, interface='lan0', my_ip=self.my_ip,
                                            peer_ip=self.peer_ip, role='primary', enable=True, mclt=self.mclt, lan_ip = self.lanIp, ip_pool_range=self.ip_pool_range, options=self.dhcp_options)
            self.configureDhcpFailoverOnLan(nepk=self.ecvc_ne, interface='lan0', my_ip=self.peer_ip,
                                            peer_ip=self.my_ip, role='secondary', enable=True, lan_ip = self.lanIp, ip_pool_range=self.ip_pool_range, options=self.dhcp_options)
            self.verifyBothAppliancesNormal()
            ######
            # Check for the Alarms
            ######
            # Sleep time to generate the Alarm if any mis-configs in DHCP
            self.verifyDhcpServerProcessIsNormal(sps=[self.sps[0], self.sps[2]],
                                                     sessions = [self.spsessions[0],self.spsessions[1]],
                                                     intf =self.drive_data['dhcp_server_inf'][0])
                                                     
            clients = self.verifyDHCPRequestPackage(session=self.spsessions[0], tg=self.tgs[0], interfaceNO=1,
                                                    sessioninterface=self.lanInterfaceName[0],
                                                    no_of_clients=self.no_of_clients,
                                                    options=self.dhcp_options, options_check=True,
                                                    options_expect=self.dhcp_options_expect,  ip_state = "active")

            #self.verifyDHCPOptionsPackage(session=self.spsessions[0], tg=self.tgs[0], interfaceNO=1,
            #                              sessioninterface=self.lanInterfaceName[0], options=self.dhcp_options, options_check=True, options_expect=self.dhcp_options_expect)
            
            self.spsessions[0].execute("interface %s shutdown"% self.lanInterfaceName[0])
            self.spsessions[0].execute("interface %s shutdown" % self.lanInterfaceName[1])
            time.sleep(10)
            clients = self.verifyDHCPRequestPackage(session=self.spsessions[1], tg=self.tgs[0], interfaceNO=1,
                                                    sessioninterface=self.lanInterfaceName[0],
                                                    no_of_clients=self.no_of_clients,
                                                    options=self.dhcp_options, options_check=True,
                                                    options_expect=self.dhcp_options_expect, ip_state = "backup")

            #self.verifyDHCPOptionsPackage(session=self.spsessions[1], tg=self.tgs[0], interfaceNO=1,
            #                              sessioninterface=self.lanInterfaceName[0], options=self.dhcp_options, options_check=True, options_expect=self.dhcp_options_expect)
            #self.verifyDhcpLeaseState(acuired_ip=self.acquired_ip_list, state='backup',session=self.sps[1])
            self.spsessions[0].execute("no interface %s shutdown" % self.lanInterfaceName[0])
            self.spsessions[0].execute("no interface %s shutdown" % self.lanInterfaceName[1])
            time.sleep(10)
            clients = self.verifyDHCPRequestPackage(session=self.spsessions[1], tg=self.tgs[0], interfaceNO=1,
                                                    sessioninterface=self.lanInterfaceName[0],
                                                    no_of_clients=self.no_of_clients,
                                                    options=self.dhcp_options, options_check=True,
                                                    options_expect=self.dhcp_options_expect, ip_state="active")

            #self.verifyDHCPOptionsPackage(session=self.spsessions[0], tg=self.tgs[0], interfaceNO=1,
            #                              sessioninterface=self.lanInterfaceName[0], options=self.dhcp_options, options_check=True, options_expect=self.dhcp_options_expect)
            self.verifyBothAppliancesNormal()
        except Exception as e:
            logger.info("Seeing an exception")
            self.tearDown()
        finally:
            self.spsessions[0].execute("no interface %s shutdown" % self.lanInterfaceName[0])
            self.spsessions[0].execute("no interface %s shutdown" % self.lanInterfaceName[1])
        self.tearDown()    
    
    def tearDown(self):
        try:
            if self.beyond9010:
                 self.delete_segments()
                 self.disable_vrf()
            self.step.genStep("Restore settings.")
            appliancePostBySp(RestURL.DEPLOYMENT, self.init_deploymentjson_ecva, self.sps[0])
            appliancePostBySp(RestURL.DEPLOYMENT, self.init_deploymentjson_ecvc, self.sps[2])

        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
    
    def verifyDHCPOptionsPackage(self, session, tg, interfaceNO, sessioninterface, options=[], options_check=True, options_expect=[]):
        self.step.genStep("Verify DHCP Server functionality: Discover,Offer,Request,Ack")
        logger.info("interfaceNO:%s ****** tgInterface:%s " % (interfaceNO, self.tgInterface))
        applianceCliToShell(session)
        session.execute("killall tcpdump")
        session.execute("tcpdump -i %s -s 0 -w ~/111target.cap udp and port 67 and port 68 &" % sessioninterface)
        tg_config = self.get_tg_config(tg=tg, interface=interfaceNO)
        logger.info("tg_config:%s"%tg_config)
        self.step.genStep("Initiate DHCP Discover request")
        tg['tgsess'].execute('cd ~/dhtest-master')
        tg['tgsess'].execute('killall dhtest')
        self.step.genInfo('./dhtest -m %s -i eth%s -V -T 300' % (str(tg_config[0][0]), interfaceNO))
        # ./dhtest -m 00:0C:29:0E:21:49 -i eth1 -V -T 300
        response = tg['tgsess'].execute(
            './dhtest -m %s -i eth%s -V -T 300' % (str(tg_config[0][0]), interfaceNO))
        tg['tgsess'].execute('killall dhtest')
        time.sleep(5)
        session.execute("killall tcpdump")
        session.execute("cd ~")
        session.execute("ls")
        messResult = session.execute("tcpdump -r 111target.cap -vvv")
        applianceShellToCli(session)
        logger.info("#####")
        self.step.genInfo(options)
        logger.info("#####")
        self.verifyDhcpServerMessage1(messResult, options, options_check, options_expect)
        self.verifyDhcpClientMessages(response)
        self.acquired_ip = re.findall(r'Acquired IP: (.*)', response)[0].strip()
        logger.info("acquired_ip is :%s"% self.acquired_ip)
        self.acquired_ip_list.append(self.acquired_ip)
        time.sleep(5)
        self.verifyDhcpLeaseState(acuired_ip=self.acquired_ip_list, state='backup')
    def verifyDhcpLeaseState(self, acuired_ip, state, loop=30, session=[]):
        for ip in range(len(acuired_ip)):
            for i in range(loop):
                if session:
                    dhcp_lease = self.getDhcpLeaseByApplianceIp(acuired_ip[ip], session)
                else:
                    dhcp_lease = self.getDhcpLeaseByIp(acuired_ip[ip])
                if len(dhcp_lease) == 0:
                    time.sleep(1)
                elif "state" in dhcp_lease:
                    if dhcp_lease['state'] != state:
                        time.sleep(1)
                    else:
                        break
                else:
                    break
            assert_true(dhcp_lease['state'] == state)
    def getDhcpLeaseByIp(self, leaseIpAddress=''):
        self.step.genStep("Get DHCP Lease by IP %s on Appliance via rest api" % leaseIpAddress)
        assert_true(leaseIpAddress != '')
        dhcp_lease = {}
        for i in range(30):
            rest = applianceGet(RestURL.DHCP_LEASES)
            self.step.genInfo("DHCP Lease Rest Data: %s" % rest)
            if leaseIpAddress in rest:
                dhcp_lease = rest[leaseIpAddress]
                break
            else:
                time.sleep(1)
        return dhcp_lease
    def getDhcpLeaseByApplianceIp(self, leaseIpAddress='', session=[]):
        self.step.genStep("Get DHCP Lease by IP %s on Appliance via rest api" % leaseIpAddress)
        assert_true(leaseIpAddress != '')
        dhcp_lease = {}
        for i in range(30):
            rest = applianceGetBySp(RestURL.DHCP_LEASES, session)
            self.step.genInfo("DHCP Lease Rest Data: %s" % rest)
            if leaseIpAddress in rest:
                dhcp_lease = rest[leaseIpAddress]
                break
            else:
                time.sleep(1)
        return dhcp_lease
    def restore(self):
        self.releaseIPAddressFromTg()

