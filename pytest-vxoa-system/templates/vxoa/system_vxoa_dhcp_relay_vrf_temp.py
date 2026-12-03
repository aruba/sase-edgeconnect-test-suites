import lab_credentials
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
from testsuites.system.common.system_helpers import FlowsHelpers
import appliancehelper
import UpgradeAppliance
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp


class SystemVxoaDhcpRelayVrfTemp(SystemVxoaVRFTemp, DhcpHelpers, FlowsHelpers, object):
    """
    Steps of this template:
    1.
    2.

    author: zdai
    """

    # Overload the 'init' method to initialize variable
    def init(self):
        self.interfaceNO = 1
        self.interfaceName = "eth1"
        self.lanInterfaceNO = 0
        self.lanInterfaceName = "lan0"
        self.lanVlan0Id = ''
        self.gw = ""
        self.dns = [(lab_credentials.get('ip_0385'))]
        self.ntpd = []
        self.mac = self.getTgMacAddress(self.tgs[1],self.interfaceName)
        self.configDHCPViaOrch = False
        self.rangeStart = 100
        self.rangeEnd = 200
        self.lease = 3600
        self.deploymentjson_init = None
        self.interfacecontent_init = None
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.beyond_9040 = compareVersion(GmsTestGlobals.getGMSVersion(), '9.0.4')
        self.beyond9500 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0439')))
        #self.master = compareApplianceVersion(self.spsessions[0], '0.0.0.0')
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        [s.execute('logging local info') for s in self.spsessions]
        self.tgs = createSpecificTgInfos(["tga", "tgb", "tga2"])
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tga = self.tgs[0]  # Traffic Client A
        self.tgb = self.tgs[1]  # Traffic Server B
        self.tga2 = self.tgs[2]
        self.wanemsessions = [createWanemCliSession(), createWanemCliSession(1)]
        self.gms_host = GmsTestGlobals.getGMSHost()
        self.gmssession = session.Gms_Shell(self.gms_host)
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()

        self.security_mode_text = ["Allow All", "Harden", "Stateful", "Stateful + SNAT"]
        self.security_modes = [0, 1, 2, 3]
        # security-mode 3: 0: Allow All, 1: Harden, 2: Stateful, 3: Stateful + SNAT
        self.security_mode = self.security_modes[0]
        self.security_text = self.security_mode_text[0]

        self.dhcp_log = "dhcp.log"
        self.dhclient_log = "dhcient.log"

        self.sp1wan0 = self.tb_para["SP1_APPIP"]
        self.sp1wan1 = self.tb_para["SP3_APPIP"]

        self.sp1lan0 = self.tb_para["ecva-lan0-ip"]
        self.sp1lan1 = self.tb_para["ecva-lan1-ip"]

        self.sp2wan0 = self.tb_para["SP2_APPIP"]
        self.sp2wan1 = self.tb_para["SP4_APPIP"]

        self.sp2lan0 = self.tb_para["ecvb-lan0-ip"]
        self.sp2lan1 = self.tb_para["ecvb-lan1-ip"]

        self.sp3lan0 = self.tb_para["ecvc-lan0-ip"]
        self.sp3lan1 = self.tb_para["ecvc-lan1-ip"]

        self.sp3wan0 = self.tb_para["SP5_APPIP"]

        self.tga_eth1 = self.tb_para["TG1_DPIP"]
        self.tga2_eth2 = self.tb_para["TG6_DPIP"]
        self.tgb_eth1 = self.tb_para["TG2_DPIP"]
        self.tgb_eth2 = self.tb_para["TG4_DPIP"]

        self.wm1_eth1 = self.tb_para["WANEM_DPIP1"]
        self.wm1_eth2 = self.tb_para["WANEM_DPIP2"]

        self.wm2_eth1 = self.tb_para["WANEM2_DPIP1"]
        self.wm2_eth2 = self.tb_para["WANEM2_DPIP2"]
        self.wm2_eth3 = self.tb_para["WANEM2_DPIP3"]
        self.passthrough = "pass-through"
        self.acl_name = "AnyTraffic"
        self.howmuch = 0
        self.lease_time = 100
        self.endIp = 230
        self.flow_flag = 0

        self.policy = ["append", "replace", "forward", "discard"]
        self.tga2_eth_name = self.drive_data["tga2_eth"]

        self.beyond817 = compareApplianceVersion(self.spsessions[0], "8.1.7")
        self.beyond818 = compareApplianceVersion(self.spsessions[0], "8.1.8")
        self.beyond819 = compareApplianceVersion(self.spsessions[0], "8.1.9")
        self.beyond820 = compareApplianceVersion(self.spsessions[0], '8.2.0')
        self.beyond830 = compareApplianceVersion(self.spsessions[0], '8.3.0')
        self.beyond9010 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0387')))
        self.beyond9030 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0390')))
        self.gms_beyond_9040 = compareVersion(getGmsRestSession(GmsRestURL.GMSSERVER_BRIEFINFO)['release'], '9.0.4')

        self.redSeg_id = self.get_segment_id(segment="Red")
        self.greenSeg_id = self.get_segment_id(segment="Green")
        self.yellowSeg_id = self.get_segment_id(segment="Yellow")
        self.DefaultSeg_id = self.get_segment_id(segment="Default")
        self.init()



    def Update_vrf_deployment(self, session, interface, vrf, vrf_zone_id=None):
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, session)
        if vrf_zone_id == None:
            vrf_zone = getGmsRestSession(GmsRestURL.VRF_ZONES_MAP)
            zone_id = vrf_zone[str(vrf)]["0"]["id"]
        else:
            zone_id = vrf_zone_id
        for i in json_data["modeIfs"]:
            if i["ifName"] == interface:
                logger.info(i["applianceIPs"][0]["vrf"])
                for j in i["applianceIPs"]:
                    j["vrf"] = vrf
                    j["zone"] = zone_id
        self.step.genInfo(json_data)
        appliancePostBySp(RestURL.DEPLOYMENT, json_data, session)
        time.sleep(5)

    def __enableSubnetSharingAndAddLocal(self):
        self.step.genStep("Enable subnet sharing and add local subnets.")
        subents = {"auto_subnet": {"self": True, "add_local_lan": True, "add_local_wan": True}}
        self.indexes = ['a', 'b']
        list(map(lambda x: appliancePostByIndex(RestURL.SYSTEM, subents, x), self.indexes))

    def getTgIpAddress(self, tg, intf="eth1"):
        response = tg["tgsess"].execute("ifconfig %s"%intf)
        #inet <redacted-ip> netmask 255.255.255.0
        ip = re.findall(r'inet (.*)\s+ netmask', response)[0]
        self.step.genInfo("IPAddress: %s" % ip)
        return ip
    
    def getTgMacAddress(self, tg, intf="eth1"):
        response = tg["tgsess"].execute("cat /etc/sysconfig/network-scripts/ifcfg-%s"%intf)
        #mac = re.findall(r'HWADDR="(.*)"', response)[0]
        mac = re.findall(r'HWADDR=(.*)\r\n', response)[0]
        self.step.genInfo("MAC: %s" % mac)
        return mac

    def setupDHCPRelay(self,json_data, interfaceNO, dhcpserver, policy, dhcprelay, enabled=True):
        self.step.genInfo("Configure DHCP Relay on Lan%s" % (interfaceNO))
        subinterfaceNO = 0
        #json_data = applianceGetBySp(RestURL.DEPLOYMENT, dhcprelay)

        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["type"] = 'relay'
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"]["dhcpserver"] = [dhcpserver]
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"]["option82"] = enabled
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"]["option82_policy"] = policy
        if self.beyond9500:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"]["opt82SubOpt1"] = True
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"]["opt82SubOpt5"] = True
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"]["opt82SubOpt10"] = True
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"]["opt82SubOpt11"] = True
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"]["opt82SubOpt150"] = False
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"]["opt82SubOpt151"] = True
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"]["opt82SubOpt152"] = True
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["gw"] = []
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["prefix"] = ("0.0.0.0/0")
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ipStart"] = ("0.0.0.0")
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ipEnd"] = ("0.0.0.0")
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ip_range"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ip_range"][0] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ntpd"] = []
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["netbios"] = []
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["netbiosNodeType"] = "B"
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["dns"] = []
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["dns"] = []
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["failover"] = False
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["host"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["options"] = {}

        self.step.genInfo(json_data)
        validate = appliancePostBySp(RestURL.DEPLOYMENT_VALIDATE, json_data, dhcprelay)
        self.step.genInfo("%s" % validate)
        assert_true(not validate['err'])
        self.step.genInfo(json_data)
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, dhcprelay)
        self.step.genInfo(ret)

        '''
        self.seg_id = self.get_segment_id(segment="Red")
        self.Update_vrf_deployment(self.sps[0], "lan0", self.seg_id)
        self.Update_vrf_deployment(self.sps[1], "lan0", self.seg_id)
        '''

    def verifyDHCPRelayConfigurationByCLI(self, dhcprelay, session_no = 1):
        self.step.genStep("Verify that DHCP Relay is enabled on the appliance successfully")
        session = self.spsessions[session_no]
        applianceCliToShell(session)
        time.sleep(10)
        response = session.execute("ps -ef | grep dhcrelay")
        self.step.genInfo(response)

        applianceShellToCli(session)

        for i in range(self.dhcpserverip.__len__()):
            assert_true(self.dhcpserverip[i] in response)

    

    def configDHCPclient(self, tg, interfaceNO=2):
        self.step.genInfo("Configure %s eth%s with dhcp enable" % (tg['name'], interfaceNO))
        ifcfg_eth_content = tg['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-eth%s" % interfaceNO)
        # self.step.genInfo("Enable dhcp on interface!")
        # self.step.genInfo(ifcfg_eth_content)
        ifcfg_eth_content_new = []
        for line in ifcfg_eth_content.splitlines():
            if "TYPE=" in line.upper() or "DEVICE=" in line.upper() or "HWADDR=" in line.upper() or "ONBOOT" in line.upper():
                ifcfg_eth_content_new.append(line)
        ifcfg_eth_content_new.append("BOOTPROTO=dhcp")
        tg['tgsess'].execute(
            "echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth%s" % ("\r".join(ifcfg_eth_content_new), interfaceNO))
        tg['tgsess'].execute("service network restart")
        # tg['tgsess'].execute("ifdown eth%s" % interfaceNO)
        # tg['tgsess'].execute("ifup eth%s" % interfaceNO)

    def enableDHCPInterface(self, tg=None, interfaceNO=1, vlanId=99):
        self.__enableDHCPInterface(tg, interfaceNO, vlanId)

    def __enableDHCPInterface(self, tg=None, interfaceNO=1, vlanId=99):
        """
        Modify interface to enable dhcp client
        :param tg: tg connection
        :param interfaceNO: 1: eth1, 2: eth2
        :return:
        """
        ifcfg_eth_content = tg['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-eth%d" % interfaceNO)
        # self.step.genInfo("Enable dhcp on interface!")
        # self.step.genInfo(ifcfg_eth_content)
        ifcfg_eth_content_new = []
        for line in ifcfg_eth_content.splitlines():
            if "TYPE=" in line.upper() or "DEVICE=" in line.upper() or "HWADDR=" in line.upper() or "ONBOOT" in line.upper():
                if vlanId != 0 and "DEVICE=" in line.upper():
                    ifcfg_eth_content_new.append("%s.%d" % (line.strip(), vlanId))
                else:
                    ifcfg_eth_content_new.append(line)
        ifcfg_eth_content_new.append("BOOTPROTO=dhcp")
        ifcfg_eth_content_new.append("VLAN=yes")
        tg['tgsess'].execute("echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth%d.%d" % (
            "\r".join(ifcfg_eth_content_new), interfaceNO, vlanId))

    def verifyDHCPpackage(self, session, tg, interfaceNO, sessioninterface):
        self.step.genStep("Verify DHCP Relay functionality: Discover,Offer,Request,Ack")
        applianceCliToShell(session)
        session.execute("tcpdump -i %s -s 0 -w ~/111target.cap -c 300 udp and port 67 and port 68 &" % sessioninterface)
        self.configDHCPclient(tg, interfaceNO)
        restart_result = tg['tgsess'].execute("service network restart")
        # self.step.genInfo("restart_result:%s" % restart_result)
        if "[FAILED]" in restart_result:
            tg['tgsess'].execute("reboot")
            self.step.genInfo("Wait 60s, reboot %s" % tg['name'])
            time.sleep(60)
            self.tgs = createSpecificTgInfos(["offshore6-tga1", "offshore6-tgb1", "offshore6-tgc1", "offshore6-tgd1"],
                                             params_match_rule='full')
        session.execute("killall tcpdump")
        session.execute("cd ~")
        session.execute("ls")
        messResult = session.execute("tcpdump -r 111target.cap -vvv")
        applianceShellToCli(session)
        assert_true(self.requesTag in messResult)
        assert_true(self.ackTag in messResult)
        return messResult

    def verifyAssignment(self, tgsession, server, dhcprelayip, tgInterface):
        tga_mac_addr = self.getMacAddress(tg=tgsession, interface=tgInterface)
        response = ""
        tgsession['tgsess'].execute('clear')
        tgsession['tgsess'].execute('cd ~/dhtest-master')
        response = tgsession['tgsess'].execute('./dhtest -m %s -i eth%s -T 5 -V' % (tga_mac_addr, tgInterface))
        tgsession['tgsess'].execute('killall dhtest')
        # self.step.genInfo(reconfigDHCPserveronwanem2sponse)
        tag = 0
        while "DHCP offer received" not in response and tag < 3:
            tgsession['tgsess'].execute('clear')
            tgsession['tgsess'].execute('cd ~/dhtest-master')
            response = tgsession['tgsess'].execute('./dhtest -m %s -i eth%s -T 5 -V' % (tga_mac_addr, tgInterface))
            tgsession['tgsess'].execute('killall dhtest')
            tag += 1
        assert_true("DHCP offer received" in response)
        assert_true(("DHCP server  - %s" % str(server)) in response)
        if str(server) == dhcprelayip:
            pass
        else:
            assert_true(("DHCP Relay agent IP - %s" % dhcprelayip) in response)
        assert_true(("Router/gateway - %s" % dhcprelayip) in response)

    def dividePackage(self, messResult):
        # Divide by timestamp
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
        details = self.getFlowDetailRest(src_ip, dst_ip, port="67", app="Bootp-dhcp", sp=self.sps[1])['General'][
            'Route']

        self.step.genInfo(details)
        actual_tx_action = details['Tx Action']
        actual_protocol = details['Protocol']

        self.step.genInfo(
            "Verify flow details-TX Action: Actual: %s, Expected: %s." % (actual_tx_action, exp_tx_action))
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
        try:
            detailInfo1 = self.getFlowDetailRest1(src_ip, dst_ip, port1, port2, sp)
            if (appExp != ''):
                appCurr = detailInfo1["General"]["Route"]["Application"]
                self.step.genInfo('General-Route-Application: %s' % detailInfo1["General"]["Route"]["Application"])
                if (appExp in appCurr):
                    return True
        except Exception as e:
            if self.flow_flag == 10:
                raise AssertionError(e)
            else:
                self.flow_flag += 1
                time.sleep(10)

                self.verifyFlow1(src_ip, dst_ip, port1, port2, sp, appExp)

    def getFlowDetailRest1(self, src_ip, dst_ip, port1, port2, sp):
        self.step.genStep("Get flow details(src: %s, dst: %s, port1: %s, port2:%s)." % (src_ip, dst_ip, port1, port2))
        flows = applianceGetBySp(RestURL.FLOWS, sp)['flows']
        self.step.genInfo("Flows:%s" % flows)
        flow = \
            [x for x in flows if sorted([port1, port2]) == sorted([x[10], x[17]]) and sorted([src_ip, dst_ip]) == sorted(
                [x[9], x[16]])][0]
        # filter(lambda x: port in [str(x[10]), str(x[17])] and sorted([src_ip, dst_ip]) == sorted([x[9], x[16]]), flows)[0]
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

    def reclassifyFlows(self):
        self.step.genStep("Reclassify current flows.")
        list(map(lambda x: appliancePostBySp(RestURL.FLOW_RECLASSIFICATION, {"spIds": []}, x), self.sps))
        self.step.genInfo("Sleep 15 seconds.")
        time.sleep(15)

    def retoreTGConfig(self, restore=True):
        self.delTGvlan(tg=self.dhcpclient)
        self.restoreTgVlan()

    def getTG_origiConfig(self, tg, interfaceNO, tgConfig=[], getConfig=True):
        if getConfig:
            tgConfig = []
            self.step.genStep("Get tg original configuration.")
            ifcfg_eth_content = tg['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-eth%s" % interfaceNO)
            # self.step.genInfo(ifcfg_eth_content)
            for line in ifcfg_eth_content.splitlines():
                if "TYPE=" in line.upper() or "DEVICE=" in line.upper() or "HWADDR=" in line.upper() or "ONBOOT" in \
                        line.upper() or "BOOTPROTO=" in line.upper() or "IPADDR=" in line.upper() or "NETMASK=" in \
                        line.upper() or "ONBOOT=" in line.upper() or "IPV6INIT=" in line.upper() or "GATEWAY=" in line.upper():
                    tgConfig.append(line)
            return tgConfig
        else:
            tg['tgsess'].execute(
                "echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth%s" % ("\r".join(tgConfig), interfaceNO))
            tg['tgsess'].execute("service network restarts")
            # tg['tgsess'].execute("ifdown eth%s" % interfaceNO)
            # tg['tgsess'].execute("ifup eth%s" % interfaceNO)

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
        self.verifyTunnelsUpCount(self.spsessions, max_tun=3)
        self.tgs[0]['tgsess'].execute("ping %s &" % self.tgb_eth1)
        self.verifyFlow1(self.tga_eth1, self.tgb_eth1, port1=0, port2=0, sp=self.sps[1],
                         appExp="Icmp")
        self.tgs[0]['tgsess'].execute("killall ping")

    def changeDeployment(self):
        pass

    def restoreDeployment(self):
        pass

    def configLabelsOnSP(self):
        self.step.genStep('Configure Interface labels on appliances')
        for i, sess in enumerate(self.spsessions):
            script = self.sps[i]['init_script'].split('\r\n')
            create_cmd = [x for x in script if 'system router' in x and 'outbound-max-bw' in x]
            # self.step.genInfo('create_cmd are %s' % create_cmd)
            route_name_lan = [create_cmd[0].split()[2], create_cmd[1].split()[2]]
            route_name_wan = [create_cmd[2].split()[2], create_cmd[3].split()[2]]
            # rtr1-lan0, rtr2-lan1, rtr3-wan0, rtr4-wan1
            lan_ips = [create_cmd[0].split()[4], create_cmd[1].split()[4]]
            wan_ips = [create_cmd[2].split()[4], create_cmd[3].split()[4]]
            for j in range(2):
                sess.execute("system router %s ip %s label %s" % (
                    route_name_lan[j], lan_ips[j], self.lan_labels[self.drive_data['lan_labels'][1]]))

            response_tmp = sess.execute("system router %s ip %s label %s" % (
                route_name_wan[0], wan_ips[0], self.wan_labels[self.drive_data['wan_labels'][0]]))
            loop_time = 0
            while 'not a valid label' in response_tmp:
                time.sleep(20)
                loop_time = loop_time + 1
                response_tmp = sess.execute("system router %s ip %s label %s" % (
                    route_name_wan[0], wan_ips[0], self.wan_labels[self.drive_data['wan_labels'][0]]))
                if loop_time == 20:
                    self.step.genInfo("Config wan0 label failed.")
                    assert_false('not a valid label' in response_tmp)

            response_tmp = sess.execute("system router %s ip %s label %s" % (
                route_name_wan[1], wan_ips[1], self.wan_labels[self.drive_data['wan_labels'][1]]))
            loop_time = 0
            while 'not a valid label' in response_tmp:
                time.sleep(20)
                loop_time = loop_time + 1
                response_tmp = sess.execute("system router %s ip %s label %s" % (
                    route_name_wan[1], wan_ips[1], self.wan_labels[self.drive_data['wan_labels'][1]]))
                if loop_time == 20:
                    self.step.genInfo("Config wan1 label failed.")
                    assert_false('not a valid label' in response_tmp)

            sess.execute("shaper outbound wan max-bandwidth 50000")
            sess.execute("shaper inbound wan max-bandwidth 50000")
            sess.execute("system auto-subnet add-local-lan enable")
            sess.execute("system auto-subnet add-local-wan enable")

    def createTunnels(self):
        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions)
        time.sleep(10)
        self.step.genStep('Use CLI to create a underlay tunnel between appliances.')
        self.tunnel_name = []
        sessions = [self.spsessions[0], self.spsessions[1]]
        for i in range(0,len(sessions)):
            sess=sessions[i]
            hostname = re.findall(r'Hostname: (\S*)', sess.execute("show hosts"))[0]
            """
            local_ip = self.tgs[0]['app_ip'].strip() if i == 0 else self.tgs[1]['app_ip'].strip()
            remote_ip = self.tgs[1]['app_ip'].strip() if i == 0 else self.tgs[0]['app_ip'].strip()
            """
            local_ip = eval("self.sp%swan0" % str(i + 1))
            j = 1
            while j < 3:
                if j == i + 1:
                    pass
                else:
                    remote_ip = eval("self.sp%swan0" % str(j))
                    name = "%s_%s_to_%s" % (hostname, local_ip, remote_ip)
                    self.tunnel_name.append(name)
                    sess.execute("interface tunnel % s create %s %s 32 auto udp" % (name, local_ip, remote_ip))
                    sess.execute("interface tunnel %s admin up" % name)
                j += 1

    def configOverlay(self, data=""):
        # Add acl
        self.step.genStep("Add acl on both appliances.")
        for spsession in self.spsessions:
            spsession.execute('no access-list %s 10' % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)

        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        deleteTunnel(self.spsessions)
        self.delTunnelGroup()
        self.cancelBuildtunnel()
        if (data == ""):
            data = {"name": "test_relay", "match": {"acl": self.acl_name},
                    "useBackupOnBrownout": False,  # Blackout:False ; Brownout:True
                    "overlayFallbackOption": 1,  # 1-Pass through, 3-Drop
                    "bondingPolicy": 1,
                    "wanPorts": {"primary": [str(self.wan_labels[self.drive_data['wan_labels'][0]])],
                                 # ,str(self.wan_labels[self.drive_data['wan_labels'][1]])
                                 "backup": [],
                                 # "multiCrossConnect": self.multiCrossConnect
                                 },
                    "internetPolicy": {}
                    }
        self.ol_id = self.gmsrest.addOverlay(data)
        # self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        # self.step.genInfo("THE LIST OF APPLIANCES: ")
        # self.step.genInfo(json.dumps(appliances, indent=4))
        nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in ['OFFSHORE9-ECVA', 'OFFSHORE9-ECVB', 'OFFSHORE9-ECVC']]]
        self.gmsrest.addApplyOverlays(nepk=nepks_selected, overlayid=self.ol_id)

        self.step.genStep("Wait for 15 secs.")
        time.sleep(15)
        self.step.genStep(
            "Verify overlay(count:2)/underlay(count:2) tunnels are applied by overlay.")  # underlay only MPLS*2
        spsession = [self.spsessions[0], self.spsessions[1]]
        self.verifyTunnelsUpCount(spsession, max_tun=2)

    def verifyTunnelStatus(self, status):
        for i in range(30):
            self.step.genStep('Verify status is changed to "%s".' % status)
            response = getTunnelInfo(self.spsessions[0])
            if response['Oper'] == status:
                return True
            self.step.genInfo('Wait for 10 seconds.')
            time.sleep(10)
        return False

    def delTunnelGroup(self):
        if self.gms_beyond_9040 or self.beyond9030:
            self.step.genInfo(
                'Tunnel group not supported in the current appliance/GMS version hence skipping this step')
        else:
            tunnelGroup = getGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS)
            for intf in tunnelGroup:
                groupsId = intf['id']
                # self.step.genInfo("groupsId:%s" % groupsId)
                deleteGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS_ID % groupsId)

    def cancelBuildtunnel(self, tunnelGroMan="false"):
        """
        Alarm:Both Overlay Manager and Tunnel Group manager are ENABLED. You can enable one or the other. Turn off tunnel groups manager
        :return:
        """
        if self.gms_beyond_9040 or self.beyond9030:
            self.step.genInfo(
                'Tunnel group not supported in the current appliance/GMS version hence skipping this step')
        else:
            data = {
                "enable": tunnelGroMan
            }
            res = postGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS_PROPERTIES, data)
            # self.step.genInfo(res)

    def restoreDHCPConfiguration(self, configvlan=False, vlansp=""):
        self.step.genStep("Set dhcp relay on appliances to none.")
        for x in range(self.sps.__len__()):
            json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[x])
            flag = False
            self.subinterfaceNO = 0
            for i in range(2):
                if "dhcpd" in list(json_data["modeIfs"][i]["applianceIPs"][self.subinterfaceNO].keys()):
                    json_data["modeIfs"][i]["applianceIPs"][self.subinterfaceNO]["dhcpd"]["type"] = "none"
                flag = True
                index = 1
                while json_data["modeIfs"][i]["applianceIPs"].__len__() > index:
                    if "vlan" in json_data["modeIfs"][i]["applianceIPs"][index]:
                        # self.step.genInfo(json_data["modeIfs"][i]["applianceIPs"])
                        # json_data["modeIfs"][i]["applianceIPs"][index] = {}
                        del json_data["modeIfs"][i]["applianceIPs"][index]
                    else:
                        index += 1

            self.step.genInfo(json_data)
            ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[x])
            self.step.genInfo(ret)

    def reboot_appliance(self):
        self.step.genStep("Reboot appliance")
        self.spsessions[1].execute('wr m')
        self.spsessions[1].execute('reboot')
        session.waitForAppliancesToReboot([self.spsessions[1]])
        time.sleep(50)
        self.spsessions[1] = ApplianceSession(self.sps[1])



    def getTgInterfaceIP(self, tg=None, interfaceName="eth1"):
        for i in range(5):
            # self.step.genInfo(interfaceName)
            ip_content = tg['tgsess'].execute("ifconfig %s" % interfaceName)
            ips = re.findall(r'([0-9]+.[0-9]+.[0-9]+.[0-9]+)', ip_content)
            self.step.genInfo(ip_content)
            for ip in ips:
                if "255" not in ip:
                    return ip
            time.sleep(5)
        return ""

    def verifyCPUusageAndmemoryleak(self, spsession):
        # Since the BOOTP packets are flooded from the appliance, there should not be any memory leak or high CPU spike seen
        aaa = self.getTopMess(session=spsession)
        a = ' '.join(aaa[0].split())
        if self.beyond830:
            restcpu = re.findall(r'ni, (.*) id', a)[0]
            a1 = ' '.join(aaa[1].split())
            restmem = re.findall(r'total, (.*) free', a1)[0]
        else:
            restcpu = re.findall(r'ni, (.*)%id', a)[0]
            a1 = ' '.join(aaa[1].split())
            restmem = re.findall(r'used, (.*)k free,', a1)[0]

        self.step.genInfo("Wait 120s...")
        time.sleep(120)
        bbb = self.getTopMess(session=spsession)
        b = ' '.join(bbb[0].split())
        if self.beyond830:
            restcpu1 = re.findall(r'ni, (.*) id', a)[0]
            b1 = ' '.join(bbb[1].split())
            restmem1 = re.findall(r'total, (.*) free', b1)[0]
        else:
            restcpu1 = re.findall(r'ni, (.*)%id', b)[0]
            b1 = ' '.join(bbb[1].split())
            restmem1 = re.findall(r'used, (.*)k free,', b1)[0]
        assert_true(float(restcpu1) - float(restcpu) < 5)
        assert_true((float(restmem1) - float(restmem)) / float(restmem1) < 0.1)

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
            if "Cpu(s):" in line or "Mem" in line:
                messResult.append(line)
        assert_true("Cpu(s)" in messResult[0])
        return messResult

    def getAllIPonTG(self, tgsession, vlanNetwork=20):
        i = 0
        tgb_eth1Ip = self.getTgInterfaceIP(tg=tgsession)
        ipresult = [tgb_eth1Ip]
        while i < self.howmuch:
            vlanInerface = "eth1.%s" % vlanNetwork
            tgb_eth1Ip1 = self.getTgInterfaceIP(tg=tgsession, interfaceName=vlanInerface)
            assert_true(str(vlanNetwork) in tgb_eth1Ip1)
            ipresult.append(tgb_eth1Ip1)
            i = i + 1
            vlanNetwork = vlanNetwork + 1
        return ipresult

    def removeMGMTRouteOnAppliance(self):
        self.step.genStep("Remove management route for wan0.")
        data = {"mgmt": []}
        appliancePostBySp(RestURL.NETWORK_ROUTES, data, self.sps[0])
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
        tg['tgsess'].execute("service network restarts")
        # tg['tgsess'].execute("ifdown eth%s" % interfaceNO)
        # tg['tgsess'].execute("ifup eth%s" % interfaceNO)
        response = tg['tgsess'].execute("ifconfig eth%s" % interfaceNO)
        self.step.genInfo(response)

    def getMacAddress(self, tg, interface):
        tgConfig = []
        clear_tmp = tg['tgsess'].execute("")
        while clear_tmp != "":
            clear_tmp = tg['tgsess'].execute("")
            self.step.genInfo("clear_tmp:%s" % clear_tmp)

        ifcfg_eth_content = tg['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-eth%s" % interface)
        flag = 0
        while ifcfg_eth_content == "" and flag < 10:
            ifcfg_eth_content = tg['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-eth%s" % interface)
            self.step.genInfo("ifcfg_eth_content:%s" % ifcfg_eth_content)
            flag += 1
        for line in ifcfg_eth_content.splitlines():
            if "HWADDR=" in line.upper():
                line = re.findall(r'HWADDR=(.*)', line)
                tgConfig.append(line)
        return str(tgConfig[0][0])

    def restoreStaticInterfaceOnTG(self, tg=None, interfaceNO=1):
        """
        Modify interface to use static ip configuration
        :param tg: tg connection
        :param interfaceNO: 1: eth1, 2: eth2
        :return:
        """
        self.step.genStep("Change eth%s on tgb back to static ip configuration." % interfaceNO)
        tg['tgsess'].execute(
            "cp -f /etc/sysconfig/network-scripts/static-ifcfg-eth%d.bak /etc/sysconfig/network-scripts/ifcfg-eth%d" % (
            interfaceNO, interfaceNO))
        tg['tgsess'].execute('y')
        tg['tgsess'].execute("service network restart")
        # tg['tgsess'].execute("ifdown eth%s;ifup eth%s" % (interfaceNO, interfaceNO))
        ifcfg_eth_content = tg['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-eth%d" % interfaceNO)
        self.step.genInfo(ifcfg_eth_content)

    def setupDHCPServer(self, sess, ip_addr1, ip_addr2):
        self.step.genStep("Setup DHCP server and start dhcpd service.")
        dhcpConfiguration = self.getDhcpConfigurationFromIp(ip_addr1, startIp=30, endIp=100, dns=(lab_credentials.get('ip_0385')),
                                                            ntp=(lab_credentials.get('ip_0527')))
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
        sess.execute("service dhcpd start")
        ret = sess.execute("service dhcpd status")


    def stopDHCPServer(self, sess):
        self.step.genStep("Stop dhcp service.")
        sess.execute("mv -f /etc/dhcp/dhcpd.conf.bak /etc/dhcp/dhcpd.conf")
        sess.execute("service dhcpd stop")
        sess.execute("echo '' > /var/lib/dhcpd/dhcpd.leases")

    def delTGvlan(self, tg, vlanNetwork=20):
        self.step.genInfo("Delete client vlan.")
        tg_vlan_list = []
        tg_vlan_list = tg['tgsess'].execute("ls -R /etc/sysconfig/network-scripts |grep ifcfg-eth1.").splitlines()
        self.step.genInfo("tg_vlan_list:%s" % tg_vlan_list)
        if tg_vlan_list != []:
            for tgvlan in tg_vlan_list:
                rm_vlan = re.findall(r'\.\d*', tgvlan)[0]
                self.dhcpclient['tgsess'].execute("rm -rf /etc/sysconfig/network-scripts/ifcfg-eth1%s" % rm_vlan)
        """
        tg['tgsess'].execute("ifdown eth1")
        i = 0
        while i < self.howmuch+3:
            interfaceNO = 1
            vlanId = vlanNetwork
            # del vlan on tg
            tg['tgsess'].execute(
                "rm -rf /etc/sysconfig/network-scripts/ifcfg-eth%d.%d" % (interfaceNO, vlanId))
            i = i + 1
            vlanNetwork = vlanNetwork + 1
        """

    def deleteAllACLPolicies(self):
        for i, sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:
                app = 'B'
            self.step.genStep('Delete ACL policy on appliance %s' % app)
            response = sess.execute("show access-list")
            acl = re.findall(r'ACL (.*) configuration', response)
            list(map(lambda x: sess.execute("no access-list %s" % x), acl))

    def checkServerStatus(self, server):
        if server == self.tgb_eth1:
            serversession = self.tgs[1]['tgsess']
        elif server == self.wm1_eth1:
            serversession = self.wanemsession
        elif server == self.tga_eth1:
            serversession = self.tgs[0]['tgsess']
        elif server == self.tgd_eth1:
            serversession = self.tgs[3]['tgsess']

        actStatus = serversession.execute("service dhcpd status")
        self.step.genInfo("Server %s:%s" % (server, actStatus))
        return "running" in actStatus

    def upgradeSP(self, session, test_version):
        self.step.genStep("Upgrade appliance version %s using CLI." % test_version)
        if (lab_credentials.get('ip_0359')) in test_version:
            self.image_url = "http://" + self.img_srv + "/builds/releases/%s/image-%s.zip"
            self.image = test_version
        else:
            self.image = appliancehelper.getLatestImageVersion(test_version)
        image_url = self.image_url % (self.image, self.image)
        UpgradeAppliance.upgrade_func(session, self.image, image_url)

    def rebootSP(self, spsession):
        spsession.execute('config t')
        spsession.execute('write mem')
        time.sleep(2)
        spsession.execute('reboot')
        spsession.close()
        self.step.genInfo("Waiting rebooting .... ")
        time.sleep(60)
        for i in range(10):
            try:
                self.spsessions = [ApplianceSession(x) for x in self.sps]
                break
            except Exception as e:
                if i == 9:
                    assert_false(i == 9)
                self.step.genInfo(e)
                time.sleep(10)

    def getCurrentVersion(self, session):
        """
        Get current appliance version.
        """
        response = session.execute("show version")
        version = re.findall(r'VXOA ([0-9\._]+)', response)[0]
        self.step.genInfo("Current VXOA version: %s." % version)
        return version

    def checkCurrentGMSVersion(self):
        self.step.genStep("Check current Orchestrator version")
        if self.test_version_gms not in self.orig_version_gms:
            self.upgradeToSpecifiedGMSVersion(self.test_version_gms)

    def upgradeToSpecifiedGMSVersion(self, specified_version):
        self.step.genStep("Install Orchestrator with version %s using cmd." % specified_version)
        # gms = GmsTestGlobals.getGMSHost()
        cmd = "sshpass -p <set-gms-root-password> ssh root@%s /root/dailyupdate.sh -v %s >/dev/null" % (
        self.gms_host['mgmt_addr'], specified_version)
        os.system(cmd)
        assert_true(self.getGMSInstallStatus(specified_version))

    def getGMSInstallStatus(self, version):
        for i in range(10):
            self.step.genInfo("==============Try %s===============" % int(i + 1))
            self.step.genInfo("Wait for 30 seconds.")
            time.sleep(30)
            response = self.gmssession.execute("/home/gms/gms/gmsadmin status")
            self.step.genInfo(response)
            act_version = GmsTestGlobals.getGMSVersion()
            if version in act_version or "GMS Server is up and servicing requests." in response:
                return True
            else:
                continue
        return False

    def restoreTgVlan(self):
        """
        if self.clientvlan:
            self.delTGvlan(tg=self.tgs[0], vlanNetwork=self.vlanbegin)
            self.delTGvlan(tg=self.tgs[3], vlanNetwork=self.vlanbegin)
        """
        # offshore6
        self.step.genStep("Restore static ip on TG")
        # Restore tga1
        ifcfg_eth_content_new = []
        ifcfg_eth_content_new.append("TYPE=Ethernet")
        ifcfg_eth_content_new.append("DEVICE=eth1")
        ifcfg_eth_content_new.append("HWADDR=00:0c:29:a2:43:87")
        ifcfg_eth_content_new.append("BOOTPROTO=static")
        ifcfg_eth_content_new.append(("NETMASK=255.255.255.0"))
        ifcfg_eth_content_new.append(("IPADDR=" + lab_credentials.get('ip_1191')))
        ifcfg_eth_content_new.append("ONBOOT=yes")
        ifcfg_eth_content_new.append("IPV6INIT=no")
        ifcfg_eth_content_new.append("PREFIX=24")
        ifcfg_eth_content_new.append("USERCTL=no")
        ifcfg_eth_content_new.append(("GATEWAY=" + lab_credentials.get('ip_1190')))
        # self.step.genInfo(ifcfg_eth_content_new)
        self.getTG_origiConfig(tg=self.tgs[0], interfaceNO=1, tgConfig=ifcfg_eth_content_new, getConfig=False)
        restart_result = self.tgs[0]['tgsess'].execute("service network restart")
        restart_result.replace(" ", "")
        self.step.genInfo("restart_result:%s" % restart_result)
        if "FAILED" in restart_result:
            self.tgs[0]['tgsess'].execute("reboot")
            self.step.genInfo("Wait 60s, reboot tga")
            time.sleep(60)
            # self.tgs = createSpecificTgInfos(["tga", "tgb"])
            self.tgs = createSpecificTgInfos(["offshore6-tga1", "offshore6-tgb1", "offshore6-tgc1", "offshore6-tgd1"],
                                             params_match_rule='full')

        config_result = self.tgs[0]['tgsess'].execute("ifconfig eth1")
        assert_true(self.tga_eth1 in config_result)

        # Restore tgb1
        ifcfg_eth_content_new = []
        ifcfg_eth_content_new.append("TYPE=Ethernet")
        ifcfg_eth_content_new.append("DEVICE=eth1")
        ifcfg_eth_content_new.append("HWADDR=00:0c:29:c9:a6:97")
        ifcfg_eth_content_new.append("BOOTPROTO=static")
        ifcfg_eth_content_new.append(("NETMASK=255.255.255.0"))
        ifcfg_eth_content_new.append(("IPADDR=" + lab_credentials.get('ip_1207')))
        ifcfg_eth_content_new.append("ONBOOT=yes")
        ifcfg_eth_content_new.append("IPV6INIT=no")
        ifcfg_eth_content_new.append("PREFIX=24")
        ifcfg_eth_content_new.append("USERCTL=no")
        ifcfg_eth_content_new.append(("GATEWAY=" + lab_credentials.get('ip_1206')))
        # self.step.genInfo(ifcfg_eth_content_new)
        self.getTG_origiConfig(tg=self.tgs[1], interfaceNO=1, tgConfig=ifcfg_eth_content_new, getConfig=False)
        restart_result = self.tgs[1]['tgsess'].execute("service network restart")
        restart_result.replace(" ", "")
        self.step.genInfo("restart_result:%s" % restart_result)
        if "FAILED" in restart_result:
            self.tgs[1]['tgsess'].execute("reboot")
            self.step.genInfo("Wait 60s, reboot tga")
            time.sleep(60)
            # self.tgs = createSpecificTgInfos(["tga", "tgb"])
            self.tgs = createSpecificTgInfos(["offshore6-tga1", "offshore6-tgb1", "offshore6-tgc1", "offshore6-tgd1"],
                                             params_match_rule='full')
        config_result = self.tgs[1]['tgsess'].execute("ifconfig eth1")
        self.step.genInfo(config_result)
        assert_true(self.tgb_eth1 in config_result)

        # Restore tgd1
        ifcfg_eth_content_new = []
        ifcfg_eth_content_new.append("TYPE=Ethernet")
        ifcfg_eth_content_new.append("DEVICE=eth1")
        ifcfg_eth_content_new.append("HWADDR=00:0c:29:2b:95:f8")
        ifcfg_eth_content_new.append("BOOTPROTO=static")
        ifcfg_eth_content_new.append(("NETMASK=255.255.255.0"))
        ifcfg_eth_content_new.append(("IPADDR=" + lab_credentials.get('ip_1215')))
        ifcfg_eth_content_new.append("ONBOOT=yes")
        ifcfg_eth_content_new.append("IPV6INIT=no")
        ifcfg_eth_content_new.append("PREFIX=24")
        ifcfg_eth_content_new.append("USERCTL=no")
        ifcfg_eth_content_new.append(("GATEWAY=" + lab_credentials.get('ip_1214')))
        # self.step.genInfo(ifcfg_eth_content_new)
        self.getTG_origiConfig(tg=self.tgs[3], interfaceNO=1, tgConfig=ifcfg_eth_content_new, getConfig=False)
        restart_result = self.tgs[3]['tgsess'].execute("service network restart")
        restart_result.replace(" ", "")
        self.step.genInfo("restart_result:%s" % restart_result)
        if "FAILED" in restart_result:
            self.tgs[3]['tgsess'].execute("reboot")
            self.step.genInfo("Wait 60s, reboot tga")
            time.sleep(60)
            # self.tgs = createSpecificTgInfos(["tga", "tgb"])
            self.tgs = createSpecificTgInfos(["offshore6-tga1", "offshore6-tgb1", "offshore6-tgc1", "offshore6-tgd1"],
                                             params_match_rule='full')
        config_result = self.tgs[3]['tgsess'].execute("ifconfig eth1")
        self.step.genInfo(config_result)
        assert_true(self.tgd_eth1 in config_result)

        self.tgs[0]['tgsess'].execute("ip route del default")
        self.tgs[1]['tgsess'].execute("ip route del default")
        self.tgs[3]['tgsess'].execute("ip route del default")
        self.tgs[0]['tgsess'].execute("ip route add default via %s dev eth1" % self.tb_para["vxa-lan0-ip"])
        self.tgs[1]['tgsess'].execute("ip route add default via %s dev eth1" % self.tb_para["vxb-lan0-ip"])
        self.tgs[3]['tgsess'].execute("ip route add default via %s dev eth1" % self.tb_para["vxd-lan0-ip"])

    def clearFlows(self):
        self.step.genInfo("Clean flows.")
        list(map(lambda x: x.execute("active-flows reset-all"), self.spsessions))
        time.sleep(5)

    def configServer(self):
        if self.serverVXOA:
            # Server on appliance
            subneta = '.'.join(re.split(r'\.', self.dhcprelayip)[0:3])
            self.setupDHCPServerSP(self.interfaceNO, subinterfaceNO=self.subinterfaceNO,
                                   serversubnet="%s.0/24" % subneta,
                                   startip="%s.30" % subneta, endip="%s.230" % subneta, servergw=[self.dhcprelayip],
                                   session=self.dhcpserver[0])
        else:
            # ave = int((self.howmuch + 1) / len(self.dhcpserver)) + 1
            ave = int((self.howmuch + 1) / len(self.dhcpserver) + (self.howmuch + 1) % len(self.dhcpserver))
            if self.severvlan:
                vlan1 = self.vlanbegin - 1
            # Config vlan's server
            for i, server in enumerate(self.dhcpserver):
                if self.severvlan:
                    vlan2 = vlan1 + (i * ave)
                wanemsession = ""
                if server == self.tgb_eth1:
                    wanemsession = self.tgs[1]['tgsess']
                elif server == self.wm1_eth1:
                    wanemsession = self.wanemsession
                elif server == self.wm2_eth1:
                    wanemsession = self.wanemsession2
                elif server == self.tgd_eth1:
                    wanemsession = self.tgs[3]['tgsess']

                if self.severvlan:
                    self.configDHCPserveronwanem2(configFromIp=self.dhcpclient['datapath_ip'],
                                                  configRouter=self.dhcprelayip,
                                                  wanemsession=wanemsession, wanemnetw=self.dhcpserver[i],
                                                  endIp=self.endIp, configvlan=self.severvlan, vlanNetwork=vlan2,
                                                  vlannum=ave)
                else:
                    self.configDHCPserveronwanem2(configFromIp=self.dhcpclient['datapath_ip'],
                                                  configRouter=self.dhcprelayip,
                                                  wanemsession=wanemsession, wanemnetw=self.dhcpserver[i])

    def configRelay(self):
        if self.relayvlan:
            i = 0
            vlanNetwork = self.vlanbegin
            self.subinterfaceNO = 0
            self.setupDHCPRelay(self.interfaceNO, self.subinterfaceNO, self.dhcpserver, self.policy[0], enabled=True,
                                session=self.sps[0])
            while i < self.howmuch:
                # Config vlan
                command = [
                    ("system router rtr1 ip 10.%s.164.10 /24 nexthop 0.0.0.0 vlan %s") % (vlanNetwork, vlanNetwork)]
                list(map(lambda x: self.dhcprelay.execute(x), command))
                # Config DHCP Relay
                self.subinterfaceNO = i + 1
                # self.subinterfaceNO=0 is lan0, =1+ is vlan begin
                self.setupDHCPRelay(self.interfaceNO, self.subinterfaceNO, self.dhcpserver, self.policy[0],
                                    enabled=True, session=self.sps[0])
                i += 1
                vlanNetwork += 1

            self.step.genStep("Check vlan on appliance is enough")
            json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
            vxoa_vlan_list = []
            # for i in range(2):
            # Just for lan0
            for index, subinterf in enumerate(json_data["modeIfs"][0]["applianceIPs"]):
                if "vlan" in subinterf:
                    vxoa_vlan_list.append(subinterf["vlan"])

            self.step.genInfo("vxoa_vlan_list:%s" % vxoa_vlan_list)
            lost_vxoavlan = []
            i = 0
            tgvlan_exp = self.vlanbegin
            while i < self.howmuch:
                if tgvlan_exp in vxoa_vlan_list:
                    pass
                else:
                    lost_vxoavlan.append(tgvlan_exp)
                i += 1
                tgvlan_exp += 1
            self.step.genInfo("lost_vxoavlan:%s" % lost_vxoavlan)
            if lost_vxoavlan:
                self.step.genStep("Repeat config appliance vlan which lost %s" % lost_vxoavlan)
                subinterfaceNO = vxoa_vlan_list.__len__() + 1
                for lostvlan in lost_vxoavlan:
                    command = ("system router rtr1 ip 10.%s.164.10 /24 nexthop 0.0.0.0 vlan %s") % (lostvlan, lostvlan)
                    self.dhcprelay.execute(command)
                    self.setupDHCPRelay(self.interfaceNO, subinterfaceNO, self.dhcpserver, self.policy[0],
                                        enabled=True, session=self.sps[0])
                    subinterfaceNO += 1
        else:
            self.setupDHCPRelay(self.interfaceNO, self.subinterfaceNO, self.dhcpserver, self.policy_choice,
                                enabled=True, session=self.dhcprelay)

    def configClient(self):
        if self.clientvlan:
            # Config vlan
            i = 0
            vlanNetwork = self.vlanbegin
            while i < self.howmuch:
                # Config VLAN on tg
                self.dhcpclient['tgsess'].execute("ifdown eth1")
                self.__enableDHCPInterface(tg=self.dhcpclient, interfaceNO=1, vlanId=vlanNetwork)
                i += 1
                vlanNetwork += 1
            self.step.genStep("Check tg vlan completed")
            tg_vlan_list = self.dhcpclient['tgsess'].execute(
                "ls -R /etc/sysconfig/network-scripts |grep ifcfg-eth1.").splitlines()
            self.step.genInfo("tg_vlan_list:%s" % tg_vlan_list)
            lost_tgvlan = []
            i = 0
            tgvlan_exp = self.vlanbegin
            while i < self.howmuch:
                if "ifcfg-eth1." + str(tgvlan_exp) in tg_vlan_list:
                    pass
                    # int(re.findall(r'\.\d*', tgvlan)[0].replace(".",""))
                else:
                    lost_tgvlan.append(tgvlan_exp)
                i += 1
                tgvlan_exp += 1
            self.step.genInfo("lost_tgvlan:%s" % lost_tgvlan)
            if lost_tgvlan:
                self.step.genStep("Repeat config tg vlan which lost %s" % lost_tgvlan)
                for lostvlan in lost_tgvlan:
                    self.__enableDHCPInterface(tg=self.dhcpclient, interfaceNO=1, vlanId=lostvlan)
        else:
            self.dhcpclient['tgsess'].execute("ifdown eth1")
            self.configDHCPclient(tg=self.dhcpclient, interfaceNO=1)

    def verifyIpAllocation(self):
        if self.clientvlan:
            ave = int((self.howmuch + 1) / len(self.dhcpserver) + (self.howmuch + 1) % len(self.dhcpserver))
            self.ipresult = self.getAllIPonTG(tgsession=self.dhcpclient, vlanNetwork=self.vlanbegin)
            self.step.genInfo("Get vlan ip from tga:%s" % self.ipresult)

            for i, server in enumerate(self.dhcpserver):
                vlan2 = self.vlanbegin + (i * ave)
                serversession = self.dhcpserver[i]
                j = 0
                vlanNetwork = vlan2
                if j < ave:
                    tgInterface = "1.%s" % vlanNetwork
                    vlanrelayip = self.dhcprelayip.replace("10.%s.164" % re.split(r'\.', self.dhcprelayip)[1],
                                                           "10.%s.164" % vlanNetwork)
                    self.verifyAssignment(tgsession=self.tgs[0], server=serversession, dhcprelayip=vlanrelayip,
                                          tgInterface=tgInterface)
                    j = j + 1
                    vlanNetwork = vlanNetwork + 1
        else:
            tg_eth1Ip = self.getTgInterfaceIP(tg=self.dhcpclient)
            self.step.genInfo("Get vlan ip from tga:%s" % tg_eth1Ip)
            self.ipresult = [tg_eth1Ip]

    def serverAdd(self):
        pass

    def relayAdd(self):
        pass

    def clientAdd(self):
        pass

    def before(self):
        pass

    def after(self):
        pass

    def teardownBefore(self):
        pass

    def systemVxoaDhcpRelayTemp1(self):
        """
        Step:
        1.Configure mgmt route <redacted-ip> on ECVA
        2.Configure overlay, and send flow from tga1 to tgb1 make sure link is fine
        3.Configure server, and add route on Wanem1, make the flow can reach appliance vlan network
        4.Configure vlan on ECVA lan0(maximum 20), and configure relay
        5.Configure client, and verify ip address assignment
        :return:
        """
        self.stopDHCPServer(self.wanemsession)
        self.stopDHCPServer(self.tgs[0]['tgsess'])
        self.stopDHCPServer(self.tgs[1]['tgsess'])
        self.stopDHCPServer(self.tgs[3]['tgsess'])
        # self.restoreDeployment()
        self.before()
        # Configure mgmt route
        self.addMGMTRouteOnAppliance(spsession=self.spsessions[0])
        # Config overlay
        self.configLabelsOnSP()
        self.configOverlay()
        # Check connection is good
        self.dhcpclient['tgsess'].execute("ping %s &" % self.tgb_eth1)
        self.verifyFlow1(self.tga_eth1, self.tgb_eth1, port1=0, port2=0, sp=self.sps[0], appExp="Icmp")
        self.dhcpclient['tgsess'].execute("killall ping")

        self.step.genStep("Config server...")
        self.configServer()
        for i in range(6):
            if self.checkServerStatus(self.dhcpserver[0]):
                break
            else:
                self.configServer()
                assert_true(i < 5)
        self.serverAdd()

        self.step.genStep("Config relay/vlan on appliance...")
        self.configRelay()
        self.verifyDHCPRelayConfigurationByCLI(session=self.spsessions[0])
        self.relayAdd()

        self.step.genStep("Config client...")
        self.configClient()
        self.clientAdd()

        # Verify all ip address assignment is successful
        messResult = self.verifyDHCPpackage(session=self.spsessions[0], tg=self.dhcpclient,
                                            interfaceNO=self.tgInterface,
                                            sessioninterface="lan0")
        # assert_true(self.discoverTag in messResult)  # Repeat getting ip, won't send discover
        # assert_true(self.offerTag in messResult)

        # clearAllTgInfos(self.tgs)
        # self.tgs = createSpecificTgInfos(["offshore6-tga1", "offshore6-tgb1", "offshore6-tgc1", "offshore6-tgd1"],params_match_rule='full')
        if self.clientvlan:
            ave = int((self.howmuch + 1) / len(self.dhcpserver) + (self.howmuch + 1) % len(self.dhcpserver))
            self.ipresult = self.getAllIPonTG(tgsession=self.dhcpclient, vlanNetwork=self.vlanbegin)
            self.step.genInfo("Get vlan ip from tga:%s" % self.ipresult)

            for i, server in enumerate(self.dhcpserver):
                vlan2 = self.vlanbegin + (i * ave)
                serversession = self.dhcpserver[i]
                j = 0
                vlanNetwork = vlan2
                if j < ave:
                    tgInterface = "1.%s" % vlanNetwork
                    vlanrelayip = self.dhcprelayip.replace("10.%s.164" % re.split(r'\.', self.dhcprelayip)[1],
                                                           "10.%s.164" % vlanNetwork)
                    self.verifyAssignment(tgsession=self.tgs[0], server=serversession, dhcprelayip=vlanrelayip,
                                          tgInterface=tgInterface)
                    j = j + 1
                    vlanNetwork = vlanNetwork + 1
        else:
            tg_eth1Ip = self.getTgInterfaceIP(tg=self.dhcpclient)
            self.step.genInfo("Get vlan ip from tga:%s" % tg_eth1Ip)
            self.ipresult = [tg_eth1Ip]
        self.after()

    def systemVxoaDhcpRelayTemp2(self):
        # Config vlan on TG, VXOA
        self.stopDHCPServer(self.wanemsession)
        self.stopDHCPServer(self.tgs[0]['tgsess'])
        self.stopDHCPServer(self.tgs[1]['tgsess'])
        self.stopDHCPServer(self.tgs[3]['tgsess'])
        self.restoreDeployment()
        # Configure mgmt route
        self.addMGMTRouteOnAppliance(spsession=self.spsessions[0])
        # Config overlay
        self.configLabelsOnSP()
        self.configOverlay()
        # Check connection is good
        self.dhcpclient['tgsess'].execute("ping %s &" % self.tgb_eth1)
        self.verifyFlow1(self.tga_eth1, self.tgb_eth1, port1=0, port2=0, sp=self.sps[0], appExp="Icmp")
        self.dhcpclient['tgsess'].execute("killall ping")

        self.step.genInfo("Config relay and tg vlan...")
        i = 0
        vlanNetwork = self.vlanbegin
        self.subinterfaceNO = 0
        # Config server on SP1 lan0
        subneta = '.'.join(re.split(r'\.', self.dhcprelayip)[0:3])
        self.setupDHCPServerSP(self.interfaceNO, subinterfaceNO=0, serversubnet="%s.0/24" % subneta,
                               startip="%s.30" % subneta, endip="%s.230" % subneta, servergw=[self.dhcprelayip],
                               session=self.sps[0])

        # self.setupDHCPRelay(self.interfaceNO, self.subinterfaceNO, self.dhcpserver, self.policy[0], enabled=True,session=self.sps[0])
        while i < self.howmuch:
            # Config relay on ECVA
            vlanrelayip = self.dhcprelayip.replace("%s.%s.%s" % (re.split(r'\.', self.dhcprelayip)[0],
                                                                 re.split(r'\.', self.dhcprelayip)[1],
                                                                 re.split(r'\.', self.dhcprelayip)[2]),
                                                   "%s.%s.%s" % (re.split(r'\.', self.dhcprelayip)[0],
                                                                 vlanNetwork,
                                                                 re.split(r'\.', self.dhcprelayip)[2]))
            command = [("system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan %s") % (vlanrelayip, vlanNetwork)]
            list(map(lambda x: self.spsessions[0].execute(x), command))
            # Config VLAN on tga
            self.dhcpclient['tgsess'].execute("ifdown eth1")
            self.__enableDHCPInterface(tg=self.dhcpclient, interfaceNO=1, vlanId=vlanNetwork)
            # Config DHCP Relay on SP1
            self.subinterfaceNO = i + 1
            # self.subinterfaceNO=0 is lan0, =1+ is vlan begin
            self.setupDHCPRelay(self.interfaceNO, self.subinterfaceNO, self.dhcpserver, self.policy[0], enabled=True,
                                session=self.sps[0])
            i = i + 1
            vlanNetwork = vlanNetwork + 1
        self.verifyDHCPRelayConfigurationByCLI(session=self.spsessions[0])

        # Config server on tgb,tgd
        # self.ave = int((self.howmuch) / len(self.dhcpserver))
        self.ave = int((self.howmuch + 1) / len(self.dhcpserver) + (self.howmuch + 1) % len(self.dhcpserver))
        vlan1 = self.vlanbegin
        for i, server in enumerate(self.dhcpserver):
            vlan2 = vlan1 + (i * self.ave)
            wanemsession = ""
            if server == self.tgb_eth1:
                wanemsession = self.tgs[1]['tgsess']
            elif server == self.wm1_eth1:
                wanemsession = self.wanemsession
            elif server == self.wm2_eth1:
                wanemsession = self.wanemsession2
            elif server == self.tga_eth1:
                wanemsession = self.tgs[0]['tgsess']
            elif server == self.tgd_eth1:
                wanemsession = self.tgs[3]['tgsess']
            self.configDHCPserveronwanem2(configFromIp=self.tga_eth1, configRouter=self.dhcprelayip,
                                          wanemsession=wanemsession, wanemnetw=self.dhcpserver[i],
                                          endIp=230, configvlan=True, vlanNetwork=vlan2, vlannum=self.ave)

        messResult = self.verifyDHCPpackage(session=self.spsessions[0], tg=self.dhcpclient,
                                            interfaceNO=self.tgInterface, sessioninterface="lan0")
        assert_true(self.discoverTag in messResult)
        assert_true(self.offerTag in messResult)

        # Verify all vlan get ip on tga
        self.ipresult = self.getAllIPonTG(tgsession=self.dhcpclient, vlanNetwork=self.vlanbegin)
        self.step.genInfo("Get vlan ip from tga:%s" % self.ipresult)

    def tearDown(self):
        # if self.beyond9010:
        # self.disable_vrf()
        self.teardownBefore()
        self.step.genStep('Restore settings.')
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        #deleteTunnel(self.spsessions)
        self.step.genInfo("Restore deployment for appliance.")
        #self.removeMGMTRouteOnAppliance()
        #self.subinterfaceNO = 0

        #clearAllTgInfos(self.tgs)
        self.tgs = createSpecificTgInfos(["offshore9-tga", "offshore9-tga2", "offshore9-tgb", "offshore9-tgc"],
                                         params_match_rule='full')
        #self.retoreTGConfig()
        self.restoreDeployment()
        self.restoreDHCPConfiguration()  # Bug:49169  1.self.restoreInterfaces(self.spsessions, self.sps) 2.self.restoreDHCPConfiguration()
        # self.restoreInterfaces(self.spsessions, self.sps)
        self.stopDHCPServer(self.dhcpserver['tgsess'])
        list(map(lambda x: x.close(), self.spsessions))
        #clearAllTgInfos(self.tgs)

        """
        try:

        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        """

