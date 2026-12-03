import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *

class SystemVxoaIPV6Temp(object):
    """
    Steps of this template:
    1. Create tunnel between appliances
    2. Verify tunnel becomes up-active
    3. Configure policy if needed
    4. Run Script using TCP, ICMP, and UDP traffic
    author: ytan
    """
    #Overload the 'init' method to initialize appliance variable
    def init_sps(self):
        self.spa = None
        self.spb = None
    
    #Overload the 'init' method to initialize variable
    def init(self):
        self.wanIPs = [[]]
        self.tgdpIPs = [[]]
    
    #Overlay the 'before' method to do some pre-setup
    def before(self):
        pass
    
    #Overload the 'configTgNetwork' method to configure network settings on TG
    def configTgNetwork(self):
        pass
    
    #Overload the 'configTgNetwork' method to restore network settings on TG
    def restoreTgNetwork(self):
        pass
    
    #Overload the 'reboot' method to reboot
    # - In some cases, such as convertion from server to bridge, mgmt ip will be changed,
    #   so 'waitForAppliancesToReboot' will not take effect.
    def reboot(self):
        self.step.genStep("Reboot appliance.")
        self.spsessions[0].execute("reboot noconfirm")
        session.waitForAppliancesToReboot([self.spsessions[0]])
        self.spsessions[0].close()
        self.step.genInfo("Sleep 60 seconds.")
        time.sleep(100)
    
    #Overload the 'after' method to exeucte steps after testing
    def after(self):
        pass
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.init_sps()
        # Nodes info for both appliances
        self.sps = [dict(ApMgmGlobals.getApplianceByIndex(self.spa)), dict(ApMgmGlobals.getApplianceByIndex(self.spb))]
        # CLI Sessions for both appliances
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        if not hasattr(self, 'tgs_info'):
            self.tgs_info = createSpecificTgInfos(["systest4-tga", "systest4-tgb"])
        alphabets = string.ascii_letters
        self.tgs = [self.tgs_info[0], self.tgs_info[1]]
        self.tCli = TunnelsCli()
        self.fCli = FlowsCli()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.port = self.drive_data['port']
        self.prots = self.drive_data['protocols']
        self.flow_test_required = True
        self.is_ipv4_traffic = True
        self.is_ipv6_traffic = True
        self.iperf_bw = 5000
        self.manual_max_bandwidth = 0
        self.tunnel_mode = 'gre'
        self.tca_alarm = ''
        self.number = 1
        self.duration = 3  # 2 minutes
        self.dests = None
        self.flow_dests = None
        self.configureIPV6()
        self.init()

    def configureIPV6(self):
        output = self.spsessions[0].execute("show interfaces bvi0")
        if self.tb_para["SP1_APPIPV6"].lower() in output:
            pass
        else:
            self.step.genStep("Configure bvi0:1 with ipv6 address.")
            self.spsessions[0].execute("no interface bvi0:1")
            self.spsessions[0].execute(("interface bvi0:1 ip address " + lab_credentials.get('ip6_0839') + " /64 nexthop " + lab_credentials.get('ip6_0838')))
            self.spsessions[0].execute("system mode bridge bvi0 outbound-max-bw 4000")
            self.spsessions[0].execute("interface bvi0:1 outbound-max-bw 4000")

    def systemVxoaIPV6Temp(self):
        self.before()

        # Configure network on TG if necessary
        self.configTgNetwork()
        tunnel_speed = ""
        if self.manual_max_bandwidth == 0:
            tunnel_speed = "auto"
        else:
            tunnel_speed = str(self.manual_max_bandwidth)

        for i in range(2):
            self.spsessions[i].execute("system auto-tunnel disable")
            self.spsessions[i].execute("system eclicense boost enable")
            self.spsessions[i].execute("system eclicense plus enable")
            self.spsessions[i].execute("system eclicense boost bandwidth 4000")

        configLocalSubnetsSharing(self.spsessions[0], status="enable", side='both')
        configLocalSubnetsSharing(self.spsessions[1], status="enable", side='both')

        if self.flow_test_required:
            self.step.genStep("Create tunnel between appliances.")
            deleteTunnel(self.spsessions)
            self.tunnels = []
            for i, wanIP in enumerate(self.wanIPs):
                tunnel_a = "%s_to_%s_%s" % (self.sps[0]['name'], self.sps[1]['name'], i)
                tunnel_b = "%s_to_%s_%s" % (self.sps[1]['name'], self.sps[0]['name'], i)
                self.tunnels.append([tunnel_a, tunnel_b])
                if self.tunnel_mode in ["gre", "udp"]:
                    self.spsessions[0].execute("interface tunnel %s create %s %s 32 %s %s" % (tunnel_a, wanIP[0], wanIP[1], tunnel_speed, self.tunnel_mode))
                if self.tunnel_mode in ["ipsec"]:
                    self.spsessions[0].execute("interface tunnel %s create %s %s 32 %s %s" % (tunnel_a, wanIP[0], wanIP[1], tunnel_speed, "gre"))
                if self.tunnel_mode == "ipsec":
                    self.spsessions[0].execute("interface tunnel %s ipsec enable" % tunnel_a)
                self.spsessions[0].execute("interface tunnel %s admin up" % tunnel_a)

                if self.tunnel_mode in ["gre", "udp"]:
                    self.spsessions[1].execute("interface tunnel %s create %s %s 32 %s %s" % (tunnel_b, wanIP[1], wanIP[0], tunnel_speed, self.tunnel_mode))
                if self.tunnel_mode in ["ipsec"]:
                    self.spsessions[1].execute("interface tunnel %s create %s %s 32 %s %s" % (tunnel_b, wanIP[1], wanIP[0], tunnel_speed, "gre"))
                if self.tunnel_mode == "ipsec":
                    self.spsessions[1].execute("interface tunnel %s ipsec enable" % tunnel_b)
                self.spsessions[1].execute("interface tunnel %s admin up" % tunnel_b)
        
            self.step.genStep("Verify tunnel(s) is up.")
            for tunnel in self.tunnels:
                assert_true(self.tCli.verifyTunnelUp(self.spsessions[0], tunnel[0]))
        
            self.step.genInfo("Sleep 15 seconds.")
            time.sleep(15)

            for tunnel in self.tunnels:
                self.dests = ["tunnel " + tunnel[0]]
                self.flow_dests = [tunnel[0]]

            self.configPolicy()
            logger.info("start testing")
            # Run Script using TCP, ICMP, and UDP traffic for pass-through, pass-through-unshaped, drop, tunnel.
            self.startFlowsTesting()
        
        self.after()

    def switchToIPV6(self):
        self.step.genStep("Configure bvi0 with ipv6 address, bvi0:1 with ipv4 address.")
        self.spsessions[0].execute("no interface bvi0")
        self.spsessions[0].execute("no interface bvi0:1")
        self.spsessions[0].execute(("interface bvi0 ip address " + lab_credentials.get('ip6_0839') + " /64 nexthop " + lab_credentials.get('ip6_0838') + " portlist lan0,wan0"))
        time.sleep(10)
        #self.spsessions[0].execute("wr m")
        self.reboot()
        self.spsessions[0] = ApplianceSession(self.sps[0])
        self.spsessions[0].execute(("interface bvi0:1 ip address " + lab_credentials.get('ip_0683') + " /24 nexthop " + lab_credentials.get('ip_0682')))
        self.spsessions[0].execute("system mode bridge bvi0 outbound-max-bw 4000")
        self.spsessions[0].execute("interface bvi0:1 outbound-max-bw 4000")

    def switchToIPV4(self):
        self.step.genStep("Configure bvi0 with ipv4 address, bvi0:1 with ipv6 address.")
        self.spsessions[0].execute("no interface bvi0")
        self.spsessions[0].execute("no interface bvi0:1")
        self.spsessions[0].execute(("interface bvi0 ip address " + lab_credentials.get('ip_0683') + " /24 nexthop " + lab_credentials.get('ip_0682') + " portlist lan0,wan0"))
        time.sleep(10)
        #self.spsessions[0].execute("wr m")
        self.reboot()
        self.spsessions[0] = ApplianceSession(self.sps[0])
        self.spsessions[0].execute(("interface bvi0:1 ip address " + lab_credentials.get('ip6_0839') + " /64 nexthop " + lab_credentials.get('ip6_0838')))
        self.spsessions[0].execute("system mode bridge bvi0 outbound-max-bw 4000")
        self.spsessions[0].execute("interface bvi0:1 outbound-max-bw 4000")

    def tearDown_Case(self):
        pass

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.tearDown_Case()
            # Abort traffic and restore network configuration on TG
            if self.flow_test_required:
                abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
                self.tgs[0]['tgsess'].execute('killall ping6')
                self.tgs[0]['tgsess'].execute('killall ping')
            self.restoreTgNetwork()
            clearAllTgInfos(self.tgs_info)
            
            # Restore route policy, tunnel, system mode
            if self.flow_test_required:
                list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
                resetTunnel(self.spsessions, self.sps)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def sendTrafficsV6(self, port, protocol=""):
        if protocol == "udp":
            self.tgs[1]['tgsess'].execute('nohup iperf -s -p %s -u -l 2 -V &' % port[0])
            time.sleep(5)
            self.tgs[0]['tgsess'].execute('nohup iperf -c %s -t %d -b 10k -l 2 -u -p %s -V &' % (self.tgdpIPs[0][1], self.duration * 60, port[0]))
        else:
            self.tgs[1]['tgsess'].execute('nohup iperf -s -p %s -V &' % port[0])
            time.sleep(5)
            self.tgs[0]['tgsess'].execute('nohup iperf -c %s -t %d  -p %s -V &' % (self.tgdpIPs[0][1], self.duration * 60, port[0]))

    def pingingV6(self):
        self.tgs[0]['tgsess'].execute('nohup ping6 %s &' % self.tgdpIPs[0][1])

    def sendTraffics(self, port, protocol=""):
        if protocol == "udp":
            self.tgs[1]['tgsess'].execute('nohup iperf -s -p %s -u &' % port[0])
            time.sleep(5)
            self.tgs[0]['tgsess'].execute('nohup iperf -c %s -t %d -b 50k -u -p %s &' % (self.tgs[1]['datapath_ip'], self.duration * 60, port[0]))
        else:
            self.tgs[1]['tgsess'].execute('nohup iperf -s -p %s &' % port[0])
            time.sleep(5)
            self.tgs[0]['tgsess'].execute('nohup iperf -c %s -t %d  -p %s &' % (self.tgs[1]['datapath_ip'], self.duration * 60, port[0]))

    def pinging(self):
        self.tgs[0]['tgsess'].execute('nohup ping %s &' % self.tgs[1]['datapath_ip'])

    def verifyDetails(self, prot,tunnel=None):
        pass

    def configPolicy(self):
        pass

    def searchAlarm(self, action, loops=12):
        """
        Verify if specific alarm can be found in output of "show alarm"
        alarm: alarm description
        return: True/False
        """
        for i in range(loops):
            self.step.genStep('Loop [%s]----Verify alarm details' % (i))
            response = self.spsessions[0].execute('show alarms')
            retVal = re.findall(r'%s' % self.tca_alarm, response)
            if retVal and action == 'raise':
                flag = True
                break
            elif not retVal and action == 'clear':
                flag = True
                break
            else:
                flag = False
                time.sleep(10)
        self.step.genInfo(response)
        return flag
    
    def startFlowsTesting(self):

        #map(lambda x: deleteRoutePolicies(x), self.spsessions)
        if self.is_ipv4_traffic:
            self.step.genStep("Start to test IPV4 traffic...")
            for i,dest in enumerate(self.dests):
                # Configure route policy with following destinations:
                # pass-through shaped, pass-through unshaped, drop, tunnel(s)
                for prot in self.prots:
                    self.step.genInfo("Trigger traffic: %s" % prot)
                    self.spsessions[0].execute("active-flows reset-all")
                    time.sleep(5)
                    # Send tcp, icmp, udp traffic with specific destination
                    if prot == 'tcp' or prot == 'udp':
                        self.sendTraffics(self.port, prot)
                    elif prot == 'icmp':
                        self.pinging()
                    else:
                        continue

                    self.step.genInfo("Sleep 15 seconds.")
                    time.sleep(15)

                    self.step.genInfo("Verify one flow is generated.")
                    ports = self.port if prot == 'tcp' or prot == 'udp' else ['0']
                    assert_true(self.__verifyFlows(ports=ports, ips=[self.tb_para['TG1_DPIP'], self.tb_para['TG2_DPIP']], prot=prot, tunnel=self.flow_dests[0]))

                    self.verifyDetails(prot,tunnel=self.flow_dests[0])

                    self.step.genInfo("Abort flow.")
                    if prot == 'tcp' or prot == 'udp':
                        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
                    elif prot == 'icmp':
                        self.tgs[0]['tgsess'].execute('killall ping')

                    self.spsessions[0].execute("active-flows reset-all")

                    self.step.genInfo("Sleep 10 seconds.")
                    time.sleep(5)

                    self.step.genInfo("Verify no flow exist.")
                    assert_true(self.__verifyNoFlows(ports=ports, ips=[self.tb_para['TG1_DPIP'], self.tb_para['TG2_DPIP']], prot=prot, tunnel=self.flow_dests[0]))

        if self.is_ipv6_traffic:
            self.step.genStep("Start to test IPV6 traffic...")
            for i, dest in enumerate(self.dests):
                for prot in self.prots:
                    prot_verify = ""
                    self.step.genInfo("Trigger traffic: %s" % prot)
                    # Send tcp, icmp, udp traffic with specific destination
                    if prot == 'tcp' or prot == 'udp':
                        prot_verify = prot
                        self.sendTrafficsV6(self.port, prot)
                    elif prot == 'icmp':
                        prot_verify = "icmpv6"
                        self.pingingV6()
                    else:
                        continue

                    self.step.genInfo("Sleep 10 seconds.")
                    time.sleep(10)

                    self.step.genInfo("Verify one flow is generated.")
                    ports = self.port if prot == 'tcp' or prot == 'udp' else ['0']
                    assert_true(self.__verifyFlows(ports=ports, ips=[self.tb_para['TG1_DPIPV6'].lower(), self.tb_para['TG2_DPIPV6'].lower()], prot=prot_verify, tunnel=self.flow_dests[0]))

                    self.verifyDetails(prot,tunnel=self.flow_dests[0])
                    self.step.genInfo("Abort flow.")
                    if prot == 'tcp' or prot == 'udp':
                        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
                    elif prot == 'icmp':
                        self.tgs[0]['tgsess'].execute('killall ping6')

                    self.spsessions[0].execute("active-flows reset-all")

                    self.step.genInfo("Sleep 10 seconds.")
                    time.sleep(10)

                    self.step.genInfo("Verify no flow exist.")
                    assert_true(self.__verifyNoFlows(ports=ports, ips=[self.tb_para['TG1_DPIPV6'].lower(), self.tb_para['TG2_DPIPV6'].lower()], prot=prot_verify, tunnel=self.flow_dests[0]))


    def __verifyNoFlows(self, ports=None, ips=[], prot="icmp", tunnel=None):
        found = False
        for i in range(20):
            found = False
            self.flows = self.fCli.getFlows(self.spsessions[0], ports=ports)['Flows']
            self.step.genInfo("---------Loop %s: %s." % (i + 1, self.flows))
            if len(self.flows) == 0:
                return True
            else:
                for flow in self.flows:
                    if sorted([flow['ip1'], flow['ip2']]) == sorted(ips) and prot == flow['protocol'] and tunnel == flow['tunnel']:
                        found = True
                        break
                if found:
                    pass
                else:
                    return True
            time.sleep(10)
        return False

    def __verifyFlows(self, ports=None, ips=[], prot="icmp", tunnel=None):
        for i in range(20):
            self.flows = self.fCli.getFlows(self.spsessions[0], ports=ports)['Flows']
            self.step.genInfo("---------Loop %s: %s." % (i + 1, self.flows))
            logger.info(prot)
            logger.info(ports)
            logger.info(ips)
            logger.info(tunnel)

            if len(self.flows) == 0:
                pass
            else:
                for flow in self.flows:
                    logger.info(flow['ip1'])
                    logger.info(sorted(ips))
                    logger.info(flow['tunnel'])
                    logger.info(flow['protocol'])
                    if sorted([flow['ip1'], flow['ip2']]) == sorted(ips) and prot == flow['protocol'] and flow['tunnel'] in tunnel:
                        return True
            time.sleep(10)
        return False

    def getFlowDetailRestByIPs(self, col=17, val='2401', ips= [], other_app='no'):
        # Get flow details via Rest URL.
        # col: column number
        # val: matched value
        # Return: a dict, flow details
        flows = [x for x in applianceGet(RestURL.FLOWS, other_app)['flows'] if str(x[col]) == val and (str(x[9]) in ips or str(x[16]) in ips)]
        details = {}
        for flow in flows:
            raw_info = applianceGet(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), other_app)
            for info in raw_info:
                for tab in list(info.keys()):
                    tab = str(tab).strip()
                    details[tab] = {}
                    for sec in list(info[tab].keys()):
                        sec = str(sec).strip()
                        details[tab][sec] = {}
                        for dtl in info[tab][sec]:
                            for key in list(dtl.keys()):
                                details[tab][sec][str(key).strip()] = ' '.join(
                                    str(dtl[key]).replace('<br>', ' ').split())
        self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details

    def configUDAByGMS(self, state='enable'):
        uda_act = 'Remove' if state == 'disable' else 'Create'
        uda_cnt = len(self.user_defined_apps)
        self.step.genStep('%s %s different user defined applications by Orchestrator REST APIs' % (uda_act, uda_cnt))
        for num, uda in enumerate(self.user_defined_apps):
            if state == 'enable':
                uda_data = {
                    "appType": 6,
                    "id": uda[0],
                    "name": "%s" % uda[1],
                    "description": "",
                    "confidence": 100,
                    "disabled": False,
                    "protocol": "%s" % uda[2],
                    "either_port": "",
                    "src_port": "%s" % uda[7],
                    "dst_port": "%s" % uda[6],
                    "either_ip": "",
                    "src_ip": uda[3],
                    "dst_ip": uda[5],
                    "either_dns": "",
                    "src_dns": "",
                    "dst_dns": "",
                    "either_geo": "",
                    "src_geo": "",
                    "dst_geo": "",
                    "either_service": "",
                    "src_service": "",
                    "dst_service": "",
                    "vlan": "",
                    "dscp": ""
                }
                postGmsRestSession(GmsRestURL.APP_DEFINITION_COMPOUND_POST % uda[0], uda_data)
            else:
                deleteGmsRestSession(GmsRestURL.APP_DEFINITION_COMPOUND_DELETE % uda[0])
            time.sleep(2)
        self.step.genStep("Sleep 60 seconds to sync uda to appliances")
        time.sleep(60)