import lab_credentials
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
from testsuites.system.common.system_helpers import FlowsHelpers


class SystemVxoaDhcpRelayTemp(DhcpHelpers,FlowsHelpers, object):
    """
    Steps of this template:
    1.
    2.

    author: Roxanne
    """

    # Overload the 'init' method to initialize variable
    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createSpecificTgInfos(["tga", "tgb"])
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.wanemsession = createWanemCliSession(0)
        self.wanemsession2 = createWanemCliSession(1)
        self.tga_eth1 = self.tb_para["TG1_DPIP"]
        self.tgb_eth1 = self.tb_para["TG2_DPIP"]
        self.policy = ["append", "replace", "forward", "discard"]
        self.dhcpserver = [self.tga_eth1]
        self.interfaceNO = 0
        self.subinterfaceNO = 0
        self.lease_time = 100
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()

        self.passthrough = "pass-through"

        self.wm1_eth2 = self.tb_para["WANEM_DPIP2"]
        self.wm1_eth1 = self.tb_para["WANEM_DPIP1"]
        self.mg_subnet = "%s0.0" % re.findall(r'\d+\.\d+\.', self.wm1_eth2)[0]
        self.mg_subnet0 = "%s0.0" % re.findall(r'\d+\.\d+\.', self.tb_para["WANEM_DPIP1"])[0]
        self.retoreTGConfig(restore=False)
        self.init()

    def systemVxoaDhcpRelayTemp(self):
        self.setupDHCPRelay(self.interfaceNO, self.subinterfaceNO, self.dhcpserver, self.policy[0])
        self.verifyDHCPRelayConfigurationByCLI()

        self.restoreDHCPConfiguration()

        self.dhcpserver = [self.tb_para["TG2_DPIP"], self.tb_para["TG4_DPIP"]]
        self.interfaceNO = 1
        self.setupDHCPRelay(self.interfaceNO, self.dhcpserver, self.policy[1])
        self.verifyDHCPRelayConfigurationByCLI()

    def verifyDHCPRelayConfigurationByCLI(self, session=""):
        self.step.genStep("Verify that DHCP Relay is enabled on the appliance successfully")
        if session == "":
            session = self.spsessions[1]
        applianceCliToShell(session)
        time.sleep(10)
        response = session.execute("ps -ef | grep dhcrelay")
        self.step.genInfo(response)

        applianceShellToCli(session)

        for i in range(self.dhcpserver.__len__()):
            assert_true(self.dhcpserver[i] in response)

    def setupDHCPRelay(self, interfaceNO, subinterfaceNO, dhcpserver, policy, enabled=True, applianceB=True):
        self.step.genStep("Configure DHCP Relay on Lan%s" % interfaceNO)
        #json_data=[]
        if applianceB:
            json_data = applianceGet(RestURL.DEPLOYMENT, other_app="yes")
        else:
            json_data = applianceGet(RestURL.DEPLOYMENT)

        json_data["modeIfs"][interfaceNO]["applianceIPs"][subinterfaceNO]["dhcpd"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][subinterfaceNO]["dhcpd"]["type"] = "relay"
        json_data["modeIfs"][interfaceNO]["applianceIPs"][subinterfaceNO]["dhcpd"]["server"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][subinterfaceNO]["dhcpd"]["relay"] = {}

        json_data["modeIfs"][interfaceNO]["applianceIPs"][subinterfaceNO]["dhcpd"]["relay"]["dhcpserver"] = dhcpserver
        json_data["modeIfs"][interfaceNO]["applianceIPs"][subinterfaceNO]["dhcpd"]["relay"]["option82"] = enabled
        json_data["modeIfs"][interfaceNO]["applianceIPs"][subinterfaceNO]["dhcpd"]["relay"]["option82_policy"] = policy

        self.step.genInfo(json_data)
        if applianceB:
            appliancePost(RestURL.DEPLOYMENT, json_data, other_app="yes")
        else:
            appliancePost(RestURL.DEPLOYMENT, json_data)

    def configDHCPserveronwanem2(self, configFromIp, configRouter, wanemsession="", wanemnetw="", endIp=100):
        dhcpConfiguration = self.getDhcpConfigurationFromIp(ip=configFromIp,endIp=endIp,router=configRouter)

        self.step.genStep("Setup DHCP server on wanem and start dhcpd service.")
        configure_content = (
                "ddns-update-style interim;\n"
                "ignore client-updates;\n"
                "subnet %s netmask %s {\n"
                "range %s %s;\n"
                "option subnet-mask %s;\n"
                "option broadcast-address %s;\n"
                "option routers %s;\n"
                "option domain-name-servers %s;\n"
                "option ntp-servers %s;\n"
                "default-lease-time %s;\n"
                "max-lease-time %s;\n"
                "}\n"
                "subnet %s.0 netmask %s {\n"
                "}\n"
                % (dhcpConfiguration['dhcp_subnet'], dhcpConfiguration['dhcp_netmask'],
                   dhcpConfiguration['dhcp_range_from'], dhcpConfiguration['dhcp_range_to'],
                   dhcpConfiguration['dhcp_subnet_mask'], dhcpConfiguration['dhcp_boardcast'],
                   dhcpConfiguration['dhcp_router'], dhcpConfiguration['dhcp_dns'], dhcpConfiguration['dhcp_ntp'],
                   self.lease_time, self.lease_time,
                   '.'.join(re.split(r'\.', wanemnetw)[0:3]), dhcpConfiguration['dhcp_netmask']
                   )   #dhcpConfiguration['dhcp_default_lease_time'], dhcpConfiguration['dhcp_max_lease_time'],
        )

        wanemsession.execute("mv -f /etc/dhcpd.conf /etc/dhcpd.conf.bak")
        wanemsession.execute("echo '%s' > /etc/dhcpd.conf" % configure_content)
        wanemsession.execute("echo '%s' > /etc/dhcp/dhcpd.conf" % configure_content)
        wanemsession.execute("service dhcpd restart")

        """
        # Add this line to keep ip route on wanem1 right
        wanemsession.execute_async("service network restart")
        while True:
            res = wanemsession.execute_completed()
            if res: break;
            time.sleep(1)
        self.step.genInfo(res)
        """

    def configDHCPclient(self, tg, interfaceNO=2):
        self.step.genStep("Configure tg %s eth%s with dhcp enable" % (tg['name'], interfaceNO))
        ifcfg_eth_content = tg['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-eth%s" % interfaceNO)
        self.step.genInfo("Enable dhcp on interface!")
        self.step.genInfo(ifcfg_eth_content)
        ifcfg_eth_content_new = []
        for line in ifcfg_eth_content.splitlines():
            if "TYPE=" in line.upper() or "DEVICE=" in line.upper() or "HWADDR=" in line.upper() or "ONBOOT" in line.upper():
                ifcfg_eth_content_new.append(line)
        ifcfg_eth_content_new.append("BOOTPROTO=dhcp")
        tg['tgsess'].execute(
            "echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth%s" % ("\r".join(ifcfg_eth_content_new), interfaceNO))
        tg['tgsess'].execute("ifdown eth%s" % interfaceNO)
        tg['tgsess'].execute("ifup eth%s" % interfaceNO)

    def dividePackage(self, messResult):
        #Divide by timestamp
        tmp1 = re.split(r"(\d{2}\:\d{2}\:\d{2}\.\d{6}) IP \(tos", messResult)
        tmp3 = []
        for i, info in enumerate(tmp1):
            if i < len(tmp1) - 2 and ((i + 1) % 2) != 0:
                tmp3.append(tmp1[i + 1] + tmp1[i + 2])
            else:
                pass
        return tmp3

    def verifyFlow(self, src_ip, dst_ip, exp_tx_action):
        self.step.genStep("Verify flow should detect the application as Bootp-dhcp")
        details = self.getFlowDetailRest(src_ip, dst_ip, port="67", app="Bootp-dhcp", sp=self.sps[1])['General']['Route']

        self.step.genInfo(details)
        actual_tx_action = details['Tx Action']
        actual_protocol = details['Protocol']

        self.step.genInfo("Verify flow details-TX Action: Actual: %s, Expected: %s." % (actual_tx_action, exp_tx_action))
        assert_equal(actual_tx_action, exp_tx_action)

        self.step.genInfo("Verify flow details-Protocol: Actual: %s, Expected: %s." % (actual_protocol, "udp"))
        assert_equal(actual_protocol, "udp")

    def getFlowDetailRest(self, src_ip, dst_ip, port, app, sp):
        self.step.genStep("Get flow details(src: %s, dst: %s, port: %s, app: %s)." % (src_ip, dst_ip, port, app))
        flows = applianceGetBySp(RestURL.FLOWS, sp)['flows']
        flow = \
            [x for x in flows if port in [str(x[10]), str(x[17])] and sorted([src_ip, dst_ip]) == sorted([x[9], x[16]])
                             and app in x[3]][0]
        details = {}
        raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sp)
        for info in raw_info:
            for tab in list(info.keys()):
                tab = str(tab).strip()
                details[tab] = {}
                for sec in list(info[tab].keys()):
                    sec = str(sec).strip()
                    details[tab][sec] = {}
                    for dtl in info[tab][sec]:
                        for key in list(dtl.keys()):
                            details[tab][sec][str(key).strip()] = ' '.join(str(dtl[key]).replace('<br>', ' ').split())
        self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details

    def verifyFlow1(self, src_ip, dst_ip, port1, port2, sp, appExp=''):
        detailInfo1 = self.getFlowDetailRest1(src_ip, dst_ip, port1, port2, sp)
        if (appExp != ''):
            appCurr = detailInfo1["General"]["Route"]["Application"]
            self.step.genInfo('General-Route-Application: %s' % detailInfo1["General"]["Route"]["Application"])
            assert_true(appExp in appCurr)

    def getFlowDetailRest1(self, src_ip, dst_ip, port1, port2, sp):
        self.step.genStep("Get flow details(src: %s, dst: %s, port1: %s, port2:%s)." % (src_ip, dst_ip, port1, port2))
        flows = applianceGetBySp(RestURL.FLOWS, sp)['flows']
        self.step.genInfo("Flows:%s" % flows)
        flow = \
            [x for x in flows if sorted([port1, port2]) == sorted([x[10], x[17]]) and sorted([src_ip, dst_ip]) == sorted([x[9], x[16]])][0]
            #filter(lambda x: port in [str(x[10]), str(x[17])] and sorted([src_ip, dst_ip]) == sorted([x[9], x[16]]), flows)[0]
        details = {}
        raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sp)
        for info in raw_info:
            for tab in list(info.keys()):
                tab = str(tab).strip()
                details[tab] = {}
                for sec in list(info[tab].keys()):
                    sec = str(sec).strip()
                    details[tab][sec] = {}
                    for dtl in info[tab][sec]:
                        for key in list(dtl.keys()):
                            details[tab][sec][str(key).strip()] = ' '.join(str(dtl[key]).replace('<br>', ' ').split())
        self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details

    def retoreTGConfig(self, restore=True):
        if restore:
            self.getTG_origiConfig(tg=self.tgs[0], interfaceNO=1, tgConfig=self.tgaEth1OriConfig, getConfig=False)
            self.getTG_origiConfig(tg=self.tgs[0], interfaceNO=2, tgConfig=self.tgaEth2OriConfig, getConfig=False)
            self.getTG_origiConfig(tg=self.tgs[1], interfaceNO=1, tgConfig=self.tgbEth1OriConfig, getConfig=False)
            self.getTG_origiConfig(tg=self.tgs[1], interfaceNO=2, tgConfig=self.tgbEth2OriConfig, getConfig=False)

            self.tgs[0]['tgsess'].execute(("ip route del default via " + lab_credentials.get('ip_0499') + " dev eth0"))
            self.tgs[1]['tgsess'].execute(("ip route del default via " + lab_credentials.get('ip_0499') + " dev eth0"))
            self.tgs[0]['tgsess'].execute("ip route add default via %s dev eth1" % self.tb_para["ecva-lan0-ip"])
            self.tgs[1]['tgsess'].execute("ip route add default via %s dev eth1" % self.tb_para["ecvb-lan0-ip"])
        else:
            self.tgbEth1OriConfig = self.getTG_origiConfig(tg=self.tgs[1], interfaceNO=1)
            self.tgbEth2OriConfig = self.getTG_origiConfig(tg=self.tgs[1], interfaceNO=2)
            self.tgaEth1OriConfig = self.getTG_origiConfig(tg=self.tgs[0], interfaceNO=1)
            self.tgaEth2OriConfig = self.getTG_origiConfig(tg=self.tgs[0], interfaceNO=2)

    def getTG_origiConfig(self, tg, interfaceNO, tgConfig=[], getConfig=True):
        if getConfig:
            tgConfig = []
            self.step.genStep("Get tg original configuration.")
            ifcfg_eth_content = tg['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-eth%s" % interfaceNO)
            self.step.genInfo(ifcfg_eth_content)
            for line in ifcfg_eth_content.splitlines():
                if "TYPE=" in line.upper() or "DEVICE=" in line.upper() or "HWADDR=" in line.upper() or "ONBOOT" in \
                        line.upper() or "BOOTPROTO=" in line.upper() or "IPADDR=" in line.upper() or "NETMASK=" in \
                        line.upper() or "ONBOOT=" in line.upper() or "IPV6INIT=" in line.upper() or "GATEWAY=" in line.upper():
                    tgConfig.append(line)
            return tgConfig
        else:
            tg['tgsess'].execute("echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth%s" % ("\r".join(tgConfig), interfaceNO))
            tg['tgsess'].execute("ifdown eth%s" % interfaceNO)
            tg['tgsess'].execute("ifup eth%s" % interfaceNO)

    def applianceKillTcpdump(self, session):
        self.step.genStep("Kill tcpdump on appliance.")
        applianceCliToShell(session)
        session.execute("killall tcpdump")
        applianceShellToCli(session)

    def beforeRepeatOnTga(self):
        self.stopDHCPServer(self.wanemsession)
        self.stopDHCPServer(self.tgs[0]['tgsess'])
        self.stopDHCPServer(self.tgs[1]['tgsess'])
        self.restoreDHCPConfiguration()
        self.restoreDeployment()
        self.retoreTGConfig(restore=True)
        # configure mgmt route on ecvb
        self.addMGMTRouteOnAppliance()
        # Config tunnel
        self.createTunnels()
        self.verifyTunnelsUpCount(self.spsessions, max_tun=1)
        self.tgs[0]['tgsess'].execute("ping %s &" % self.tb_para["TG2_DPIP"])
        self.verifyFlow1(self.tb_para["TG1_DPIP"], self.tb_para["TG2_DPIP"], port1=0, port2=0, sp=self.sps[1],
                         appExp="Icmp")
        self.tgs[0]['tgsess'].execute("killall ping")

    def changeDeployment(self):
        pass

    def restoreDeployment(self):
        pass

    def createTunnels(self):
        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions)
        time.sleep(10)
        self.step.genStep('Use CLI to create a underlay tunnel between appliances.')
        self.tunnel_name = []
        for i, sess in enumerate(self.spsessions):
            hostname = re.findall(r'Hostname: (\S*)', sess.execute("show hosts"))[0]
            local_ip = self.tgs[0]['app_ip'].strip() if i == 0 else self.tgs[1]['app_ip'].strip()
            remote_ip = self.tgs[1]['app_ip'].strip() if i == 0 else self.tgs[0]['app_ip'].strip()
            name = "%s_%s_to_%s" % (hostname, local_ip, remote_ip)
            self.tunnel_name.append(name)
            sess.execute("interface tunnel %s create %s %s 32 auto udp" % (name, local_ip, remote_ip))
            sess.execute("interface tunnel %s admin up" % name)

    def verifyTunnelStatus(self, status):
        for i in range(30):
            self.step.genStep('Verify status is changed to "%s".' % status)
            response = getTunnelInfo(self.spsessions[0])
            if response['Oper'] == status:
                return True
            self.step.genInfo('Wait for 10 seconds.')
            time.sleep(10)
        return False

    def restoreDHCPConfiguration(self):
        self.step.genStep("Set dhcp relay on appliances to none.")
        for x in range(2):
            if x == 1:
                json_data = applianceGet(RestURL.DEPLOYMENT, other_app="yes")
                flag = False
            else:
                json_data = applianceGet(RestURL.DEPLOYMENT)
                flag = False
            self.step.genInfo(json_data)

            for i in range(2):
                if "dhcpd" in list(json_data["modeIfs"][i]["applianceIPs"][self.subinterfaceNO].keys()):
                    json_data["modeIfs"][i]["applianceIPs"][self.subinterfaceNO]["dhcpd"]["type"] = "none"

                flag = True

            if flag:
                if x == 1:
                    ret = appliancePost(RestURL.DEPLOYMENT, json_data, other_app="yes")
                    self.step.genInfo(ret)
                else:
                    ret = appliancePost(RestURL.DEPLOYMENT, json_data)
                    self.step.genInfo(ret)

    def reboot_appliance(self):
        self.step.genStep("Reboot appliance")
        self.spsessions[1].execute('wr m')
        self.spsessions[1].execute('reboot')
        self.spsessions[1].waitForAppliancesToReboot([self.spsessions[1]])
        time.sleep(50)
        self.spsessions[1] = ApplianceSession(self.sps[1])

    def addMGMTRouteOnAppliance(self,spsession=""):
        self.step.genStep("Add management route for wan0.")
        if spsession == "" or spsession == self.spsessions[1]:
            self.spsessions[1].execute((" ip route %s /16 %s wan0 50 0.0.0.0") % (self.mg_subnet, self.wm1_eth2))
        elif spsession == self.spsessions[0]:
            self.spsessions[0].execute((" ip route %s /16 %s wan0 50 0.0.0.0") % (self.mg_subnet, self.wm1_eth1))
        #ip route <redacted-ip> /16 <redacted-ip> wan0 50 0.0.0.0  (Let dhcp package(<redacted-ip>) send to wanem1 to tga)

    def removeMGMTRouteOnAppliance(self):
        self.step.genStep("Remove management route on appliance.")
        data = {"mgmt":[]}
        appliancePostBySp(RestURL.NETWORK_ROUTES, data, self.sps[0])
        appliancePostBySp(RestURL.NETWORK_ROUTES, data, self.sps[1])

    def getTgInterfaceIP(self, tg=None, interfaceName="eth1"):
        """
        Get ip address of interface
        :param tg: tg connection
        :param interfaceName: eg, eth1/eth2
        :return: ip string
        """
        for i in range(5):
            ip_content = tg['tgsess'].execute("ifconfig %s" % interfaceName)
            ips = re.findall(r'([0-9]+.[0-9]+.[0-9]+.[0-9]+)', ip_content)
            self.step.genInfo(ip_content)
            for ip in ips:
                if "255" not in ip:
                    return ip
            time.sleep(5)
        return ""

    def verifyCPUusageAndmemoryleak(self,spsession):
        # Since the BOOTP packets are flooded from the appliance, there should not be any memory leak or high CPU spike seen
        aaa = self.getTopMess(session=spsession)
        a = ' '.join(aaa[0].split())
        restcpu = re.findall(r'ni, (.*)%id', a)[0]
        a1 = ' '.join(aaa[1].split())
        restmem = re.findall(r'used, (.*)k free,', a1)[0]

        self.step.genInfo("Wait 120s...")
        time.sleep(120)
        bbb = self.getTopMess(session=spsession)
        b = ' '.join(bbb[0].split())
        restcpu1 = re.findall(r'ni, (.*)%id', b)[0]
        b1 = ' '.join(bbb[1].split())
        restmem1 = re.findall(r'used, (.*)k free,', b1)[0]
        float(restcpu1) - float(restcpu) < 5
        float(restmem1) - float(restmem) < 100

    def getTopMess(self, session):
        applianceCliToShell(session)
        time.sleep(3)
        session.execute("top > ~/111.txt -n 1")
        session.execute("q")
        # session.execute("killall top")
        tmp = session.execute("cat ~/111.txt")
        time.sleep(3)
        applianceShellToCli(session)
        messResult = []
        tmplist = re.split(r'\r\n', tmp)
        for line in tmplist:
            if "Cpu(s):" in line or "Mem:" in line:
                messResult.append(line)
        assert_true("Cpu(s)" in messResult[0])
        return messResult

    def getAllIPonTG(self,tgsession):
        i = 0
        vlanNetwork = 20
        tgb_eth1Ip = self.getTgInterfaceIP(tg=tgsession)
        ipresult = [tgb_eth1Ip]
        while i < self.howmuch:
            vlanInerface = "eth1.%s" % vlanNetwork
            tgb_eth1Ip = self.getTgInterfaceIP(tg=tgsession, interfaceName=vlanInerface)
            ipresult.append(tgb_eth1Ip)
            assert_true(str(vlanNetwork) in tgb_eth1Ip)
            i = i + 1
            vlanNetwork = vlanNetwork + 1
        return ipresult

    def removeMGMTRouteOnAppliance(self):
        self.step.genStep("Remove management route for wan0.")
        data = {"mgmt":[]}
        appliancePostBySp(RestURL.NETWORK_ROUTES, data, self.sps[1])

    def enableDHCPInterfaceOnTG(self, tg=None, interfaceNO=1):
        """
        Modify interface to enable dhcp client
        :param tg: tg connection
        :param interfaceNO: 1: eth1, 2: eth2
        :return:
        """
        self.step.genStep("Enable dhcp on tg interface!")
        ifcfg_eth_content = tg['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-eth%d" % interfaceNO)
        ifcfg_eth_content_new = []
        for line in ifcfg_eth_content.splitlines():
            if "TYPE=" in line.upper() or "DEVICE=" in line.upper() or "HWADDR=" in line.upper() or "ONBOOT" in line.upper():
                ifcfg_eth_content_new.append(line)
        ifcfg_eth_content_new.append('BOOTPROTO="dhcp"')

        # save default configuration to bak
        tg['tgsess'].execute(
            "mv -f /etc/sysconfig/network-scripts/ifcfg-eth%d /etc/sysconfig/network-scripts/ifcfg-eth%d.bak" % (
            interfaceNO, interfaceNO))
        tg['tgsess'].execute(
            "echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth%d" % ("\r".join(ifcfg_eth_content_new), interfaceNO))
        self.step.genInfo(ifcfg_eth_content_new)

        tg['tgsess'].execute("ifdown eth%s" % interfaceNO)
        tg['tgsess'].execute("ifup eth%s" % interfaceNO)
        response = tg['tgsess'].execute("ifconfig eth%s" % interfaceNO)
        self.step.genInfo(response)

    def getMacAddress(self,tg,interface):
        tgConfig = []
        self.step.genInfo("Get tgb MAC address.")
        ifcfg_eth_content = tg['tgsess'].execute(
            "cat /etc/sysconfig/network-scripts/ifcfg-eth%s" % interface)
        for line in ifcfg_eth_content.splitlines():
            if "HWADDR=" in line.upper():
                line = re.findall(r'HWADDR=(.*)', line)
                tgConfig.append(line)
        #self.step.genInfo(str(tgConfig[0][0]))
        return str(tgConfig[0][0])

    def restoreStaticInterfaceOnTG(self, tg=None, interfaceNO=1):
        """
                Modify interface to use static ip configuration
                :param tg: tg connection
                :param interfaceNO: 1: eth1, 2: eth2
                :return:
                """
        self.step.genStep("Change eth%s on tgb back to static ip configuration." % interfaceNO)
        tg['tgsess'].execute("mv -f /etc/sysconfig/network-scripts/ifcfg-eth%d.bak /etc/sysconfig/network-scripts/ifcfg-eth%d" % (interfaceNO, interfaceNO))
        tg['tgsess'].execute("ifdown eth%s;ifup eth%s" % (interfaceNO, interfaceNO))
        ifcfg_eth_content = tg['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-eth%d" % interfaceNO)
        self.step.genInfo(ifcfg_eth_content)

    def setupDHCPServer(self, sess, ip_addr1, ip_addr2):
        self.step.genStep("Setup DHCP server and start dhcpd service.")
        dhcpConfiguration = self.getDhcpConfigurationFromIp(ip_addr1, startIp=30, endIp=100, dns=(lab_credentials.get('ip_0385')), ntp=(lab_credentials.get('ip_0527')))
        prefix1 = re.findall(r'.*\.', ip_addr1)[0]
        subnet1 = '%s0' % prefix1
        range1_from = '%s10' % prefix1
        range1_to = '%s100' % prefix1
        broadcast_address1 = '%s255' % prefix1
        router1 = '%s1' % prefix1

        prefix2 = re.findall(r'.*\.', ip_addr2)[0]
        subnet2 = '%s0' % prefix2
        range2_from = '%s20' % prefix2
        range2_to = '%s100' % prefix2
        broadcast_address2 = '%s255' % prefix2
        router2 = '%s1' % prefix2

        configure_content = (
                "ddns-update-style interim;\n"
                "ignore client-updates;\n"
                "subnet %s netmask %s {\n"
                "range %s %s;\n"
                "option subnet-mask %s;\n"
                "option broadcast-address %s;\n"
                "option routers %s;\n"
                "option domain-name-servers %s;\n"
                "option ntp-servers %s;\n"
                "default-lease-time %s;\n"
                "max-lease-time %s;\n"
                "}\n"
                "subnet %s netmask %s {\n"
                "range %s %s;\n"
                "option subnet-mask %s;\n"
                "option broadcast-address %s;\n"
                "option routers %s;\n"
                "option domain-name-servers %s;\n"
                "option ntp-servers %s;\n"
                "default-lease-time %s;\n"
                "max-lease-time %s;\n"
                "}\n"
                % (
                    subnet1, dhcpConfiguration['dhcp_netmask'],
                    range1_from, range1_to, dhcpConfiguration['dhcp_subnet_mask'],
                    broadcast_address1, router1,
                    dhcpConfiguration['dhcp_dns'], dhcpConfiguration['dhcp_ntp'],
                    dhcpConfiguration['dhcp_default_lease_time'], dhcpConfiguration['dhcp_max_lease_time'],

                    subnet2, dhcpConfiguration['dhcp_netmask'],
                    range2_from, range2_to, dhcpConfiguration['dhcp_subnet_mask'],
                    broadcast_address2, router2,
                    dhcpConfiguration['dhcp_dns'], dhcpConfiguration['dhcp_ntp'],
                    dhcpConfiguration['dhcp_default_lease_time'], dhcpConfiguration['dhcp_max_lease_time'])
        )
        sess.execute("mv -f /etc/dhcp/dhcpd.conf /etc/dhcp/dhcpd.conf.bak")
        sess.execute("echo '%s' > /etc/dhcp/dhcpd.conf" % configure_content)

        self.step.genInfo(configure_content)
        sess.execute("service dhcpd restart")

    def stopDHCPServer(self, sess):
        self.step.genStep("Stop dhcp service.")
        sess.execute("mv -f /etc/dhcp/dhcpd.conf.bak /etc/dhcp/dhcpd.conf")
        sess.execute("service dhcpd stop")

    def delTGvlan(self, tg):
        tg['tgsess'].execute("ifdown eth1")
        i = 0
        vlanNetwork = 20
        while i < self.howmuch:
            interfaceNO = 1
            vlanId = vlanNetwork
            # del vlan on tg
            tg['tgsess'].execute(
                "rm -rf /etc/sysconfig/network-scripts/ifcfg-eth%d.%d" % (interfaceNO, vlanId))
            i = i + 1
            vlanNetwork = vlanNetwork + 1

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            deleteTunnel(self.spsessions)
            self.step.genInfo("Restore deployment for appliance.")
            self.removeMGMTRouteOnAppliance()
            self.subinterfaceNO=0
            self.restoreDHCPConfiguration()
            self.restoreInterfaces(self.spsessions, self.sps)
            self.restoreDeployment()
            #self.retoreTGConfig(restore=True)
            self.stopDHCPServer(self.wanemsession)
            #Restore ip route on wanem1
            self.wanemsession.execute("service network restart")
            self.stopDHCPServer(self.tgs[0]['tgsess'])
            self.stopDHCPServer(self.tgs[1]['tgsess'])
            list(map(lambda x: x.close(), self.spsessions))
            clearAllTgInfos(self.tgs)
            closeWanemCliSession(self.wanemsession)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

