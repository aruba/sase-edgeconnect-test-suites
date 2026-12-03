import lab_credentials
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from testsuites.system.common.system_helpers import *
from testsuites.system.common.system_mega_tun_helpers import *
from api.common.cli_dependency import *
import pdb


class SystemVxoaStatefullFirewallBridgeIlrmTemp(FlowsHelpers, object):
    """
    Steps of this template:
    1. Switch appliance to the target system mode if necessary
    2. appliance 0: configure tunnels and route policy if necessary
    3. set stateful/harden firewall if necessary
    4. send traffic
    5. see if traffic is allow/drop as expected
    author: xtu
    """
    """
    Previous expected result:
    |Mode      |Packet type
    |          |Rx Tunnel    |Rx Non-Tunnel Non-local              |Rx Non-tunnel Local
    |OPEN      |ACCEPT       |ACCEPT                               |ACCEPT
    |HARDENED  |ACCEPT       |DROP                                 |GO through SFW_RULES
    |SFW       |ACCEPT       |ACCEPT if flow exists DROP otherwise |ACCEPT if flow exists DROP otherwise

    Lastest expected result:
    a. As per VXOA-39319, should reset flows after changing firewall
    b. For TCP flow, after resetting, it will be dropped no matter what firewall setting it is.
    |Mode      |Packet type
    |          |Rx Tunnel    |Rx Non-Tunnel Non-local              |Rx Non-tunnel Local
    |OPEN      |ACCEPT       |ACCEPT                               |ACCEPT
    |HARDENED  |ACCEPT       |DROP                                 |DROP
    |SFW       |ACCEPT       |ACCEPT                               |ACCEPT
    """

    # Overload the 'init' method to initialize appliance variable
    def init_sps(self):
        self.spa = None
        self.spb = None

    # Overload the 'init' method to initialize variable
    def init(self):
        self.wanIPs = [[]]
        self.tgdpIPs = [[]]

    # Overlay the 'before' method to do some pre-setup
    def before(self):
        pass

    # Overload the 'switchMode' method to switch to the target system mode
    def switchMode(self):
        pass

    def reboot(self):
        self.skip_errors = True
        self.step.genStep("Reboot appliance.")
        self.spsessions[0].execute("reboot")
        time.sleep(15)
        assert_true(session.waitForAppliancesToReboot([self.spsessions[0]]))
        self.spsessions[0].close()
        self.step.genInfo("Sleep 60 seconds.")
        time.sleep(60)

    def sendTraffic(self, clientSess, serverSess, serverIP):
        for protocol, port in list(self.protocol_port.items()):
            if protocol == 'icmp':
                self.step.genStep("Send an icmp traffic.")
                clientSess.execute("ping %s > /dev/null &" % serverIP)
            elif protocol == 'tcp':
                self.step.genStep("Send a tcp traffic to port %s." % port)
                serverSess.execute("iperf -s -p %s > /dev/null &" % port)
                clientSess.execute("iperf -c %s -p %s -t 6000 > /dev/null &" % (serverIP, port))
            elif protocol == 'udp':
                self.step.genStep("Send a udp traffic to port %s." % port)
                serverSess.execute("iperf -s -p %s -u > /dev/null &" % port)
                clientSess.execute("iperf -c %s -p %s -u -t 1200 > /dev/null &" % (serverIP, port))

    def abortTraffic(self):
        list(map(lambda x: x['tgsess'].execute("killall -9 ping iperf"), self.tgs_info))
        list(map(lambda x: x.execute("killall -9 ping iperf"), self.wanemsessions))
        self.spsessions[0].execute("active-flows reset-all")

    def verifyFlowsCount(self, spsession, expected, ports, srcIP, dstIP, loops=30, interval=10):
        for i in range(loops):
            self.flows = self.fCli.getFlows(spsession, ports)
            if expected == 0 and self.flows['Result'] == False:
                return True
            self.flows['Flows'] = [x for x in self.flows['Flows'] if (x['ip1'] == srcIP and x['ip2'] == dstIP) or (
                        x['ip1'] == dstIP and x['ip2'] == srcIP)]
            logging.info("---------Loop %s: %s." % (i + 1, self.flows["Flows"]))
            if len(self.flows["Flows"]) == expected:
                return True
            time.sleep(interval)
        return False

    def getFlowDetailRest(self, port, srcIP, dstIP, other_app='no'):
        flows = [x for x in applianceGet(RestURL.FLOWS, other_app)['flows'] if
                 str(port) in [str(x[10]), str(x[17])] and sorted([srcIP, dstIP]) == sorted([x[9], x[16]])]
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

    # Overload the 'after' method to exeucte steps after testing
    def after(self):
        pass

    # Overload the 'restore' method to restore settings
    def restore(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.portList = self.drive_data['port']
        self.init_sps()
        # Nodes info for both appliances
        if self.spb == None:
            self.sps = [dict(ApMgmGlobals.getApplianceByIndex(self.spa))]
        else:
            self.sps = [dict(ApMgmGlobals.getApplianceByIndex(self.spa)),
                        dict(ApMgmGlobals.getApplianceByIndex(self.spb))]
        # CLI Sessions for both appliances
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.wanemsessions = [createWanemCliSession(0), createWanemCliSession(1)]
        self.tgs = [None, None]
        self.outin = [[]]  # Expected outbound and inbound tunnel
        self.tCli = TunnelsCli()
        self.fCli = FlowsCli()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.reboot_required = False
        self.spApplianceMode = None  # bridge, dualBridge, ilrm, dualIlrm
        self.createTunnel = False
        self.expectedFlows = 1
        self.expectedTCPFlows = None  # Bug VXOA-30997: Will not reset tcp traffic on enabling firewall because http/https packet should not get dropped.
        self.verifySNAT = False
        self.protocol_port = {'icmp': '0', 'tcp': '210', 'udp': '43'}
        self.image_url = self.drive_data['image_url'][0]
        self.beyond817 = compareApplianceVersion(self.spsessions[0], '8.1.7')
        self.beyond819 = compareApplianceVersion(self.spsessions[0], '8.1.9')
        self.beyond8200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0367')))
        self.init()

        if not hasattr(self, 'tgs_info'):
            self.tgs_info = createAllTgInfos()

        # Enable subnets and auto-syn
        for session in self.spsessions:
            session.execute("system auto-tunnel disable")
            session.execute('system auto-subnet enable')
            session.execute('system auto-subnet add-local metric 50')
            session.execute('system auto-subnet add-local-lan enable')
            session.execute('system auto-subnet add-local-wan enable')
            session.execute('system auto-syn enable')

        # Switch appliance from current mode to target mode
        self.switchMode()

        if self.reboot_required:
            self.reboot()
            self.spsessions[0] = ApplianceSession(self.sps[0])

        self.step.genStep('Initialize firewall to allow all')
        self.setWanFirewall(0)
        self.abortTraffic()

        if self.createTunnel:
            self.step.genStep("Create tunnel between appliances.")
            deleteTunnel(self.spsessions)
            self.tunnels = []
            for i, wanIP in enumerate(self.wanIPs):
                tunnel_a = "%s_to_%s" % (self.sps[0]['name'], self.sps[1]['name'])
                tunnel_b = "%s_to_%s" % (self.sps[1]['name'], self.sps[0]['name'])
                self.tunnels.append([tunnel_a, tunnel_b])
                self.spsessions[0].execute(
                    "interface tunnel %s create %s %s 32 auto gre_sp" % (tunnel_a, wanIP[0], wanIP[1]))
                self.spsessions[0].execute("interface tunnel %s admin up" % tunnel_a)
                self.spsessions[0].execute("interface tunnel %s ipsec enable" % tunnel_a)
                self.spsessions[1].execute(
                    "interface tunnel %s create %s %s 32 auto gre_sp" % (tunnel_b, wanIP[1], wanIP[0]))
                self.spsessions[1].execute("interface tunnel %s admin up" % tunnel_b)
                self.spsessions[1].execute("interface tunnel %s ipsec enable" % tunnel_b)

            self.step.genStep("Verify tunnel(s) is up.")
            for tunnel in self.tunnels:
                assert_true(self.tCli.verifyTunnelUp(self.spsessions[0], tunnel[0]))

            self.step.genInfo("Sleep 5 seconds.")
            time.sleep(5)

            self.step.genStep("Set route policy.")
            list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
            self.setRoutePolicy()
        else:
            resetTunnel(self.spsessions, self.sps)

    def systemVxoaStatefullFirewallBridgeIlrmTemp(self):
        self.before()
        self.startFlowsTesting()
        self.after()

    def setRoutePolicy(self):
        pass

    def getFwMode(self, sp, iFace):
        # Enable statefull firewall
        self.deploy = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[sp])
        fwMode = 0
        for mIf in self.deploy['modeIfs']:
            if mIf['ifName'] == iFace:
                if 'bvi' in iFace:
                    wan = 'wan%s' % iFace[-1]
                    fwMode = mIf['applianceIPs'][0]['brifs'][wan]['harden']
                else:
                    fwMode = mIf['applianceIPs'][0]['harden']
        return fwMode

    def setWanFirewall(self, secMode):
        self.step.genStep(
            "Set firewall to %s. (0-Allow All, 1-Hardened, 2-Stateful Firewall, 3-Stateful+SNAT)" % secMode)
        if self.spApplianceMode == 'bridge':
            self.setBridgeWanFirewall('bvi0', secMode)
        elif self.spApplianceMode == 'dualBridge':
            self.setBridgeWanFirewall('bvi0', secMode)
            self.setBridgeWanFirewall('bvi1', secMode)
        elif self.spApplianceMode == 'ilrm':
            self.setRouterWanFirewall('wan0', secMode)
        else:
            self.setRouterWanFirewall('wan0', secMode)
            self.setRouterWanFirewall('wan1', secMode)
        # self.step.genInfo("Sleep 5 seconds.")
        # time.sleep(5)
        self.step.genInfo("Verify current firewall is set to %s." % secMode)
        if self.spApplianceMode == 'bridge':
            fw1 = self.getFwMode(0, 'bvi0')
            assert_equal(fw1, secMode)
        elif self.spApplianceMode == 'dualBridge':
            fw1 = self.getFwMode(0, 'bvi0')
            assert_equal(fw1, secMode)
            fw2 = self.getFwMode(0, 'bvi1')
            assert_equal(fw2, secMode)
        elif self.spApplianceMode == 'ilrm':
            fw1 = self.getFwMode(0, 'wan0')
            assert_equal(fw1, secMode)
        else:
            fw1 = self.getFwMode(0, 'wan0')
            assert_equal(fw1, secMode)
            fw2 = self.getFwMode(0, 'wan1')
            assert_equal(fw2, secMode)

        self.step.genStep("Changing firewall setting requires resetting all flows to take effect.")
        self.spsessions[0].execute("active-flows reset-all")

    def setBridgeWanFirewall(self, wanIf, secMode):
        # Integer 0-Open, 1-Hardened, 2-Stateful Firewall, 3-Stateful+SNAT
        if 'bvi' in wanIf:
            wanIf = 'wan%s' % wanIf[-1]
        self.spsessions[0].execute('interface %s security-mode %s' % (wanIf, secMode))

    def setRouterWanFirewall(self, wanIf, secMode):
        self.deploy = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        for mIf in self.deploy['modeIfs']:
            if mIf['ifName'] == wanIf:
                devNum = mIf['devNum']
                ip = mIf['applianceIPs'][0]['ip']
        self.spsessions[0].execute('system router %s ip %s security-mode %s' % (devNum, ip, secMode))

    def verifyFlows(self, tgdpIP, noflowExist=True, i=0, wanemId=0):
        for protocol, port in list(self.protocol_port.items()):
            expFlowsNum = self.expectedTCPFlows if protocol == 'tcp' and self.expectedTCPFlows != None else self.expectedFlows
            self.step.genStep("Verify %s %s flow is generated." % (expFlowsNum, protocol))
            assert_true(self.verifyFlowsCount(self.spsessions[0], expFlowsNum, ports=[port], srcIP=self.tgdpIPs[i][0],
                                              dstIP=self.tgdpIPs[i][1]))

            if expFlowsNum > 0:
                for loop in range(10):
                    flag = True
                    try_times = 1
                    genDetails = None
                    ptNatDetails = None
                    while (try_times < 10):
                        try:
                            # In config.csv Selenium_appliance is 0, so if spa=="A" other_app should be no, spa=="B" other_app should be yes
                            details = self.getFlowDetailRest(str(port), self.tgdpIPs[i][0], self.tgdpIPs[i][1],
                                                             other_app='no' if self.spa == 'A' else 'yes')
                            genDetails = details['General']
                            if self.beyond8200:
                                ptNatDetails = details['NAT']['WAN SNAT']
                            elif self.beyond819:
                                ptNatDetails = details['NAT']['NAT']
                            elif self.beyond817:
                                ptNatDetails = details['NAT Info']['NAT']
                            else:
                                ptNatDetails = details['NAT Info (Passthrough)']['NAT (Passthrough)']
                        except (urllib.error.HTTPError, urllib.error.URLError) as e:
                            self.step.genInfo('getFlowDetailRest failed with error. Tried %d times.' % (try_times))
                            try_times += 1
                            time.sleep(5)
                            continue
                        break
                    self.step.genStep("Start to verify flow details - General are correct...")
                    flag = flag and self.__verifyResults(protocol, genDetails['Route']['Protocol'])

                    # From vxoa 8.1.7, traffic will use the nexthop_ip_interface pass-through tunnel since it is more than one hop away.
                    # For traffic is less than or equal to one hop away(such as the local traffic, tga to wanem tga nexthop), it will still use "pass-through" as its tunnel
                    if protocol == 'udp':
                        # For udp flow, appliance on server side will only show the "Rx Action"
                        if 'Tx Action' in genDetails['Route']:
                            flag = flag and self.__verifyResults(
                                [genDetails['Route']['Tx Action'], genDetails['Route']['Rx Action']],
                                [self.outin[i][0], 'None'])
                        else:
                            flag = flag and self.__verifyResults(genDetails['Route']['Rx Action'], self.outin[i][0])
                    else:
                        flag = flag and self.__verifyResults(self.outin[i][0], genDetails['Route']['Tx Action'])
                        flag = flag and self.__verifyResults(self.outin[i][1], genDetails['Route']['Rx Action'])
                    if self.verifySNAT:
                        self.step.genStep("Start to verify flow details - NAT Info (Passthrough) are correct.")
                        flag = flag and self.__verifyResults('source-nat', ptNatDetails['NAT type'])
                        flag = flag and self.__verifyResults('outbound', ptNatDetails['NAT direction'])
                        flag = flag and self.__verifyResults(self.nat_ip[i], ptNatDetails['NAT IP'])
                        if not self.beyond8200:
                            flag = flag and self.__verifyResults('Forward NAT', ptNatDetails['NAT flow state'])
                    else:
                        flag = flag and self.__verifyResults('No NAT Information', list(ptNatDetails.keys())[0])
                    if flag:
                        self.step.genInfo("Flow details are correct.")
                        break
                    else:
                        self.step.genInfo("Flow details are not expected, sleep 10 seconds, retry.")
                        time.sleep(10)
                assert_true(flag)

        if noflowExist:
            self.step.genStep("Abort the traffic.")
            self.abortTraffic()

            self.step.genInfo("Verify no flow exist.")
            assert_true(self.verifyFlowsCount(self.spsessions[0], 0, ports=list(self.protocol_port.values()),
                                              srcIP=self.tgdpIPs[i][0], dstIP=self.tgdpIPs[i][1]))

    def __verifyResults(self, act, exp):
        self.step.genInfo("Act: %s, exp: %s." % (act, exp))
        if 'passthrough' or 'Passthrough' in exp:
            if 'passthrough' or 'Passthrough' in act:
                return True
        return act == exp

    def verifyTcpDumpOnServerSide(self, sess, expIp, interface="eth1"):
        self.step.genStep("Sleep 5 seconds, get tcp dump info on server side.")
        try:
            sess.execute("rm -f %s" % tcpdumpFile)
        except:
            logger.info("No stale file found - proceeding")
        time.sleep(2)
        tcpdumpFile = "tcpdump.txt"
        sess.execute("> %s" % tcpdumpFile)
        # time.sleep(5)
        sess.execute("tcpdump -i %s > %s &" % (interface, tcpdumpFile))
        self.step.genInfo("Sleep 90 seconds.")
        time.sleep(90)
        sess.execute("killall -9 tcpdump")
        # time.sleep(5)
        output = sess.execute("cat %s | grep \"ICMP echo reply\" | tail -n 10" % tcpdumpFile)
        output1 = sess.execute("cat %s | grep UDP | tail -n 10" % tcpdumpFile)
        output2 = sess.execute("cat %s | grep \"Flags \[\.\]\, ack\" | tail -n 10" % tcpdumpFile)

        sess.execute("rm -f %s" % tcpdumpFile)

        # logger.info(output)

        self.step.genStep("Verify flow is nated: %s, src IP: %s." % (self.verifySNAT, expIp))
        # assert_true(re.findall(r'IP %s.*ICMP' % expIp, output), "ICMP traffic is not matched.")
        assert_true(re.findall(r'%s: ICMP echo reply' % expIp, output), "ICMP traffic is not matched.")
        # logger.info(output1)
        assert_true(re.findall(r'IP %s.*UDP' % expIp, output1), "UDP traffic is not matched.")
        # logger.info(output2)
        assert_true(len(re.findall(r'%s.*Flags' % expIp, output2)) >= self.expectedTCPFlows,
                    "TCP traffic is not matched.")

    def getOlderImageVersion(self, branch):
        url = self.image_url
        resp = urllib.request.urlretrieve(url)
        with open(resp[0]) as f:
            content = f.readlines()
        prefix = branch
        if (branch == "trunk"): prefix = ("0.0.0.0")
        patt = re.compile("image\-" + prefix.replace(".", "\\.") + ".*?img")
        matches = patt.findall(str(content))
        unique_matches = list(set(matches))
        patt = re.compile("image\-(" + appliancehelper.getVersionRegExString() + ")\.img")
        unique_matches = patt.findall(str(unique_matches))
        unique_matches.sort(reverse=True)
        cur_ver = ApMgmGlobals.getApVer()
        index = unique_matches.index(cur_ver)
        older_ver = unique_matches[index + 1]
        self.step.genInfo("Current version: %s, get older version: %s." % (cur_ver, older_ver))
        return older_ver

    def installImage(self, spsession, version, fresh_install=True):
        self.step.genInfo("VXOA %s will be installed, fresh install: %s." % (version, fresh_install))
        image_url = self.image_url + "/image-%s.img" % version
        if fresh_install:
            UpgradeAppliance.upgrade_func(spsession, version, image_url)
        else:
            spsession.execute("image upgrade %s" % image_url)
            self.step.genInfo("Wait for appliance to boot.")
            result = session.waitForAppliancesToReboot([spsession], unreachableTimeout=300, rebootTimeout=300)
            if not result: self.step.genInfo(
                "Upgrade was failed for this reason: %s." % self.spssession.execute("show image status"))
        self.step.genInfo("Wait for 180 seconds.")
        time.sleep(180)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.setWanFirewall(0)
            self.abortTraffic()
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.wanemsessions))
            deleteTunnel(self.spsessions)
            list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
            resetTunnel(self.spsessions, self.sps)
            # time.sleep(15)
            self.restore()
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            if self.reboot_required:
                self.reboot()
                self.step.genInfo("Waiting for appliance to come up after restore for 180 seconds.")
                time.sleep(180)  # wait for appliance to come up after restore
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass

    def startFlowsTesting(self, noflowExist=True):
        i = 0  # use this iterator to get the corresponding outbound/inbound tunnel
        for tgdpIP in self.tgdpIPs:
            self.tgs[0] = [x for x in self.tgs_info if x['datapath_ip'] == tgdpIP[0]][0]
            self.tgs[1] = [x for x in self.tgs_info if x['datapath_ip'] == tgdpIP[1]][0]

            self.sendTraffic(self.tgs[0]['tgsess'], self.tgs[1]['tgsess'], self.tgs[1]['datapath_ip'])

            self.verifyFlows(tgdpIP, noflowExist, i)
            i = i + 1

    # traffic is sent from wanem
    def startFlowsTestingLocal(self, noflowExist=True, wanemId=0):
        i = 0  # use this iterator to get the corresponding outbound/inbound tunnel
        for tgdpIP in self.tgdpIPs:
            tmp = [x for x in self.tgs_info if x['datapath_ip'] == tgdpIP[1]]
            server = self.wanemsessions[wanemId] if tmp == [] else tmp[0]['tgsess']
            tmp = [x for x in self.tgs_info if x['datapath_ip'] == tgdpIP[0]]
            client = self.wanemsessions[wanemId] if tmp == [] else tmp[0]['tgsess']
            self.sendTraffic(client, server, tgdpIP[1])

            self.verifyFlows(tgdpIP, noflowExist, i, wanemId)
            i = i + 1

    def abortFlows(self):
        # Reset flows
        flows = [x for x in applianceGetBySp(RestURL.FLOWS, self.sps[0])['flows'] if
                 sorted(self.tgdpIPs[0]) == sorted([x[9], x[16]])]
        flows_id = [int(x[0]) for x in flows]
        self.step.genInfo("Reset flows: %s." % flows)
        appliancePostBySp(RestURL.FLOW_RESET, {"spIds": flows_id}, self.sps[0])