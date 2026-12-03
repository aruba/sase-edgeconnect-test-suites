from testsuites.system.common.system_helpers import FlowsHelpers, DhcpHelpers
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
import lab_credentials
import base64
import socket

class SystemVxoaAvcAppDefinitionTemp(FlowsHelpers,DhcpHelpers, unittest.TestCase):
    """
    Steps of this template:
    1. Create the new Application Definitions with type IP Protocol/UDP Port/TCP Port/Domain Name/Address Map on GMS
    2. Verify that the new Application Definition is added successfully on GMS
    3. Verify that the new Application Definition is reflected on the appliance
    4. Send the traffic for the new app definition
    5. Verify that the flow is displaying the application
    6. Change the name for exiting Application Definitions and make sure it is updated everywhere. Verify this by sending the traffic
    7. Disable the app definition
    8. Send the traffic for the disabled app and see if it gets classified.
    9. Delete the user defined IP protocol application and make sure that the list is updated

    author: jli
    """
    #Overload the 'init' method to initialize or change variable
    def init(self):
        self.protocol_name = None
        self.protocol_desc = None
        self.protocol = None
        self.app_definition_type = None
        self.domain = None
        self.domain_name = None
        self.domain_desc = None
        self.ip_start = None
        self.ip_end = None
        self.address_map_name = None
        self.address_map_desc = None
        self.country = None
        self.country_code = None
        self.org = None

    #Overload the 'after' method for some special cases
    def after(self):
        pass

    def before(self):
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
        self.acl_name = genRandomChar("alphabet", 8)
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        self.restoreInterfaces(self.spsessions, self.sps)

        self.dns_name = self.drive_data['dns_name'][0]
        # Due to ping www.towords.com response 0 package, need to use other method to get ip of domain
        # self.dns_name_ip = self.getIPbyDomainName(sess=self.tgb['tgsess'], domain_name=self.dns_name)
        self.dns_name_ip = self.get_ip_list(domain=self.dns_name)
        self.step.genInfo("dns name ip: %s" % self.dns_name_ip)
        self.port = None
        self.udp_or_tcp = None
        self.iptoint = lambda x: sum([256 ** j * int(i) for j, i in enumerate(x.split('.')[::-1])])

        self.onlyTestTraffic = False
        self.policy = None
        self.onlyUpgrade = False
        self.beyond817 = compareApplianceVersion(self.spsessions[0], "8.1.7")
        self.beyond90 = compareApplianceVersion(self.spsessions[0], "9.0")
        self.beyond950 = compareApplianceVersion(self.spsessions[0], "9.5.0")

        self.tga['tgsess'].execute('ifdown eth0;ifup eth0')
        self.tgb['tgsess'].execute('ifdown eth1;ifup eth1')
        self.preshared_key = lab_credentials.get('ipsec_psk')
        self.init()

    def systemVxoaAvcAppDefinitionTemp(self):
        self.__enableLocalSubnets()
        self.tunnelName = self.createIPSecTunnels()
        self.before()
        if self.onlyTestTraffic:
            self.sendTaffic()
        elif self.onlyUpgrade:
            self.upgradeToFinalVersion()
        else:
            self.createAppDefinition()
            self.verifyAppDefinitionOnGMS()
            self.verifyAppDefinitionOnAppliance()
            self.sendTaffic()
            self.changeAppDefinition()
            self.sendTaffic()
            self.disableAppDefinition()
            if self.app_definition_type != "Address Map":
                self.step.genInfo("App definition type is address")
                self.sendTaffic()

    def get_ip_list(self, domain):
        output = self.tga['tgsess'].execute('dig %s' % domain)
        ip_list = re.findall(r'[0-9]+(?:\.[0-9]+){3}', output)
        if not ip_list:
            assert_true(ip_list, "Domain not resolved. Pls check internet reachability from TGA")
        return ip_list[0]
        # ip_list = []
        # try:
        #     addrs = socket.getaddrinfo(domain, None)
        #     for item in addrs:
        #         if item[4][0] not in ip_list:
        #             ip_list.append(item[4][0])
        # except Exception as e:
        #     # print(str(e))
        #     pass
        # return ip_list[0]


    def getIPbyDomainName(self, sess, domain_name=""):
        ipPattern = re.compile('\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}')
        if re.match(ipPattern, domain_name):
            return domain_name
        else:
            output = sess.execute("ping %s -c 3" % domain_name)
            ret = re.findall(ipPattern, output)
            if len(ret) > 0:
                return ret[0]
            else:
                return domain_name

    def upgradeToFinalVersion(self):
        pass

    def createAppDefinition(self):
        if self.app_definition_type == "IP Protocol" or self.app_definition_type == "UDP Port" or self.app_definition_type == "TCP Port":
            self.createPortProtocol()
        elif self.app_definition_type == "Domain Name":
            self.createDomainName()
        else:
            self.createAddressMap()

    def createPortProtocol(self):
        self.step.genStep("Add the new application definition with type IP Protocol/UDP Port/TCP Port.")
        port_protocol_data = {
            "port": self.port,
            "protocol": self.protocol,
            "name": self.protocol_name,
            "description": self.protocol_desc,
            "priority": 50,
            "disabled": False
        }
        postGmsRestSession(GmsRestURL.APP_DEFINITION_PORT_PROTOCOL_CONFIG % (self.port, self.protocol), port_protocol_data)

    def createDomainName(self):
        self.step.genStep("Add the new application definition with type Domain Name.")
        domain_name_data = {
            "domain": self.domain,
            "name": self.domain_name,
            "description": self.domain_desc,
            "priority": 75,
            "disabled": False
        }
        postGmsRestSession(GmsRestURL.APP_DEFINITION_DOMAIN_NAME_POST % self.domain, domain_name_data)

    def createAddressMap(self):
        self.step.genStep("Add the new application definition with type Address Map.")
        ipIntelligenceConfig = {
            "ip_start": self.iptoint(self.ip_start),
            "ip_end": self.iptoint(self.ip_end),
            "name": self.address_map_name,
            "description": self.address_map_desc,
            "priority": 25,
            "country": self.country,
            "country_code": self.country_code,
            "org": self.org
        }

        postGmsRestSession(GmsRestURL.APP_DEFINITION_ADDRESS_MAP_POST % (self.iptoint(self.ip_start), self.iptoint(self.ip_end)), ipIntelligenceConfig)

    def verifyAppDefinitionOnGMS(self):
        if self.app_definition_type == "IP Protocol" or self.app_definition_type == "UDP Port" or self.app_definition_type == "TCP Port":
            self.verifyPortProtocolOnGMS()
        elif self.app_definition_type == "Domain Name":
            self.verifyDomainNameOnGMS()
        else:
            self.verifyAddressMapOnGMS()

    def verifyPortProtocolOnGMS(self):
        self.step.genStep("The new/updated application definition with type IP Protocol/UDP Port/TCP Port is added/updated successfully on GMS.")
        resourceKey = "?resourceKey=userDefined"
        portProtocolConfig = getGmsRestSession(GmsRestURL.APP_DEFINITION_PORT_PROTOCOL_GET%resourceKey)
        self.step.genInfo("portProtocolConfig: %s" % portProtocolConfig)

        if portProtocolConfig[str(self.port)][0]['disabled']:
            if self.beyond817:
                if self.protocol == 6:
                    self.protocol_name = "tcp:%s" % self.port
                if self.protocol == 17:
                    self.protocol_name = "udp:%s" % self.port
            else:
                self.protocol_name = "unknown"

        if self.app_definition_type == "IP Protocol":
            assert_equal(portProtocolConfig[str(self.port)][0]['protocol'], self.protocol)
        else:
            assert_equal(portProtocolConfig[str(self.port)][0]['port'], str(self.port))
        time.sleep(5)

    def verifyDomainNameOnGMS(self):
        self.step.genStep("The new/updated application definition with type Domain Name is added/updated successfully on GMS.")
        resourceKey = "?resourceKey=userDefined"
        domainnameConfig = getGmsRestSession(GmsRestURL.APP_DEFINITION_DOMAIN_NAME_GET%resourceKey)
        self.step.genInfo("domainnameConfig: %s" % domainnameConfig)
        flag = 0
        for i in range(len(domainnameConfig)):
            if domainnameConfig[i]['domain'] != self.domain:
                self.step.genInfo("domainnameConfig: %s, domain: %s" % (domainnameConfig, self.domain))
                continue
            else:
                self.step.genInfo("domainnameConfig: %s, domain: %s" % (domainnameConfig, self.domain))
                flag = 1
                if domainnameConfig[i]['disabled']:
                    self.domain_name = "https"
                break
        assert_true(flag == 1)
        time.sleep(5)

    def verifyAddressMapOnGMS(self):
        self.step.genStep("The new/updated application definition with type Adress Map is added/updated successfully on GMS.")
        resourceKey = "?resourceKey=userDefined"
        addressmapConfig = getGmsRestSession(GmsRestURL.APP_DEFINITION_ADDRESS_MAP_GET%resourceKey)
        self.step.genInfo("addressmapConfig: %s" % addressmapConfig)

        assert_equal(addressmapConfig[str(self.iptoint(self.ip_start))]['name'], self.address_map_name)
        time.sleep(5)


    def verifyAppDefinitionOnAppliance(self):
        if self.app_definition_type == "IP Protocol" or self.app_definition_type == "UDP Port" or self.app_definition_type == "TCP Port":
            self.verifyPortProtocolOnAppliance()
        elif self.app_definition_type == "Domain Name":
            self.verifyDomainNameOnAppliance()
        elif self.app_definition_type == "Address Map":
            time.sleep(30)
        else:
            self.verifyDPIOnAppliance()

    def verifyPortProtocolOnAppliance(self, loops=100):
        self.step.genStep("The new/updated application definition with type IP Protocol is reflected on the appliance.")
        if self.beyond817:
            self.step.genInfo(
                "Check whether this new app definition is in /var/opt/tms/portProtocolClassification/portProtocolClassificationPortRange")
        else:
            self.step.genInfo(
                "Check whether this new app definition is in /var/opt/tms/portProtocolClassification/portProtocolClassification")

        applianceCliToShell(self.spsessions[0])

        foundflag = 0
        for i in range(loops):
            if self.beyond817:
                cmd_cd = "grep '%s' /var/opt/tms/portProtocolClassification/portProtocolClassificationPortRange" % self.protocol_desc
            else:
                cmd_cd = "grep '%s' /var/opt/tms/portProtocolClassification/portProtocolClassification" % self.protocol_desc
            response = self.spsessions[0].execute(cmd_cd)
            lines = response.split("\r\n")
            lines_count = len(lines)

            for j in range(lines_count):
                # 0|200|test|50||test Protocol
                # 1015|17|test|50||test UDP Port
                row = lines[j].strip().split("|")
                if row[0] == str(self.port) and row[1] == str(self.protocol) and row[2] == self.protocol_name and row[5] == self.protocol_desc:
                    if self.app_definition_type == "IP Protocol":
                        self.step.genStep("The new/updated app definition is %s %s." % (self.protocol, self.app_definition_type))
                    else:
                        self.step.genStep("The new/updated app definition is %s %s." % (self.port, self.app_definition_type))
                    foundflag = 1
                    break
                else:
                    time.sleep(5)

            if foundflag == 1:
                break
            time.sleep(2)
        if foundflag == 0:
            assert_true(False, "Don't find the new/updated app definition.")

        applianceShellToCli(self.spsessions[0])

    def verifyDomainNameOnAppliance(self):
        #No cli command to check it on appliance.
        applianceCliToShell(self.spsessions[0])
        flag = 0
        for i in range(200):
            self.step.genInfo("---------Loop %s" % i)
            self.step.genInfo("Find Domain %s|%s" % (self.domain, self.domain_name))
            cmd_cd = "grep '%s|%s' /var/opt/tms/dnsClassification/dnsClassification" % (self.domain, self.domain_name)
            response = self.spsessions[0].execute(cmd_cd)
            if response.strip() == "":
                if self.domain_name == 'https':
                    self.step.genInfo('Disabled Domain disappeared.')
                    flag = 1
                    break
                else:
                    self.step.genInfo('Domain was not found, wait for 5 seconds.')
                    time.sleep(5)
                    continue
            else:
                if self.domain_name == 'https':
                    self.step.genInfo('Disable domain not disappeared.')
                    time.sleep(5)
                    continue
                else:
                    flag = 1
                    break
        applianceShellToCli(self.spsessions[0])
        assert_true(flag == 1)


    def verifyDPIOnAppliance(self):
        pass

    def __enableLocalSubnets(self, status='enable'):
        for sess in self.spsessions:
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)
        self.step.genInfo("Sleep 10 seconds.")
        time.sleep(10)

    def createIPSecTunnels(self):
        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions)
        self.step.genStep('Use CLI to create a new ipsec tunnel between appliances.')
        tunnel_names = []
        for i,sess in enumerate(self.spsessions):
            hostname = re.findall(r'Hostname: (\S*)', sess.execute("show hosts"))[0]
            local_ip = self.tga['app_ip'].strip() if i == 0 else self.tgb['app_ip'].strip()
            remote_ip = self.tgb['app_ip'].strip() if i == 0 else self.tga['app_ip'].strip()
            # name = "%s_%s_to_%s" % (hostname, local_ip, remote_ip)
            # (.) not allowed in tunnel name when create tunnel
            name = "%s" % hostname
            tunnel_names.append(name)
            sess.execute("interface tunnel %s create %s %s 32 auto gre" % (name, local_ip, remote_ip))
            sess.execute("interface tunnel %s admin up" % name)
            sess.execute("interface tunnel %s ipsec enable preshared-key %s" % (name, self.preshared_key ))
            sess.execute("wr m")
        return tunnel_names

    def __verifyTunnelStatus(self):
        self.step.genStep('Verify that tunnel state changes to up')
        for sess in self.spsessions:
            for i in range(60):
                response = getTunnelInfo(sess)
                if response['Oper'] == 'Up - Active' or response['Oper'] == 'Up - Active - Idle':
                    return True
                self.step.genInfo('Wait for 10 seconds.')
                time.sleep(10)
            return False

    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match matchstr either_dns:%s' % self.domain)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
            sess.execute('route-map map1 20 match matchstr application:dns')
            sess.execute('route-map map1 20 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def setBoostBandwidth(self, bw, switch='enable'):
        self.step.genStep('Set boost bandwidth to %s kbps' % bw)
        for sess in self.spsessions:
            sess.execute('system eclicense boost bandwidth %s' % bw)
            sess.execute('system eclicense boost %s' % switch)
        self.step.genStep("Wait for 10 secs.")
        time.sleep(10)

    def configACLPolicy(self):
        pass

    def configQosPolicy(self):
        pass

    def configOptPolicy(self):
        pass

    def deleteAllACLPolicies(self):
        for i,spsession in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            self.step.genStep('Delete ACL policy on appliance %s' % app)
            response = spsession.execute("show access-list")
            acl = re.findall(r'ACL (.*) configuration', response)
            list(map(lambda x: spsession.execute("no access-list %s" % x), acl))

    def sendTaffic(self):
        if self.app_definition_type == "IP Protocol":
            self.sendTafficProtocol()
        elif self.app_definition_type == "UDP Port":
            self.sendTafficUDPPort()
        elif self.app_definition_type == "TCP Port":
            self.sendTafficTCPPort()
        elif self.app_definition_type == "Domain Name":
            self.sendTafficDomainName()
        elif self.app_definition_type == "Address Map":
            self.sendTafficAddressMap()
        else:
            self.sendTafficDPI()

    def sendTafficProtocol(self):
        pass

    def sendTafficUDPPort(self):
        abortSendTrafficsByIperf(self.tgb, self.tga)
        time.sleep(5)

        self.step.genStep('Send traffic...')
        self.__clearFlows()
        self.udp_or_tcp = "udp"
        self.sendTrafficsOnPortsByIperf(self.tgb, self.tga, [str(self.port)], protocol='udp', duration=60)

        self.__verifyFlowDetails()

    def sendTafficTCPPort(self):
        abortSendTrafficsByIperf(self.tgb, self.tga)
        time.sleep(3)

        self.step.genStep('Send traffic...')
        self.__clearFlows()
        self.udp_or_tcp = "tcp"
        self.sendTrafficsOnPortsByIperf(self.tgb, self.tga, [str(self.port)])

        self.__verifyFlowDetails()

    def sendTrafficsOnPortsByIperf(self, server_tg_infos, client_tg_infos, ports, protocol='tcp', bw='5M', duration=20):
        server_ip = server_tg_infos['datapath_ip']
        logging.info("server ip is %s" % server_ip)

        # Copy file trgen.py to all tgs.
        for tgi in [server_tg_infos, client_tg_infos]:
            tgi['tgsess'].execute("ls /usr/local/bin/trgen.py")
            if tgi['tgsess'].execute("echo $?") != "0":
                doScp(tgi['login'], tgi['password'], tgi['mgmt_addr'], '/usr/local/bin', ['api/common/trgen.py'])
                time.sleep(3)
                tgi['tgsess'].execute("chmod 755 /usr/local/bin/trgen.py")

        logging.info("trgen.py has been copied to traffic generators")
        if protocol == 'tcp':
            # server - start the iperf on server.
            for port in ports:
                fName = "nohup_%s.out" % port
                server_tg_infos['tgsess'].execute("cat /dev/null > %s" % fName)
                server_tg_infos['tgsess'].execute("nohup trgen.py -s --ports %s > %s &" % (port, fName))
            logging.info("iperf server side started")
            # Client - start the iperf on client.
            for port in ports:
                fName = "nohup_%s.out" % port
                client_tg_infos['tgsess'].execute("cat /dev/null > %s" % fName)
                client_tg_infos['tgsess'].execute(
                    "nohup trgen.py -c %s --ports %s -t %d > %s &" % (server_ip, port, duration, fName))
            logging.info("iperf client side started")
        else:
            # server - start the iperf on server in UDP mode.
            for port in ports:
                fName = "nohup_%s.out" % port
                server_tg_infos['tgsess'].execute("cat /dev/null > %s" % fName)
                server_tg_infos['tgsess'].execute("nohup trgen.py -s --ports %s > %s &" % (port, fName))
            logging.info("iperf server side started in udp mode.")
            # Client - start the iperf on client in UDP mode.
            for port in ports:
                fName = "nohup_%s.out" % port
                client_tg_infos['tgsess'].execute("cat /dev/null > %s" % fName)
                client_tg_infos['tgsess'].execute(
                    "nohup trgen.py -c %s -u -b %s --ports %s -t %d > %s &" % (server_ip, bw, port, duration, fName))
            logging.info("iperf client side started in udp mode")

    def sendTafficDomainName(self):
        self.step.genStep('Send traffic...')
        self.__clearFlows()

        self.verifyFlowsDetailsPolicySection()
        self.abortOpensslFlows()

    def sendTafficAddressMap(self):
        self.step.genStep('Send traffic...')
        self.__clearFlows()

        self.verifyFlowsDetailsPolicySectionForAddressMap()
        self.abortOpensslFlows()

    def addLanRoutes(self):
        self.step.genStep('Add LAN route on appliance A')

        if self.beyond817:
            self.spsessions[0].execute('subnet 0.0.0.0/0 nexthop %s dir from-wan' % self.tga['datapath_ip'].strip())
        else:
            self.spsessions[0].execute('ip datapath route 0.0.0.0 /0 %s metric 10' % (self.tga['datapath_ip'].strip()))
        time.sleep(3)

    def deleteLanRoutes(self):
        self.step.genStep('Delete LAN route on appliance A')
        if self.beyond817:
            self.spsessions[0].execute('no subnet 0.0.0.0/0 nexthop %s dir from-wan' % self.tga['datapath_ip'].strip())
        else:
            self.spsessions[0].execute('no ip datapath route 0.0.0.0 /0 %s' % (self.tga['datapath_ip'].strip()))

    def verifyFlowsDetailsPolicySection(self, loops=20, priority='10'):
        self.step.genStep('Verify the app definition match the setting rules in the current flow')
        details_flag = 0
        self.verifyAppDefinitionOnAppliance()

        for i in range(loops):
            flows_flag = 0
            self.abortOpensslFlows()
            self.sendOpensslCommand()
            flows = self.getFlows([3, 17, 26, 27], ports=[str(self.port)])
            self.step.genInfo("---------Loop %s: %s." % (i + 1, flows))
            for j in range(len(flows)):
                if flows[j][0].lower() == self.domain_name.lower() and flows[j][1] == str(self.port):
                    self.step.genInfo('In the current flow, Application: %s and Port: %s.' % (self.domain_name, str(self.port)))
                    flows_flag = 1
                    break
            if flows_flag == 0:
                self.abortOpensslFlows()
                continue
            self.sendOpensslCommand()
            flowDetails = self.getFlowDetailRest(val=str(self.port))
            if len(flowDetails) == 0:
                continue
            if self.policy == 'Optimization' and "Optimization" in list(flowDetails.keys()):
                details = flowDetails['Optimization']
            else:
                details = flowDetails['General']
            if "AVC/DNS" in list(flowDetails.keys()):
                dnsinfos = flowDetails['AVC/DNS']['DNS']
            elif "DNS Info" in list(flowDetails.keys()):
                dnsinfos = flowDetails['DNS Info']['DNS']

            if self.policy == 'Optimization' and "Optimization" in list(flowDetails.keys()):
                policy = 'Optimization'
            else:
                policy = 'Route'
            route_priority = self.getFlowDetailsPolicyKeyValue(details, policy=policy, policy_keyword='Priority in Map')

            if self.beyond90 :
                self.dns1 = "towords.com (http snooped)"
            else:
                self.dns1 = self.dns_name

            self.step.genInfo("details : %s" % details)
            self.step.genInfo("priority :%s route_priority : %s" % str(priority),route_priority)
            self.step.genInfo("dnsInfos : %s" % dnsinfos)
            self.step.genInfo("self.dns_name: %s" % self.dns_name)

            #if details[policy]['Map Name'] == 'map1' and re.match(str(priority), route_priority) is not None and dnsinfos['IP2 Domain'] ==
            if details[policy]['Map Name'] == 'map1' and re.match(str(priority), route_priority) is not None and \
                    dnsinfos['First Packet Dst Domain'] == self.dns1:
                self.step.genInfo('In the current flow detail, About route, Expected map: map1, priority: %s.' % priority)
                self.step.genInfo('In the current flow detail, Domain: %s.' % self.dns_name)
                self.step.genInfo('Verification that the traffic go through the setting Route Policies.')

                if self.onlyTestTraffic and self.policy:
                    assert_equal(details[self.policy]['Map Name'], 'map1')
                    assert_true(re.match(str(priority), self.getFlowDetailsPolicyKeyValue(details, policy=self.policy,
                                                                                          policy_keyword='Priority in Map')) is not None)
                    self.step.genInfo('In the current flow detail, About %s, Expected map: map1, priority: %s.' % (self.policy, priority))
                    self.step.genInfo('Verification that the traffic go through the setting %s Policies.' % self.policy)

                details_flag = 1
                break

        if details_flag == 0:
            assert_true(False, "Don't find that the app definition match route rules in the current flow.")

        time.sleep(3)

    def verifyFlowsDetailsPolicySectionForAddressMap(self, loops=10, priority='10'):
        self.step.genStep('Verify the app definition match the setting rules in the current flow')
        details_flag = 0
        details = {}
        for i in range(loops):
            flows_flag = 0
            self.sendOpensslCommand()
            time.sleep(2)
            flows = self.getFlows([3, 16, 17, 40, 9, 27], ports=[str(self.port)])
            self.step.genInfo("---------Loop %s: %s." % (i + 1, flows))
            for j in range(len(flows)):
                if str(self.ip_start) < flows[j][1] < str(self.ip_end) and flows[j][2] == str(self.port):
                    details_temp = self.getFlowDetailRest(val=str(self.port))
                    # self.step.genInfo("details_temp: %s" % details_temp)
                    if len(details_temp) > 0:
                        if self.policy == 'Optimization' and "Optimization" in list(details_temp.keys()):
                            details = details_temp['Optimization']
                            if 'Map Name' not in details['Optimization']:
                                continue
                        elif 'General' in list(details_temp.keys()):
                            details = details_temp['General']
                            if 'Map Name' not in details['Route']:
                                continue
                    else:
                        continue

                    self.step.genInfo('In the current flow, The flow comes from IP: %s and Port: %s.' % (flows[j][1], str(self.port)))
                    serviceIds = "?serviceIds=%s&" % flows[j][3]
                    serviceIdsConfig = applianceGet(RestURL.SERVICEID_TO_SAASID % serviceIds)
                    # self.step.genInfo("serviceIdsConfig: %s" % serviceIdsConfig)
                    self.step.genInfo("In the current flow, Address Map Name is %s, Adress Map is %s" % (
                        self.address_map_name, serviceIdsConfig[str(flows[j][3])][6]))
                    if (self.address_map_name in serviceIdsConfig[str(flows[j][3])][5] or 'Aliyun Computing' in str(serviceIdsConfig[str(flows[j][3])][6])) is False:
                        self.step.genInfo("Address_map_name not matched, repeat to send traffic")
                        break
                    self.step.genInfo("In the current flow, Address Map Name is %s, Adress Map is %s" % (self.address_map_name, serviceIdsConfig[str(flows[j][3])][6]))
                    flows_flag = 1
                    break
            if flows_flag == 0:
                self.abortOpensslFlows()
                self.verifyAppDefinitionOnAppliance()
                self.step.genInfo("The app definition is not synchronized to appliances from orchestrator.")
                continue
            if self.policy == 'Optimization' and "Optimization" in list(details_temp.keys()):
                policy = 'Optimization'
            else:
                policy = 'Route'
            route_priority = self.getFlowDetailsPolicyKeyValue(details, policy=policy,
                                                               policy_keyword='Priority in Map')
            if details[policy]['Map Name'] == 'map1' and re.match(str(priority), route_priority) is not None:
                self.step.genInfo('In the current flow detail, About route, Expected map: map1, priority: %s.' % priority)

                if self.onlyTestTraffic and self.policy:
                    assert_equal(details[self.policy]['Map Name'], 'map1')
                    assert_true(re.match(str(priority), self.getFlowDetailsPolicyKeyValue(details, policy=policy,
                                                                                          policy_keyword='Priority in Map')) is not None)

                    self.step.genInfo('In the current flow detail, About %s, Expected map: map1, priority: %s.' % (self.policy, priority))
                    self.step.genInfo('Verification that the traffic go through the setting %s Policies.' % self.policy)

                details_flag = 1
                break

        if details_flag == 0:
            assert_true(False, "Don't find that the app definition match route rules in the current flow.")

        time.sleep(5)

    def getFlowDetailsPolicyKeyValue(self, details, policy='Route', policy_keyword='Priority in Map'):
        ret_val = None
        for key in details[policy]:
            if policy_keyword in key:
                # self.step.genInfo('%s Key contains %s' % (key, policy_keyword))
                ret_val = details[policy][key]
        return ret_val

    def __clearFlows(self):
        for i,sess in enumerate(self.spsessions):
            sess.execute('active-flows reset-all')
        time.sleep(5)

    def __verifyFlowDetails(self, loops=20, other_app='no', ports=[], priority='10'):
        self.step.genStep('Verify flow is displayed.')
        flag = 0

        for i in range(loops):
            flows = self.getFlows([3, 17, 26, 27], other_app, ports=ports)
            self.step.genInfo("---------Loop %s: %s." % (i + 1, flows))
            for j in range(len(flows)):
                if flows[j][0].lower() == self.protocol_name.lower() and flows[j][1] == str(self.port) and flows[j][2] == self.udp_or_tcp:
                    self.step.genStep('Application: %s and Port: %s and protocol: %s, show in the current flow' % (self.protocol_name, str(self.port), self.udp_or_tcp))

                    flowDetails = self.getFlowDetailRestByColumns(columns={17: '%s' % self.port, 26: '%s' % self.udp_or_tcp})
                    if self.policy == 'Optimization' and "Optimization" in list(flowDetails.keys()):
                        details = flowDetails['Optimization']
                        policy = 'Optimization'
                    else:
                        details = flowDetails['General']
                        policy = 'Route'

                    route_priority = self.getFlowDetailsPolicyKeyValue(details, policy=policy, policy_keyword='Priority in Map')
                    self.step.genInfo(
                        'In the current flow detail, About route, Expected map: map1, priority: %s.' % route_priority)
                    if route_priority is None:
                        # self.step.genInfo('"Priority in Map" not found in %s' % details[plolicy])
                        self.step.genInfo('"Priority in Map" not found in Details[Route]')

                    if details[policy]['Map Name'] == 'map1' and re.match(str(priority), route_priority) is not None:
                        self.step.genInfo('In the current flow detail, About route, Expected map: map1, priority: %s.' % route_priority)
                        #self.step.genInfo('Verification that the traffic go through the setting Route Policies.')

                        if self.onlyTestTraffic and self.policy:
                            assert_equal(details[self.policy]['Map Name'], 'map1')
                            assert_true(re.match(str(priority),
                                                 self.getFlowDetailsPolicyKeyValue(details, policy=self.policy,
                                                                                   policy_keyword='Priority in Map')) is not None)
                            self.step.genInfo('In the current flow detail, About %s, Expected map: map1, priority: %s.' % (self.policy, priority))
                            self.step.genInfo('Verification that the traffic go through the setting %s Policies.' % self.policy)

                    flag = 1
                    break
            if flag == 1:
                break
            else:
                time.sleep(1)

        if flag == 0:
            assert_true(False, "Don't find the matched app definition in the current flow.")

        self.step.genStep('Abort the traffics.')
        abortSendTrafficsByIperf(self.tgb, self.tga)

    def changeAppDefinition(self):
        pass

    def disableAppDefinition(self):
        if self.app_definition_type == "IP Protocol" or self.app_definition_type == "UDP Port" or self.app_definition_type == "TCP Port":
            self.disablePortProtocolOnAppliance()
        elif self.app_definition_type == "Domain Name":
            self.disableDomainNameOnAppliance()
        else:
            self.disableAddressMapOnAppliance()

    def disablePortProtocolOnAppliance(self):
        self.step.genStep("Disable the new application definition with type IP Protocol/UDP Port/TCP Port.")
        port_protocol_data = {
            "port": self.port,
            "protocol": self.protocol,
            "name": self.protocol_name,
            "description": self.protocol_desc,
            "priority": 50,
            "disabled": True
        }
        postGmsRestSession(GmsRestURL.APP_DEFINITION_PORT_PROTOCOL_CONFIG % (self.port, self.protocol), port_protocol_data)
        time.sleep(5)

        self.step.genInfo("Disable the new application definition, then sent traffic, application is displayed to tcp:1011.")
        self.verifyPortProtocolOnGMS()
        time.sleep(5)
        self.CheckDisableAppDefinitionOnAppliance()

    def disableDomainNameOnAppliance(self):
        self.step.genStep("Disable the new application definition with type domain Name.")
        domain_name_data = {
            "domain": self.domain,
            "name": self.domain_name,
            "description": self.domain_desc,
            "priority": 75,
            "disabled": True
        }
        postGmsRestSession(GmsRestURL.APP_DEFINITION_DOMAIN_NAME_POST % self.domain, domain_name_data)
        time.sleep(5)

        self.step.genInfo("Disable the new application definition, then sent traffic, application is displayed to https.")
        self.verifyAppDefinitionOnGMS()
        self.verifyAppDefinitionOnAppliance()

    def disableAddressMapOnAppliance(self):
        pass

    def CheckDisableAppDefinitionOnAppliance(self, loops=100):
        if self.beyond817:
            self.step.genInfo("Verification that this app definition is not in /var/opt/tms/portProtocolClassification/portProtocolClassificationPortRange")
        else:
            self.step.genInfo("Verification that this app definition is not in /var/opt/tms/portProtocolClassification/portProtocolClassification")
        applianceCliToShell(self.spsessions[0])

        flag = 0
        for i in range(loops):
            if self.beyond817:
                cmd_cd = "grep '%s' /var/opt/tms/portProtocolClassification/portProtocolClassificationPortRange" % self.protocol_desc
            else:
                cmd_cd = "grep '%s' /var/opt/tms/portProtocolClassification/portProtocolClassification" % self.protocol_desc
            response = self.spsessions[0].execute(cmd_cd)
            lines = response.split("\r\n")
            lines_count = len(lines)

            for j in range(lines_count):
                # 1015|17|test|50||test UDP Port
                row = lines[j].strip().split("|")
                if row[0] == str(self.port) and row[1] == str(self.protocol):
                    self.step.genInfo("The app definition is still in appliances")
                    time.sleep(6)
                else:
                    self.step.genStep("The app definition is not in appliances. Disable.....")
                    flag = 1
                    break

            if flag == 1:
               break

        if flag == 0:
            assert_true(False, "The app definition is still in appliances.")

        applianceShellToCli(self.spsessions[0])

    def deleteAppDefinition(self):
        self.step.genStep("Delete the new application definition on GMS.")
        if self.app_definition_type == "IP Protocol" or self.app_definition_type == "UDP Port" or self.app_definition_type == "TCP Port":
            deleteGmsRestSession(GmsRestURL.APP_DEFINITION_PORT_PROTOCOL_CONFIG % (self.port, self.protocol))
        elif self.app_definition_type == "Domain Name":
            deleteGmsRestSession(GmsRestURL.APP_DEFINITION_DOMAIN_NAME_POST % self.domain)
        else:
            deleteGmsRestSession(GmsRestURL.APP_DEFINITION_ADDRESS_MAP_POST % (self.iptoint(self.ip_start), self.iptoint(self.ip_end)))

    def sendOpensslCommand(self):
        self.step.genInfo('Clear the local DNS cache on tgb')
        self.tgb['tgsess'].execute('/etc/init.d/nscd restart')
        self.step.genInfo("Clear flows before send openssl")
        self.__clearFlows()
        self.step.genInfo("Using command:nohup openssl s_client -connect %s:%s &" % (self.dns_name, self.port))
        #self.tgb['tgsess'].execute("nohup openssl s_client -connect %s:%s &" % (self.dns_name, self.port))
        #self.tgb['tgsess'].execute("for i in {1..50}; do nohup openssl s_client -pause -connect %s:%s;done &" % (self.dns_name, self.port))
        #self.tgb['tgsess'].execute("for i in {1..20}; do nohup openssl s_client -connect %s:%s;done &" % (self.dns_name, self.port))
        self.tgb['tgsess'].execute("for i in {1..50}; do nohup openssl s_client -connect %s:%s;done &" % (self.dns_name, self.port))


    def abortOpensslFlows(self):
        self.step.genStep('Abort send traffics by command: killall openssl')
        self.tgb['tgsess'].execute('killall openssl')
        self.tga['tgsess'].execute('killall openssl')
        time.sleep(3)

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.abortOpensslFlows()
            abortSendTrafficsByIperf(self.tgb, self.tga)
            self.step.genStep('Delete route policy on both appliance')
            deleteRoutePolicies(self.spsessions[0])
            deleteRoutePolicies(self.spsessions[1])
            self.after()

            resetTunnel()
            self.deleteAppDefinition()

            closeWanemCliSession(self.wanemsession)
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
