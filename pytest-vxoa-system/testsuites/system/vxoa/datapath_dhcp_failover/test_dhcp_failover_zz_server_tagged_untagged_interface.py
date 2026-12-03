import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_dhcp_failover,
    pytest.mark.datapath_dhcp_failover,
    pytest.mark.test_dhcp_failover_zz_server_tagged_and_untagged_interface
]
class TestDhcpFailoverzzServerTaggedAndUntaggedInterface(SystemVxoaDhcpFailoverNewTemp, SystemVxoaDhcpServerISC4Temp, TestCase):
    """
    VXOA-61450: test_dhcp_server + failover on Tagged and Untagged Interface

    author: <redacted>
    Category: Switching
    Feature: DHCP Failover
    CFD: VXOA-60623, TE-836

    TestSteps:
    1. Configure HA (Run setup testscript)
    2. Configure DHCP Server on both the appliances in HA i.e ECVA and ECVC lan0 (untagged interface)
    3. Configure DHCP Failover config with my ip and peer ip, verify DHCP server is up and running
    4. Add tagged interface on lan0 with vlan 110.
    5. Configure tagged interface ip as my ip in dhcp failover setting, verify DHCP service is up and running.
    6. Change the DHCP server from lan0 to newly added interface lan0.110 .
    7. Configure my ip and peer ip of untagged interface lan0 ip in DHCP faiolver settings.
    8. Verify DHCP server is up and running
    9. Repeat above steps with tagged and untagged combinations and verif DHCP service is running on correct interface wher DHCP server is configured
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



    def __enableLocalSubnets(self, status='enable'):
        for sess in self.spsessions:
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)
        self.step.genInfo("Sleep 20 seconds.")
        time.sleep(20)

    def __enableSubnetSharingAndAddLocal(self):
        self.step.genStep("Enable subnet sharing and add local subnets.")
        subents = {"auto_subnet": {"self": True, "add_local_lan": True, "add_local_wan": True}}
        self.indexes = ['a', 'b']
        list(map(lambda x: appliancePostByIndex(RestURL.SYSTEM, subents, x), self.indexes))


    def test_dhcp_failover_zz_server_tagged_and_untagged_interafce(self):
        try:
            ecva_json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
            self.orig_deploymentjson_ecva = copy.deepcopy(ecva_json_data)
            ecvc_json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
            self.orig_deploymentjson_ecvc = copy.deepcopy(ecvc_json_data)
            #self.step.genInfo(str(json_data))
            lan110 = ecva_json_data['modeIfs'][0]['applianceIPs'][0]
            lan110['ip'] = self.drive_data['lan110'][0]
            lan110['vlan'] = self.drive_data['lanvlan'][0]
            lan110['mask'] = 24
            lan110['lanSide'] = True
            lan110['wanSide'] = False
            self.orig_deploymentjson_ecva['modeIfs'][0]['applianceIPs'].append(lan110)
            appliancePostBySp(RestURL.DEPLOYMENT,self.orig_deploymentjson_ecva, self.sps[0])
            lan110['ip'] = self.drive_data['lan110'][1]
            self.orig_deploymentjson_ecvc['modeIfs'][0]['applianceIPs'].append(lan110)
            appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_ecvc, self.sps[2])


            a_sys_info = getSystemInfo(self.spsessions[0])
            c_sys_info = getSystemInfo(self.spsessions[1])
            self.alanIp = a_sys_info["IP Address (%s)" % self.lanInterfaceName[0]].split("/")[0]
            self.clanIp = c_sys_info["IP Address (%s)" % self.lanInterfaceName[0]].split("/")[0]

            self.step.genInfo("*********************************************************************************************************")
            self.step.genInfo("Configure DHCP Server and Failover on untagged interface %s and configure my_ip of the untagged interface" %self.lanInterfaceName[0])
            self.step.genInfo("**********************************************************************************************************")

            self.configureDhcpServerOnLan(nepk=self.ecva_ne, interface='lan0', lan_ip=self.alanIp)
            self.configureDhcpServerOnLan(nepk=self.ecvc_ne, interface='lan0', lan_ip=self.clanIp)

            self.configureDhcpFailoverOnLan(nepk=self.ecva_ne, interface=self.lanInterfaceName[0], my_ip=self.my_ip,
                                            peer_ip=self.peer_ip, role='primary', enable=True, mclt=self.mclt, lan_ip = self.alanIp, ip_pool_range=self.ip_pool_range, options=self.dhcp_options)
            self.configureDhcpFailoverOnLan(nepk=self.ecvc_ne, interface=self.lanInterfaceName[0], my_ip=self.peer_ip,
                                            peer_ip=self.my_ip, role='secondary', enable=True, mclt=self.mclt, lan_ip = self.clanIp, ip_pool_range=self.ip_pool_range, options=self.dhcp_options)
            self.verifyBothAppliancesNormal()
            #self.verifyFailoverStateNormal()

            self.verifyDhcpServerProcessIsNormal(sps=[self.sps[0], self.sps[2]],
                                                 sessions = [self.spsessions[0],self.spsessions[1]],
                                                 intf =self.drive_data['dhcp_server_inf'][0])


            self.step.genInfo("*********************************************************************************************************")
            self.step.genInfo("Configure DHCP Server and Failover on untagged interface %s and configure my_ip of the tagged interface %s"%(self.lanInterfaceName[0],self.drive_data['lanvlan'][0]))
            self.step.genInfo("**********************************************************************************************************")

            self.step.genInfo("Change dhcp failover settings my ip to the tagged interface ip i.e vlan %s ip %s"%(self.drive_data['lanvlan'][0],self.drive_data['lan110'][0]))
            ecva_json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
            ecva_json_data['dhcpFailover']['lan0']['my_ip']= self.drive_data['lan110'][0]
            ecva_json_data['dhcpFailover']['lan0']['peer_ip'] = self.drive_data['lan110'][1]
            appliancePostBySp(RestURL.DEPLOYMENT, ecva_json_data, self.sps[0])

            ecvc_json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
            ecvc_json_data['dhcpFailover']['lan0']['my_ip'] = self.drive_data['lan110'][1]
            ecvc_json_data['dhcpFailover']['lan0']['peer_ip'] = self.drive_data['lan110'][0]
            appliancePostBySp(RestURL.DEPLOYMENT, ecvc_json_data, self.sps[2])

            self.verifyBothAppliancesNormal()
            #self.verifyFailoverStateNormal()
            self.verifyDhcpServerProcessIsNormal(sps=[self.sps[0], self.sps[2]],
                                                 sessions=[self.spsessions[0], self.spsessions[1]],
                                                 intf=self.drive_data['dhcp_server_inf'][0])

            self.configureDhcpServerOnLan(nepk=self.ecva_ne, interface='lan0',lan_ip=self.alanIp,enable = False)
            self.configureDhcpServerOnLan(nepk=self.ecvc_ne, interface='lan0',lan_ip=self.clanIp,  enable=False)
            self.step.genInfo("*********************************************************************************************************")
            self.step.genInfo("Configure DHCP Server and Failover on tagged interface %s and configure my_ip of the untagged interface" %
                self.lanInterfaceName[0])
            self.step.genInfo("**********************************************************************************************************")

            self.configureDhcpServerOnLan(nepk=self.ecva_ne, interface='lan0',
                                          lan_ip=self.drive_data['lan110'][0].split("/")[0], gw=[self.drive_data['lan110'][0]])
            self.configureDhcpServerOnLan(nepk=self.ecvc_ne, interface='lan0',
                                          lan_ip=self.drive_data['lan110'][1].split("/")[0], gw=[self.drive_data['lan110'][0]])
            self.configureDhcpFailoverOnLan(nepk=self.ecva_ne, interface='lan0', my_ip=self.my_ip,
                                            peer_ip=self.peer_ip, role='primary', enable=True,
                                            mclt=self.mclt, lan_ip=self.drive_data['lan110'][0].split("/")[0],
                                            ip_pool_range=self.ip_pool_range, options=self.dhcp_options)
            self.configureDhcpFailoverOnLan(nepk=self.ecvc_ne, interface='lan0', my_ip=self.peer_ip,
                                            peer_ip=self.my_ip, role='secondary', enable=True,
                                            mclt=self.mclt, lan_ip=self.drive_data['lan110'][1].split("/")[0],
                                            ip_pool_range=self.ip_pool_range, options=self.dhcp_options)

            self.verifyBothAppliancesNormal()
            #self.verifyFailoverStateNormal()
            self.verifyDhcpServerProcessIsNormal(sps=[self.sps[0], self.sps[2]],
                                                 sessions=[self.spsessions[0], self.spsessions[1]],
                                                 intf=self.drive_data['dhcp_server_inf'][1])

            self.step.genInfo(
                "*********************************************************************************************************")
            self.step.genInfo(
                "Configure DHCP Server and Failover on tagged interface %s and configure my_ip of the tagged interface" %
                self.lanInterfaceName[0])
            self.step.genInfo(
                "**********************************************************************************************************")
            self.step.genInfo("Change dhcp failover settings my ip to the untagged interface ip ")
            ecva_json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
            ecva_json_data['dhcpFailover']['lan0']['my_ip'] = self.drive_data['lan110'][0]
            ecva_json_data['dhcpFailover']['lan0']['peer_ip'] = self.drive_data['lan110'][1]
            appliancePostBySp(RestURL.DEPLOYMENT, ecva_json_data, self.sps[0])
            ecvc_json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
            ecvc_json_data['dhcpFailover']['lan0']['my_ip'] = self.drive_data['lan110'][1]
            ecvc_json_data['dhcpFailover']['lan0']['peer_ip'] = self.drive_data['lan110'][0]
            appliancePostBySp(RestURL.DEPLOYMENT, ecvc_json_data, self.sps[2])

            #self.verifyFailoverStateNormal()
            self.verifyBothAppliancesNormal()
            self.verifyDhcpServerProcessIsNormal(sps=[self.sps[0], self.sps[2]],
                                                 sessions=[self.spsessions[0], self.spsessions[1]],
                                                 intf=self.drive_data['dhcp_server_inf'][1])

            self.configureDhcpServerOnLan(nepk=self.ecva_ne, interface='lan0', lan_ip=self.drive_data['lan110'][0].split("/")[0], enable=False)
            self.configureDhcpServerOnLan(nepk=self.ecvc_ne, interface='lan0', lan_ip=self.drive_data['lan110'][1].split("/")[0], enable=False)

            self.step.genInfo("==================== My IP and Peer IP in same non-default vrf ===============")
            self.red_seg_id = self.get_segment_id(segment="Red")
            self.green_seg_id = self.get_segment_id(segment="Green")
            self.Update_vrf_deployment(self.sps[0], "lan0", self.red_seg_id)
            self.Update_vrf_deployment(self.sps[2], "lan0", self.red_seg_id)
            self.step.genInfo(
                "*********************************************************************************************************")
            self.step.genInfo(
                "Configure DHCP Server and Failover on untagged interface %s and configure my_ip of the untagged interface" %
                self.lanInterfaceName[0])
            self.step.genInfo(
                "**********************************************************************************************************")

            self.configureDhcpServerOnLan(nepk=self.ecva_ne, interface='lan0', lan_ip=self.alanIp)
            self.configureDhcpServerOnLan(nepk=self.ecvc_ne, interface='lan0', lan_ip=self.clanIp)

            self.configureDhcpFailoverOnLan(nepk=self.ecva_ne, interface=self.lanInterfaceName[0], my_ip=self.my_ip,
                                            peer_ip=self.peer_ip, role='primary', enable=True, mclt=self.mclt,
                                            lan_ip=self.alanIp, ip_pool_range=self.ip_pool_range,
                                            options=self.dhcp_options)
            self.configureDhcpFailoverOnLan(nepk=self.ecvc_ne, interface=self.lanInterfaceName[0], my_ip=self.peer_ip,
                                            peer_ip=self.my_ip, role='secondary', enable=True, mclt=self.mclt,
                                            lan_ip=self.clanIp, ip_pool_range=self.ip_pool_range,
                                            options=self.dhcp_options)
            self.verifyBothAppliancesNormal()
            # self.verifyFailoverStateNormal()

            self.verifyDhcpServerProcessIsNormal(sps=[self.sps[0], self.sps[2]],
                                                 sessions=[self.spsessions[0], self.spsessions[1]],
                                                 intf=self.drive_data['dhcp_server_inf'][0])

            self.step.genInfo(
                "*********************************************************************************************************")
            self.step.genInfo(
                "Configure DHCP Server and Failover on untagged interface %s and configure my_ip of the tagged interface %s" % (
                self.lanInterfaceName[0], self.drive_data['lanvlan'][0]))
            self.step.genInfo(
                "**********************************************************************************************************")

            self.step.genInfo("Change dhcp failover settings my ip to the tagged interface ip i.e vlan %s ip %s" % (
            self.drive_data['lanvlan'][0], self.drive_data['lan110'][0]))
            ecva_json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
            ecva_json_data['dhcpFailover']['lan0']['my_ip'] = self.drive_data['lan110'][0]
            ecva_json_data['dhcpFailover']['lan0']['peer_ip'] = self.drive_data['lan110'][1]
            appliancePostBySp(RestURL.DEPLOYMENT, ecva_json_data, self.sps[0])

            ecvc_json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
            ecvc_json_data['dhcpFailover']['lan0']['my_ip'] = self.drive_data['lan110'][1]
            ecvc_json_data['dhcpFailover']['lan0']['peer_ip'] = self.drive_data['lan110'][0]
            appliancePostBySp(RestURL.DEPLOYMENT, ecvc_json_data, self.sps[2])

            self.verifyBothAppliancesNormal()
            # self.verifyFailoverStateNormal()
            self.verifyDhcpServerProcessIsNormal(sps=[self.sps[0], self.sps[2]],
                                                 sessions=[self.spsessions[0], self.spsessions[1]],
                                                 intf=self.drive_data['dhcp_server_inf'][0])

            self.configureDhcpServerOnLan(nepk=self.ecva_ne, interface='lan0', lan_ip=self.alanIp, enable=False)
            self.configureDhcpServerOnLan(nepk=self.ecvc_ne, interface='lan0', lan_ip=self.clanIp, enable=False)
            self.step.genInfo(
                "*********************************************************************************************************")
            self.step.genInfo(
                "Configure DHCP Server and Failover on tagged interface %s and configure my_ip of the untagged interface" %
                self.lanInterfaceName[0])
            self.step.genInfo(
                "**********************************************************************************************************")

            self.configureDhcpServerOnLan(nepk=self.ecva_ne, interface='lan0',
                                          lan_ip=self.drive_data['lan110'][0].split("/")[0],
                                          gw=[self.drive_data['lan110'][0]])
            self.configureDhcpServerOnLan(nepk=self.ecvc_ne, interface='lan0',
                                          lan_ip=self.drive_data['lan110'][1].split("/")[0],
                                          gw=[self.drive_data['lan110'][0]])
            self.configureDhcpFailoverOnLan(nepk=self.ecva_ne, interface='lan0', my_ip=self.my_ip,
                                            peer_ip=self.peer_ip, role='primary', enable=True,
                                            mclt=self.mclt, lan_ip=self.drive_data['lan110'][0].split("/")[0],
                                            ip_pool_range=self.ip_pool_range, options=self.dhcp_options)
            self.configureDhcpFailoverOnLan(nepk=self.ecvc_ne, interface='lan0', my_ip=self.peer_ip,
                                            peer_ip=self.my_ip, role='secondary', enable=True,
                                            mclt=self.mclt, lan_ip=self.drive_data['lan110'][1].split("/")[0],
                                            ip_pool_range=self.ip_pool_range, options=self.dhcp_options)

            self.verifyBothAppliancesNormal()
            # self.verifyFailoverStateNormal()
            self.verifyDhcpServerProcessIsNormal(sps=[self.sps[0], self.sps[2]],
                                                 sessions=[self.spsessions[0], self.spsessions[1]],
                                                 intf=self.drive_data['dhcp_server_inf'][1])

            self.step.genInfo(
                "*********************************************************************************************************")
            self.step.genInfo(
                "Configure DHCP Server and Failover on tagged interface %s and configure my_ip of the tagged interface" %
                self.lanInterfaceName[0])
            self.step.genInfo(
                "**********************************************************************************************************")
            self.step.genInfo("Change dhcp failover settings my ip to the untagged interface ip ")
            ecva_json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
            ecva_json_data['dhcpFailover']['lan0']['my_ip'] = self.drive_data['lan110'][0]
            ecva_json_data['dhcpFailover']['lan0']['peer_ip'] = self.drive_data['lan110'][1]
            appliancePostBySp(RestURL.DEPLOYMENT, ecva_json_data, self.sps[0])
            ecvc_json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
            ecvc_json_data['dhcpFailover']['lan0']['my_ip'] = self.drive_data['lan110'][1]
            ecvc_json_data['dhcpFailover']['lan0']['peer_ip'] = self.drive_data['lan110'][0]
            appliancePostBySp(RestURL.DEPLOYMENT, ecvc_json_data, self.sps[2])

            # self.verifyFailoverStateNormal()
            self.verifyBothAppliancesNormal()
            self.verifyDhcpServerProcessIsNormal(sps=[self.sps[0], self.sps[2]],
                                                 sessions=[self.spsessions[0], self.spsessions[1]],
                                                 intf=self.drive_data['dhcp_server_inf'][1])

            self.configureDhcpServerOnLan(nepk=self.ecva_ne, interface='lan0',
                                          lan_ip=self.drive_data['lan110'][0].split("/")[0], enable=False)
            self.configureDhcpServerOnLan(nepk=self.ecvc_ne, interface='lan0',
                                          lan_ip=self.drive_data['lan110'][1].split("/")[0], enable=False)

            self.step.genInfo("==================== My IP and Peer IP in different non-default vrf =================")

            self.Update_vrf_deployment(self.sps[2], "lan0", self.green_seg_id)
            self.step.genInfo(
                "*********************************************************************************************************")
            self.step.genInfo(
                "Configure DHCP Server and Failover on untagged interface %s and configure my_ip of the untagged interface" %
                self.lanInterfaceName[0])
            self.step.genInfo(
                "**********************************************************************************************************")

            self.configureDhcpServerOnLan(nepk=self.ecva_ne, interface='lan0', lan_ip=self.alanIp)
            self.configureDhcpServerOnLan(nepk=self.ecvc_ne, interface='lan0', lan_ip=self.clanIp)

            self.configureDhcpFailoverOnLan(nepk=self.ecva_ne, interface=self.lanInterfaceName[0], my_ip=self.my_ip,
                                            peer_ip=self.peer_ip, role='primary', enable=True, mclt=self.mclt,
                                            lan_ip=self.alanIp, ip_pool_range=self.ip_pool_range,
                                            options=self.dhcp_options)
            self.configureDhcpFailoverOnLan(nepk=self.ecvc_ne, interface=self.lanInterfaceName[0], my_ip=self.peer_ip,
                                            peer_ip=self.my_ip, role='secondary', enable=True, mclt=self.mclt,
                                            lan_ip=self.clanIp, ip_pool_range=self.ip_pool_range,
                                            options=self.dhcp_options)
            self.verifyBothAppliancesNormal()
            # self.verifyFailoverStateNormal()
            time.sleep(60)
            self.verifyDhcpServerProcessIsNormal(sps=[self.sps[0], self.sps[2]],
                                                 sessions=[self.spsessions[0], self.spsessions[1]],
                                                 intf=self.drive_data['dhcp_server_inf'][0])

            self.step.genInfo(
                "*********************************************************************************************************")
            self.step.genInfo(
                "Configure DHCP Server and Failover on untagged interface %s and configure my_ip of the tagged interface %s" % (
                    self.lanInterfaceName[0], self.drive_data['lanvlan'][0]))
            self.step.genInfo(
                "**********************************************************************************************************")

            self.step.genInfo("Change dhcp failover settings my ip to the tagged interface ip i.e vlan %s ip %s" % (
                self.drive_data['lanvlan'][0], self.drive_data['lan110'][0]))
            ecva_json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
            ecva_json_data['dhcpFailover']['lan0']['my_ip'] = self.drive_data['lan110'][0]
            ecva_json_data['dhcpFailover']['lan0']['peer_ip'] = self.drive_data['lan110'][1]
            appliancePostBySp(RestURL.DEPLOYMENT, ecva_json_data, self.sps[0])

            ecvc_json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
            ecvc_json_data['dhcpFailover']['lan0']['my_ip'] = self.drive_data['lan110'][1]
            ecvc_json_data['dhcpFailover']['lan0']['peer_ip'] = self.drive_data['lan110'][0]
            appliancePostBySp(RestURL.DEPLOYMENT, ecvc_json_data, self.sps[2])

            self.verifyBothAppliancesNormal()
            # self.verifyFailoverStateNormal()
            self.verifyDhcpServerProcessIsNormal(sps=[self.sps[0], self.sps[2]],
                                                 sessions=[self.spsessions[0], self.spsessions[1]],
                                                 intf=self.drive_data['dhcp_server_inf'][0])

            self.configureDhcpServerOnLan(nepk=self.ecva_ne, interface='lan0', lan_ip=self.alanIp, enable=False)
            self.configureDhcpServerOnLan(nepk=self.ecvc_ne, interface='lan0', lan_ip=self.clanIp, enable=False)
            self.step.genInfo(
                "*********************************************************************************************************")
            self.step.genInfo(
                "Configure DHCP Server and Failover on tagged interface %s and configure my_ip of the untagged interface" %
                self.lanInterfaceName[0])
            self.step.genInfo(
                "**********************************************************************************************************")

            self.configureDhcpServerOnLan(nepk=self.ecva_ne, interface='lan0',
                                          lan_ip=self.drive_data['lan110'][0].split("/")[0],
                                          gw=[self.drive_data['lan110'][0]])
            self.configureDhcpServerOnLan(nepk=self.ecvc_ne, interface='lan0',
                                          lan_ip=self.drive_data['lan110'][1].split("/")[0],
                                          gw=[self.drive_data['lan110'][0]])
            self.configureDhcpFailoverOnLan(nepk=self.ecva_ne, interface='lan0', my_ip=self.my_ip,
                                            peer_ip=self.peer_ip, role='primary', enable=True,
                                            mclt=self.mclt, lan_ip=self.drive_data['lan110'][0].split("/")[0],
                                            ip_pool_range=self.ip_pool_range, options=self.dhcp_options)
            self.configureDhcpFailoverOnLan(nepk=self.ecvc_ne, interface='lan0', my_ip=self.peer_ip,
                                            peer_ip=self.my_ip, role='secondary', enable=True,
                                            mclt=self.mclt, lan_ip=self.drive_data['lan110'][1].split("/")[0],
                                            ip_pool_range=self.ip_pool_range, options=self.dhcp_options)

            self.verifyBothAppliancesNormal()
            # self.verifyFailoverStateNormal()
            self.verifyDhcpServerProcessIsNormal(sps=[self.sps[0], self.sps[2]],
                                                 sessions=[self.spsessions[0], self.spsessions[1]],
                                                 intf=self.drive_data['dhcp_server_inf'][1])

            self.step.genInfo(
                "*********************************************************************************************************")
            self.step.genInfo(
                "Configure DHCP Server and Failover on tagged interface %s and configure my_ip of the tagged interface" %
                self.lanInterfaceName[0])
            self.step.genInfo(
                "**********************************************************************************************************")
            self.step.genInfo("Change dhcp failover settings my ip to the untagged interface ip ")
            ecva_json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
            ecva_json_data['dhcpFailover']['lan0']['my_ip'] = self.drive_data['lan110'][0]
            ecva_json_data['dhcpFailover']['lan0']['peer_ip'] = self.drive_data['lan110'][1]
            appliancePostBySp(RestURL.DEPLOYMENT, ecva_json_data, self.sps[0])
            ecvc_json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
            ecvc_json_data['dhcpFailover']['lan0']['my_ip'] = self.drive_data['lan110'][1]
            ecvc_json_data['dhcpFailover']['lan0']['peer_ip'] = self.drive_data['lan110'][0]
            appliancePostBySp(RestURL.DEPLOYMENT, ecvc_json_data, self.sps[2])

            # self.verifyFailoverStateNormal()
            self.verifyBothAppliancesNormal()
            self.verifyDhcpServerProcessIsNormal(sps=[self.sps[0], self.sps[2]],
                                                 sessions=[self.spsessions[0], self.spsessions[1]],
                                                 intf=self.drive_data['dhcp_server_inf'][1])

            self.configureDhcpServerOnLan(nepk=self.ecva_ne, interface='lan0',
                                          lan_ip=self.drive_data['lan110'][0].split("/")[0], enable=False)
            self.configureDhcpServerOnLan(nepk=self.ecvc_ne, interface='lan0',
                                          lan_ip=self.drive_data['lan110'][1].split("/")[0], enable=False)

            self.tearDown()
        except:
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




