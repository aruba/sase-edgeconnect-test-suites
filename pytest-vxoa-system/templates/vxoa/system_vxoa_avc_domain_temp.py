import lab_credentials
from testsuites.system.common.system_helpers import FlowsHelpers
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
import base64

class SystemVxoaAvcDomainTemp(FlowsHelpers, TestCase):
    """
    Steps of this template:
    1.Create a tunnel between the local and remote appliances
    2.Verify the tunnels are up
    3.Add a policy rule on both appliances, (eg:ACL policy set "Domain" with *microsoftonline.com and route policy)
    4.Use Application("dns") as match criteria to add route policy
    5.Set the route policy destination on local appliance and remote appliance
    6.Clear the local DNS cache on tgb
    7.Run tcpdump on client side TG (tcpdump -i eth1 port 53)
    8.Send openssl command to the internet
    9.Check the flow details
    10.Check /var/log/messages on appliance, verify there aren't any sysd errors.

    author: xkong
    """
    #Overload the 'init' method to initialize or change variable
    def init(self):
        pass

    #Overload the 'after' method for some special cases
    def after(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.tgs_info = createSpecificTgInfos(['tga', 'tgb'])
        self.tga = self.tgs_info[0] # Traffic Generator A
        self.tgb = self.tgs_info[1] # Traffic Generator B
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.wanemsession = createWanemCliSession()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tunnelName = []

        self.spa_wan0 = self.tb_para['SP1_APPIP']
        self.spb_wan0 = self.tb_para['SP2_APPIP']
        self.spa_wan1 = self.tb_para['SP3_APPIP']
        self.spb_wan1 = self.tb_para['SP4_APPIP']

        #Add ACL name
        self.acl_name = genRandomChar("alphabet", 8)
        self.tgb_eth1_ip = self.tb_para['TG2_DPIP']
        # Get TGb eth1 IP/Subnet
        self.tgb_src_ip= self.__generateTgbIp(self.tgb_eth1_ip)
        # Default traffic type:destination_tunnel
        self.traffic_to_type = self.drive_data['traffic_to_type'][0]
        # QOS
        self.traffic_class_number = '1'
        self.lan_dscp_configured = self.drive_data['lan_dscp_configured'][0]
        self.wan_dscp_configured = self.drive_data['lan_dscp_configured'][0]
        # Opt
        self.header_compression = 'No'
        self.payload_compression = 'No'
        self.tcp_accel = 'Yes'
        self.network_memory = 'Balanced'
        self.cifs_accele = "No"
        self.cifs_accele_configured = "No"
        self.tcp_accel_configured = 'No'
        self.domain = self.drive_data['domain'][0]
        # Server:login.microsoftonline.com:443
        self.server_name = self.drive_data['server'][0]
        self.port =  self.drive_data['server'][1]
        # Geo-Location
        self.geo_location = self.drive_data['geo_location'][0]
        
        self.sys_mode = getSystemMode(self.spsessions[0])
        # VLan config
        self.isVLan = False
        self.vlan_id = 10
        self.tgb_vlan_ip = self.tb_para['tgb-vlan-ip']
        if self.sys_mode == 'bridge':
            # self.spb_lan0_ip - Default ip route on tgb
            #self.spb_vlan_ip  - To test Vlan interface, need to change from default ip route to new default ip route on tgb
            self.vlan_id = 20
            self.spb_lan0_ip = self.tb_para['WANEM_DPIP2']
            self.spb_vlan_ip = self.tb_para['wanem1-vlan-ip']
            self.sp2_vlan_ip = self.tb_para['SP2_VLANIP']
        else:
            self.spb_lan0_ip = self.tb_para['vxb-lan0-ip']
            self.spb_vlan_ip = self.tb_para['vxb-lan0-vlan-ip']

        self.beyond816 = compareApplianceVersion(self.spsessions[0], "8.1.6")
        self.beyond817 = compareApplianceVersion(self.spsessions[0], "8.1.7")
        self.beyond8192 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0357')))
        self.beyond8193 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0358')))
        self.beyond9100 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0402')))
        self.beyond8360 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0379')))
        self.beyond9110 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0403')))
        self.beyond912 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0407')))
        self.beyond9114 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0406')))
        self.beyond942 = compareApplianceVersion(self.spsessions[0], "9.4.2")
        if self.beyond817:
            self.app_definition_name = "Office365Common"
        elif self.beyond816:
            self.app_definition_name = self.getAppDefinitionName()
        else:
            self.app_definition_name = "https"

        self.init()

    def systemVxoaAvcDomainTemp(self):
        if self.isVLan:
            if self.sys_mode == 'bridge':
                self.__configVlanForBridge()
            else:
                self.__configVlanForInlineRoute()
        self.tunnelName = self.createIPSecTunnels()
        if isinstance(self.tunnelName[0], str):
            assert_true(self.verifyTunnelUp(self.tunnelName[0]))
        else:
            assert_true(self.__verifyTunnelStatus())
        self.__addLanRoutes()
        self.__enableLocalSubnets()
        self.configACLPolicy()
        self.configQosPolicy()
        self.configRoutePolicy()
        self.configOptPolicy()
        #self.checkTcpdumpOnTG()
        self.verifyFlowsDetails()
        self.verifyFlowTable()
        self.after()
        self.__verifyLogNoErr()

    def __configVlanForInlineRoute(self):
        self.__configVlanInterfaceOnTgB()
        self.__configRouteOnTGB( self.vlan_id, self.spb_vlan_ip, self.spb_lan0_ip)
        self.__deleteVLanInterface()
        self.step.genStep('Add interface on appliance B')
        self.spsessions[1].execute(('system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan %s') % (self.spb_vlan_ip, self.vlan_id))
        self.spsessions[1].execute('system router rtr1 ip %s inbound-max-bw 0' % self.spb_vlan_ip)
        self.spsessions[1].execute('system router rtr1 ip %s outbound-max-bw 0' % self.spb_vlan_ip)
        self.spsessions[1].execute('system router rtr1 ip %s security-mode 0' % self.spb_vlan_ip)
        self.spsessions[1].execute('write memory')

    def __configVlanForBridge(self):
        self.__configVlanInterfaceOnTgB()
        self.__configRouteOnTGB(self.vlan_id, self.spb_vlan_ip, self.spb_lan0_ip)
        self.__deleteVLanInterface()
        self.step.genStep('Add interface on appliance B')
        self.spsessions[1].execute('interface bvi0.%s ip address %s /24 nexthop %s' % (self.vlan_id, self.sp2_vlan_ip, self.spb_vlan_ip))
        self.spsessions[1].execute('interface bvi0.%s outbound-max-bw 2000' % self.vlan_id)
        self.spsessions[1].execute('write memory')

        self.step.genStep('Add interface on eth2 of Wanem ')
        UpCmd = 'ifup eth2.%s' % self.vlan_id
        self.step.genInfo(UpCmd)
        self.wanemsession.execute(UpCmd)

    def __configRouteOnTGB(self,vlan_id, spb_vlan_ip, spb_ip):
        self.step.genStep('Delete the default route on eth1 of TGB')
        delRouteCmd = 'ip route del default via %s dev eth1' % spb_ip
        self.step.genInfo(delRouteCmd)
        self.tgb['tgsess'].execute(delRouteCmd)
        self.step.genStep('Add the default route on eth1.%s of TGB' % vlan_id)
        addRouteCmd = 'ip route add default via %s dev eth1.%s' % (spb_vlan_ip, vlan_id)
        self.step.genInfo(addRouteCmd)
        self.tgb['tgsess'].execute(addRouteCmd)

    def __configVlanInterfaceOnTgB(self):
        # Configure VLan in TGB
        self.step.genStep('Add interface on eth1 of TGB ')
        interfaceUpCmd = 'sudo modprobe 8021q'
        self.tgb['tgsess'].execute(interfaceUpCmd)
        interfaceUpCmd = 'sudo vconfig add eth1 %s' % (self.vlan_id)
        self.tgb['tgsess'].execute(interfaceUpCmd)
        interfaceUpCmd = 'ifconfig eth1.%s down' % self.vlan_id
        self.step.genInfo(interfaceUpCmd)
        self.tgb['tgsess'].execute(interfaceUpCmd)
        interfaceUpCmd = ('ifconfig eth1.%s ' + lab_credentials.get('ip_1140') + ' up') % self.vlan_id
        self.step.genInfo(interfaceUpCmd)
        self.tgb['tgsess'].execute(interfaceUpCmd)

    #Create IPSec Tunnel between SP1 and SP2
    def createIPSecTunnels(self):
        self.step.genStep("Delete original tunnels")
        resetTunnel(self.spsessions, self.sps)
        self.step.genStep('Use CLI to create a new ipsec tunnel between appliances.')
        #tunnel_names = ["a2b", "b2a"]
        tunnel_names = ["gms_%s_%s" % (self.sps[0]['name'].upper(), self.sps[1]['name'].upper()),
                        "gms_%s_%s" % (self.sps[1]['name'].upper(), self.sps[0]['name'].upper())]
        return tunnel_names

    def __verifyTunnelStatus(self):
        self.step.genStep('Verify that tunnel state changes to up')
        for sess in self.spsessions:
            for i in range(30):
                response = getTunnelInfo(sess)
                if response['Oper'] == 'Up - Active' or response['Oper'] == 'Up - Active - Idle':
                    return True
                self.step.genInfo('Wait for 10 seconds.')
                time.sleep(10)
            return False

    def configACLPolicy(self):
        pass

    def configQosPolicy(self):
        pass

    def configOptPolicy(self):
        pass

    def __addLanRoutes(self):
        #LAN routes provide next-hop addresses for traffic going to LAN-side networks that are not directly connected to an in-line (bridge mode) appliance.
        self.step.genStep('Add LAN route on appliance A')
        if self.beyond817:
            self.spsessions[0].execute(("subnet 0.0.0.0/0 nexthop %s dir from-wan") % self.tga['datapath_ip'].strip())
            self.spsessions[0].execute(("subnet 0.0.0.0/0 nexthop %s metric 51") % self.tga['datapath_ip'].strip())
        else:
            self.spsessions[0].execute(('ip datapath route 0.0.0.0 /0 %s metric 10') % (self.tga['datapath_ip'].strip()))
        time.sleep(3)

    def __enableLocalSubnets(self, status='enable'):
        for sess in self.spsessions:
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)
        self.step.genInfo("Sleep 10 seconds.")
        time.sleep(10)

    def configRoutePolicy(self):
        #Add route policy both appliance, so as that flow traffic can pass though tunnel.
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match acl %s' % self.acl_name)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def verifyFlowTable(self):
        # Generate SSL Traffic via openssl s_client on client tg
        # Get flows for specified columns, please see below col_name(col_num)
        # Application(3), IP1(9), Port1(10), IP2(16), Port2(17), Protocol(26), Outbound Tunnel(27),
        if self.traffic_to_type != 'destination_tunnel':
            self.step.genStep("Check the flow details on Appliance B")
            flow = self.getFlows([3,9,16,27],other_app='yes',ports=self.port)
            self.step.genInfo('Flow table: %s' % flow)
            actual_flow = flow[0][3]
            expect_flow = self.traffic_to_type
            self.step.genInfo("Actual appliance: %s. Expected appliance: %s" % (actual_flow, expect_flow))
            assert_true(expect_flow in actual_flow)
        else:
            self.step.genStep('Check the flow details on appliance A')
            flow = self.getFlows([3,9,16,27],other_app='no',ports=self.port)
            self.step.genInfo('Flow table: %s' % flow)
            actual_flow = flow[0][3]
            expect_flow = self.tunnelName[0]
            self.step.genInfo("Actual appliance: %s. Expected appliance: %s" % (actual_flow, expect_flow))
            assert_equal(actual_flow, expect_flow)

    def getFlows(self, columns=None, other_app='no', ports=[]):
        # Get flows for specified columns, please see below col_name(col_num)
        # Application(3), IP1(9), Port1(10), IP2(16), Port2(17), Protocol(26), Outbound Tunnel(27),
        if len(ports) == 0:
            flows = [x for x in applianceGet(RestURL.FLOWS, other_app)['flows'] if x[27] not in ['Error', 'None', ''] and x[3] not in "https"]
        else:
            if self.isVLan:
                flows = [x for x in applianceGet(RestURL.FLOWS, other_app)['flows'] if x[27] not in ['Error', 'None', ''] and (str(x[10]) in ports or str(x[17]) in ports and (str(x[9]) in self.tgb_vlan_ip))]
            else:
                flows = [x for x in applianceGet(RestURL.FLOWS, other_app)['flows'] if x[27] not in ['Error', 'None', ''] and (str(x[10]) in ports or str(x[17]) in ports and (str(x[9]) in self.tgb_eth1_ip))]
        if isinstance(columns, list):
            flows = selColumns(flows, columns)
        for i in range(len(flows)):
            flows[i] = [str(x) for x in flows[i]]
        return flows

    def verifyFlowsDetailsPolicySection(self, priority='10',other_app='no', policy='Route'):
        self.__clearFlows()
        #just checked for A  on priouse scripts, now changed to check for B.
        app='B'
        other_app = 'yes'
        self.step.genStep('Verify Flow details[port: %s]: %s policy: map1 and priority:%s on Appliance %s' % (self.port,policy,priority, app))
        json_data = {}
        for i in range(10):
            self.step.genStep('Loop [%s]----Verify flow details.' % (i))
            self.sendOpensslCommand()
            json_data = self.getFlowDetails(other_app)
            if json_data != {}:
                if 'Optimization' == policy:
                    if "Optimization" in list(json_data['General'].keys()):
                        json_data = json_data['General']['Optimization']
                    if "Optimization" in list(json_data.keys()):
                        json_data = json_data['Optimization']['Optimization']
                else:
                    json_data = json_data['General'][policy]
                self.step.genInfo(json_data)
                pri_key = "Priority in Map" if "Priority in Map" in json_data else "Priority in Map (ACL)"
                json_data[pri_key] = re.sub(r'\s.*\)', '', json_data[pri_key])
                self.step.genInfo('Actual map:%s ,priotity:%s'%(json_data['Map Name'],json_data[pri_key]))
                self.step.genInfo('Expected map:map1 ,priotity:%s' % priority)
                if json_data['Map Name'] == 'map1' and json_data[pri_key] == priority:
                    if policy=='QoS':
                        self.__verifyQosInFlowDetails(json_data)
                    if policy == 'Optimization':
                        self.__verifyOptInFlowDetails(json_data)
                    return True
            self.step.genInfo('Wait for 5 seconds.')
            time.sleep(5)
        return False

    def getFlowDetails(self, other_app):
        if self.port == '53':
            json_data = self.getFlowDetailRest(col=17, val=self.port, other_app=other_app)
        else:
            if self.beyond8192:
                json_data = self.getFlowDetailRest(col=45, val=self.server_name, other_app=other_app)
            else:
                json_data = self.getFlowDetailRest(col=-1, val=self.server_name, other_app=other_app)
        return json_data

    def __verifyOptInFlowDetails(self, json_data):
        sp_version = getApplianceVersion(self.spsessions[1], "first_3d_int")
        self.step.genInfo('Get spa version: %s' % sp_version)

        if sp_version > 814 or sp_version == 0:
            self.step.genStep('Verify the domain traffic Header Compression[%s] in the flow details' % self.header_compression)
            self.step.genInfo("Actual Header Compression: %s. Expected Header Compression: %s" % (json_data['Header Compression'], self.header_compression))
            assert_equal(json_data['Header Compression'], self.header_compression)

        self.step.genStep('Verify the domain traffic Payload Compression[%s] in the flow details' % self.payload_compression)
        self.step.genInfo("Actual Payload Compression: %s. Expected Payload Compression: %s" % (json_data['Payload Compression'], self.payload_compression))
        assert_equal(json_data['Payload Compression'], self.payload_compression)

        self.step.genStep('Verify the domain traffic TCP Accel configured[%s] in the flow details' % self.tcp_accel_configured)
        self.step.genInfo("Actual TCP Accel configured: %s. Expected TCP Accel configured: %s" % (json_data['TCP Acceleration Configured'], self.tcp_accel_configured))
        assert_equal(json_data['TCP Acceleration Configured'], self.tcp_accel_configured)

        self.step.genStep('Verify the domain traffic TCP Accel[%s] in the flow details' % self.tcp_accel)
        self.step.genInfo("Actual TCP Accel: %s. Expected TCP Accel: %s" % (json_data['TCP Acceleration Status'], self.tcp_accel))
        assert_equal(json_data['TCP Acceleration Status'], self.tcp_accel)

        self.step.genStep('Verify the domain traffic Network Memory[%s] in the flow details' % self.network_memory)
        self.step.genInfo("Actual Network Memory: %s. Expected Network Memory: %s" % (json_data['Network Memory'], self.network_memory))
        assert_equal(json_data['Network Memory'], self.network_memory)

        #self.step.genStep('Verify the domain traffic CIFS Acceleration Status[%s] in the flow details' % self.cifs_accele)
        #self.step.genInfo("Actual CIFS Acceleration Status: %s. Expected CIFS Acceleration Status: %s" % (json_data['CIFS Acceleration Status'], self.cifs_accele))
        #assert_equal(json_data['CIFS Acceleration Status'], self.cifs_accele)


    def __verifyQosInFlowDetails(self, json_data):
        sp_version = getApplianceVersion(self.spsessions[1], "first_3d_int")
        self.step.genInfo('Get spa version: %s' % sp_version)
        if sp_version > 814 or sp_version == 0:
            traffic_class = json_data['Traffic Class Configured']
        else:
            traffic_class = json_data['Traffic Class']
        self.step.genStep('Verify the flows details that QoS shows the correct traffic class number:%s' % self.traffic_class_number)
        self.step.genInfo("Actual traffic class number: %s. Expected traffic class number: %s" % (traffic_class, self.traffic_class_number))
        assert_equal(traffic_class, self.traffic_class_number)

        self.step.genStep('Verify the flows details that QoS shows the correct LAN DSCP Configured:%s' % self.lan_dscp_configured)
        self.step.genInfo("Actual LAN DSCP Configured: %s Expected LAN DSCP Configured: %s" % (json_data['LAN DSCP Configured'], self.lan_dscp_configured))
        assert_equal(json_data['LAN DSCP Configured'], self.lan_dscp_configured)

        self.step.genStep('Verify the flows details that QoS shows the correct WAN DSCP Configured:%s' % self.wan_dscp_configured)
        self.step.genInfo("Actual WAN DSCP Configured: %s Expected WAN DSCP Configured: %s" % (json_data['WAN DSCP Configured'], self.wan_dscp_configured))
        assert_equal(json_data['WAN DSCP Configured'], self.wan_dscp_configured)

    def sendOpensslCommand(self):
        self.step.genInfo('Clear the local DNS cache on tgb')
        self.tgb['tgsess'].execute('/etc/init.d/nscd restart')
        self.step.genInfo("Using command:openssl s_client -connect %s:%s " % (self.server_name, self.port))
        self.tgb['tgsess'].execute("openssl s_client -connect %s:%s > /tmp/openssl_output.txt &" % (self.server_name, self.port))
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)
        self.step.genInfo("%s" % self.tgb['tgsess'].execute("cat /tmp/openssl_output.txt"))

    def __verifyLogNoErr(self):
        self.step.genStep("Check /var/log/messages on appliance, verify there aren't any sysd & tunneld errors.")
        response = self.spsessions[0].execute("show log matching 'sysd.ERR'").splitlines()
        response = [x for x in response if "show log matching" not in x and x != '']
        assert_false(response)

    def __generateTgbIp(self,ip_sp):
        return '.'.join(re.split(r'\.',ip_sp)[0:3]) + ".0"

    def deleteAllACLPolicies(self):
        for i,spsession in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            self.step.genStep('Delete ACL policy on appliance %s' % app)
            response = spsession.execute("show access-list")
            acl = re.findall(r'ACL (.*) configuration', response)
            list(map(lambda x: spsession.execute("no access-list %s" % x), acl))

    def verifyFlowsDetails(self):
        if self.traffic_to_type != 'destination_tunnel':
            #Check appliance B
            assert_true(self.verifyFlowsDetailsPolicySection(priority='default',other_app='yes'))
        else:
            assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='no'))

    def abortOpensslFlows(self):
        self.step.genStep('Abort send traffics by command: killall openssl')
        self.tgb['tgsess'].execute('killall openssl')
        self.tga['tgsess'].execute('killall openssl')

    def restoreDnsServerName(self):
        #sed -i 's/<redacted-ip>/<redacted-ip>/g' /etc/resolv.conf
        pass

    def checkTcpdumpOnTG(self,isResultNull=False):
        # Clear the local DNS cache on tgb
        # Verify eth1 side and (DNS)port 53
        # Run tcpdump on client side TG
        self.step.genStep('Run tcpdump on local side TG.')
        hup_file = "/tmp/tcpdumpTemp.log"
        self.tgb['tgsess'].execute("rm -f %s" % hup_file)
        cliCmd = "nohup tcpdump -i eth1 port 53 > %s &" % (hup_file)
        self.step.genInfo("run %s" % cliCmd)
        self.tgb['tgsess'].execute(cliCmd)

        self.step.genStep('Clear the local DNS cache on tgb')
        self.tgb['tgsess'].execute('/etc/init.d/nscd restart')
        # Send traffic with openssl
        self.step.genStep('Send traffic for 30 seconds and stop it.')
        self.tgb['tgsess'].execute("openssl s_client -connect %s:%s > /dev/null &" % (self.server_name, self.port))
        time.sleep(30)
        self.abortOpensslFlows()

        # Terminate tcpdump and analyze the logs
        self.step.genStep('Terminate tcpdump.')
        self.tgb['tgsess'].execute("killall -2 tcpdump")
        time.sleep(2)
        tcpDump = self.tgb['tgsess'].execute('cat %s' % hup_file)
        self.step.genInfo(tcpDump)
        self.step.genInfo('Tgb eth1 ip: %s and domain server:%s' % (self.tgb_eth1_ip, self.server_name))
        if isResultNull:
            assert_false((self.tgb_eth1_ip in tcpDump) or (self.tgb['name'] in tcpDump))
            assert_false(self.server_name in tcpDump)
        else:
            assert_true((self.tgb_eth1_ip in tcpDump) or (self.tgb['name'] in tcpDump))
            assert_true(self.server_name in tcpDump)
        self.tgb['tgsess'].execute("rm -f %s" % hup_file)

    def splitOptons(self, opton_list):
        tempList = []
        for optionStr in opton_list:
            if optionStr.find('-') > 0:
                optons = optionStr.split('-')
                startOption = int(optons[0])
                endOption = int(optons[1])
                for i in range(startOption, endOption+1):
                    tempList.append(i)
            else:
                tempList.append(optionStr)
        return tempList

    def __clearFlows(self):
        for i,sess in enumerate(self.spsessions):
            sess.execute('active-flows reset-all')
        time.sleep(3)

    def __restoreVlanConfig(self):
        # Configure VLan in TGB
        self.step.genStep('Delete interface on eth1 of TGB ')
        interfaceUpCmd = 'ifdown eth1.%s' % self.vlan_id
        self.step.genInfo(interfaceUpCmd)
        self.tgb['tgsess'].execute(interfaceUpCmd)

        self.step.genStep('Delete the default route on eth1.%s of TGB' % self.vlan_id)
        delRouteCmd = 'ip route del default via %s dev eth1.%s' % (self.spb_vlan_ip, self.vlan_id)
        self.step.genInfo(delRouteCmd)
        self.tgb['tgsess'].execute(delRouteCmd)

        self.step.genStep('Add the default route on eth1 of TGB')
        addRouteCmd = 'ip route add default via %s dev eth1' % (self.spb_lan0_ip)
        self.step.genInfo(addRouteCmd)
        self.tgb['tgsess'].execute(addRouteCmd)

        if self.sys_mode == 'bridge':
            self.step.genStep('Delete interface on eth2 of Wanem')
            DownCmd = 'ifdown eth2.%s' % self.vlan_id
            self.step.genInfo(DownCmd)
            self.wanemsession.execute(DownCmd)

    def __deleteVLanInterface(self):
        self.step.genStep('Delete interface on appliance B')
        if self.sys_mode == 'bridge':
            self.spsessions[1].execute('no interface bvi0.%s' % self.vlan_id)
            self.spsessions[1].execute('write memory')
        else:
            self.spsessions[1].execute('no system router rtr1')
            self.spsessions[1].execute('system router rtr1 create interface lan0 lan')
            self.spsessions[1].execute(('system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan 0') % self.spb_lan0_ip)
            self.spsessions[1].execute('system router rtr1 ip %s inbound-max-bw 0' % self.spb_lan0_ip)
            self.spsessions[1].execute('system router rtr1 ip %s outbound-max-bw 0' % self.spb_lan0_ip)
            self.spsessions[1].execute('system router rtr1 ip %s security-mode 0' % self.spb_lan0_ip)
            self.spsessions[1].execute('system router rtr1 ip %s label 4' % self.spb_lan0_ip)
            self.spsessions[1].execute('write memory')
        time.sleep(3)

    def getAppDefinitionName(self, app_dns="login.microsoftonline.com"):
        self.step.genStep('Get Application name...')
        application = None
        response = applianceGet(RestURL.DNS_CLASSIFICATION)
        #{"domain":"*.login.microsoftonline.com","name":"Office365","priority":75}
        for line in response:
            if app_dns in line['domain']:
                application = line['name']
                self.step.genInfo('Application name is %s' % application)
                break
        return application

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.abortOpensslFlows()
            self.step.genStep('Delete route policy on both appliance')
            deleteRoutePolicies(self.spsessions[0])
            deleteRoutePolicies(self.spsessions[1])
            deleteQoSPolicies(self.spsessions[0])
            deleteQoSPolicies(self.spsessions[1])
            deleteOptPolicies(self.spsessions[0])
            deleteOptPolicies(self.spsessions[1])
            self.deleteAllACLPolicies()
            self.step.genStep('Delete LAN route on appliance A')
            if self.beyond817:
                self.spsessions[0].execute(('no subnet 0.0.0.0/0 nexthop %s') % self.tga['datapath_ip'].strip())
            else:
                self.spsessions[0].execute(('no ip datapath route 0.0.0.0 /0 %s') % (self.tga['datapath_ip'].strip()))
            # self.__enableLocalSubnets('disable')
            resetTunnel(self.spsessions, self.sps)
            self.restoreDnsServerName()
            if self.isVLan:
                self.__restoreVlanConfig()
                self.__deleteVLanInterface()
            closeWanemCliSession(self.wanemsession)
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
