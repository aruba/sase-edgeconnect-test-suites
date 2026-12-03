import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.system_dhcp_server,
    pytest.mark.test_verify_dhcp_server_vxoa_reboot_and_load_config_tunnel_up_again
]
class TestVerifyDhcpServerRebootLoadConfigTunnelUpAgain(DhcpHelpers, FlowsHelpers, TestCase):
    """
    VXOA-52585: After rebooting, VXOA should load the config and WAN0 get IP address, tunnel up again.
		Keyword:DHCP Server
    author: zdai
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']

        self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in ['a', 'b']]
        self.sp_name = [x['name'].upper() for x in self.sps]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # self.tgs = createSpecificTgInfos(["systest3-tga", "systest3-tgb"], params_match_rule='full')
        self.tgs = createAllTgInfos()
        self.wanemsession = createWanemCliSession(0)

        self.wm1_eth1 = self.tb_para["WANEM_DPIP1"]
        self.wm1_eth2 = self.tb_para["WANEM_DPIP2"]

        self.sp1wan0 = self.tb_para["SP1_APPIP"]
        self.sp1wan1 = self.tb_para["SP3_APPIP"]
        self.sp1lan0 = self.tb_para["SP1_LAN0"]
        # self.sp1lan1 = self.tb_para["vxa-lan1-ip"]

        self.sp2wan0 = self.tb_para["SP2_APPIP"]
        self.sp2wan1 = self.tb_para["SP4_APPIP"]

        self.tga_eth1 = self.tb_para["TG1_DPIP"]
        self.tgb_eth1 = self.tb_para["TG2_DPIP"]

        self.src_sess = self.tgs[0]['tgsess']
        self.dst_sess = self.tgs[1]['tgsess']

        self.subinterfaceNO = 0
        self.gmsrest = GmsRest()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()

        self.passthrough = "pass-through"
        self.acl_name = "AnyTraffic"

        self.dhcpserver = [self.wm1_eth1]
        self.mg_subnet = "%s0.0" % re.findall(r'\d+\.\d+\.', self.wm1_eth1)[0]
        self.beyond830 = compareApplianceVersion(self.spsessions[0], "8.3.0")

        # self.sys_mode = 'router-inline'
        self.gms_version = GmsTestGlobals.getGMSVersion()
        self.ori_data = ""

    def __enableOverlayManager(self):
        manager_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        manager_data['enable'] = True
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)

    def __enableSubnetSharingAndAddLocal(self):
        subents = {"auto_subnet":{"self":True,"add_local_lan":True,"add_local_wan":True}}
        list(map(lambda x: appliancePostByIndex(RestURL.SYSTEM, subents, x), self.sp_name))

    def addOverlays(self):
        ol_business = {'name': "test_ol",
                       'wanPorts': {"primary": ["1"], "backup": ["2"]},
                       'boostTraffic': True,
                       'zoneId': 0,
                       'overlayFallbackOption': '1',
                       'internetPolicy': {"policyList": ["local_breakout", "backhaul_via_overlay"],
                                          "localBreakout": {"primary": ["1"], "backup": []}},
                       'match': {
                           "overlayAcl": "{\"data\":{\"Overlay_test_ol\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.gmsrest.delOverlays()
        overlayid = self.gmsrest.addOverlay(ol_business)
        # appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        # nepks_selected = map(lambda x: x['nePk'],filter(lambda x: x['hostName'] in ['SYSTEST3-VXA', 'SYSTEST3-VXB'], appliances))
        self.gmsrest.addApplyOverlays(overlayid=overlayid)
        # self.gmsrest.addApplyOverlays(nepk=None, overlayid=overlayid)
        self.verifyTunnelsUpCount([self.spsessions[0]], max_tun=3)

    def restoreLabels(self):
        for num, sess in enumerate(self.spsessions):
            cmds = [x for x in self.sps[num]['init_script'].split('\r\n') if "label" in x]
            list(map(lambda x: sess.execute(x), cmds))
            sess.execute('write memory')

    def __disableIpsla(self):
        manager_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        manager_data['enableIpslaRuleOrchestration'] = False
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)

    def sendTraffic(self):
        """
        Send icmp, tcp, udp traffic
        """
        self.step.genStep("Send ping traffic, src: %s, dst: %s." % (self.src_ip, self.dst_ip))
        self.src_sess.execute("nohup ping %s > /dev/null &" % self.dst_ip)
        time.sleep(5)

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

    def __configDHCPserveronwanem(self, configFromIp="", configRouter="", wanemsession="", wanemnetw="", endIp=100, forWan = False):
        self.step.genStep("Setup DHCP server on wanem and start dhcpd service.")
        i = 0
        straaa = ""
        vlanlist = []

        dhcpConfiguration = self.getDhcpConfigurationFromIp(ip=configFromIp, endIp=endIp, router=configRouter)
        ccc = [
            "subnet %s netmask %s {\nrange %s %s;\noption subnet-mask %s;\noption broadcast-address %s;\noption routers %s;\noption domain-name-servers %s;\noption ntp-servers %s;\ndefault-lease-time %s;\nmax-lease-time %s;\n}\n"
            % (dhcpConfiguration['dhcp_subnet'], dhcpConfiguration['dhcp_netmask'],
               dhcpConfiguration['dhcp_range_from'], dhcpConfiguration['dhcp_range_to'],
               dhcpConfiguration['dhcp_subnet_mask'], dhcpConfiguration['dhcp_boardcast'],
               dhcpConfiguration['dhcp_router'], dhcpConfiguration['dhcp_dns'], dhcpConfiguration['dhcp_ntp'],
               dhcpConfiguration['dhcp_default_lease_time'], dhcpConfiguration['dhcp_max_lease_time'])]
        # self.step.genInfo("ccc:%s" % ccc)
        straaa = straaa + str(ccc[0])

        if forWan:
            configure_content = (
                    "ddns-update-style interim;\n"
                    "ignore client-updates;\n"
                    "%s" % straaa
            )
        else:
            configure_content = (
                    "ddns-update-style interim;\n"
                    "ignore client-updates;\n"
                    "%s"
                    "subnet %s.0 netmask %s {\n"
                    "}\n"
                    % (straaa, '.'.join(re.split(r'\.', wanemnetw)[0:3]), dhcpConfiguration['dhcp_netmask']
                       )
            )
        #self.step.genInfo("Config server1:%s" % configure_content)
        wanemsession.execute("mv -f /etc/dhcpd.conf /etc/dhcpd.conf.bak")
        wanemsession.execute("echo '%s' > /etc/dhcpd.conf" % configure_content)
        wanemsession.execute("echo '%s' > /etc/dhcp/dhcpd.conf" % configure_content)
        wanemsession.execute("service dhcpd restart")

    def stopDHCPServer(self, sess):
        self.step.genStep("Stop dhcp service.")
        # sess.execute("mv -f /etc/dhcpd/dhcpd.conf.bak /etc/dhcpd/dhcpd.conf")
        sess.execute("service dhcpd stop")

    def removeDHCPServer(self, sess):
        sess.execute("mv -f /etc/dhcpd/dhcpd.conf.bak /etc/dhcpd/dhcpd.conf")

    def startDHCPServer(self, sess):
        self.step.genStep("Start dhcp service.")
        sess.execute("service dhcpd start")

    def getTopMess(self, session):
        tmp = ""
        i = 0
        while tmp == "" and i < 3:
            applianceCliToShell(session)
            time.sleep(3)
            session.execute("top -n 1|grep tunneld > ~/111.txt")
            session.execute("q")
            # session.execute("killall top")
            tmp = session.execute("cat ~/111.txt")
            applianceShellToCli(session)
            i += 1
        return tmp

    def test_verify_dhcp_server_vxoa_reboot_and_load_config_tunnel_up_again(self):
        self.step.genStep("Enable Overlay Manager.")
        self.__enableOverlayManager()
        self.step.genStep("Enable subnet sharing and add local subnets.")
        self.__enableSubnetSharingAndAddLocal()
        self.step.genStep("Restore labels.")
        self.restoreLabels()

        self.stopDHCPServer(self.wanemsession)
        self.stopDHCPServer(self.tgs[1]['tgsess'])
        # Configure mgmt route
        # self.addMGMTRouteOnAppliance(spsession=self.spsessions[0])
        self.spsessions[0].execute("ip route %s /16 %s wan0 50 0.0.0.0" % (self.mg_subnet, self.wm1_eth1))

        # Check connection is good
        self.src_sess.execute("ping %s &" % self.tgb_eth1)
        self.verifyFlow1(self.tga_eth1, self.tgb_eth1, port1=0, port2=0, sp=self.sps[0], appExp="Icmp")
        self.src_sess.execute("killall ping")
        self.__configDHCPserveronwanem(configFromIp=self.sp1wan0, configRouter=self.wm1_eth1,
                                       wanemsession=self.wanemsession, wanemnetw=self.dhcpserver[0], endIp=230,
                                       forWan=True)
        self.step.genStep("Remove the ip address/next hop on the wan0 interface of ecv_A.")
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.ori_data = json_data
        for x, tmp in enumerate(json_data["modeIfs"]):
            if tmp["ifName"] == "wan0":
                tmp["applianceIPs"][0]["ip"] = "0.0.0.0"
                tmp["applianceIPs"][0]["mask"] = 0
                tmp["applianceIPs"][0]["wanNexthop"] = "0.0.0.0"
                tmp["applianceIPs"][0]["dhcp"] = True
                tmp["applianceIPs"][0]["intf_mode"] = 'dhcpv4'
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[0])
        subneta = '.'.join(re.split(r'\.', self.dhcpserver[0])[0:3])
        self.spsessions[0].execute("interface wan0 shut")
        time.sleep(3)
        self.spsessions[0].execute("no interface wan0 shut")
        for loop in range(5):
            try:
                applianceCliToShell(self.spsessions[0])
                self.spa_wan0_dhcp = self.getInterfaceIp(interfaceName="wan0", session=self.spsessions[0])
                applianceShellToCli(self.spsessions[0])
                assert_true(subneta in self.spa_wan0_dhcp)
                break
            except Exception as e:
                self.step.genInfo(e)
                time.sleep(20)
        assert_true(subneta in self.spa_wan0_dhcp)
        # 1.We build a tunnel on wan0 using DHCP. Make sure tunnel is up. Save config.
        self.step.genStep("Add Overlay...")
        self.addOverlays()
        self.step.genStep("Disable ipsla.")
        self.__disableIpsla()

        # 2.Turn off DHCP server.
        self.stopDHCPServer(self.wanemsession)

        self.step.genStep("Reboot the box, Box should boot up and load the config.")
        if loop == 2:
            self.spsessions[0].execute("reboot")
            self.step.genInfo("Waiting 30s rebooting...")
            time.sleep(30)
            for i in range(5):
                try:
                    self.sps[0] = ApMgmGlobals.getApplianceByIndex('a')
                    self.spb_session = ApplianceSession(self.sps[0])
                    self.spsessions[0] = ApplianceSession(self.sps[0])

                    applianceCliToShell(self.spsessions[0])
                    self.spa_wan0_dhcp = self.getInterfaceIp(interfaceName="wan0", session=self.spsessions[0])
                    applianceShellToCli(self.spsessions[0])
                    assert_true(subneta in self.spa_wan0_dhcp)
                    time.sleep(30)
                    break
                except Exception as e:
                    self.step.genInfo("Exception:%s" % e)
                    self.step.genInfo("Sleep 10s, try again.")
                    time.sleep(10)
            if i == 5:
                raise Exception(e)

        self.step.genStep("Start the DHCP server after waiting for 5 minutes after tunneld is ready.")
        self.getTopMess(session=self.spsessions[0])
        self.step.genInfo("Sleep 5 mins.")
        time.sleep(300)
        self.wanemsession.execute("service dhcpd start")

        self.step.genStep("Tunnel should come up.")
        self.verifyTunnelsUpCount([self.spsessions[0]], max_tun=3)
        applianceCliToShell(self.spsessions[0])
        self.spa_wan0_dhcp = self.getInterfaceIp(interfaceName="wan0", session=self.spsessions[0])
        applianceShellToCli(self.spsessions[0])
        assert_true(subneta in self.spa_wan0_dhcp)

    def removeMGMTRouteOnAppliance(self):
        self.step.genStep("Remove management route on appliance.")
        data = {"mgmt":[]}
        list(map(lambda x: appliancePostBySp(RestURL.NETWORK_ROUTES, data, x), self.sps))

    def restoreDHCPConfiguration(self):
        self.spsessions[0].execute("no system router rtr3")
        cmds = [x for x in self.sps[0]['init_script'].split('\r\n') if "rtr3" in x]
        list(map(lambda x: self.spsessions[0].execute(x), cmds))
        self.spsessions[0].execute('write memory')
        applianceCliToShell(self.spsessions[0])
        spa_wan0 = self.getInterfaceIp(interfaceName="wan0", session=self.spsessions[0])
        applianceShellToCli(self.spsessions[0])
        assert_equal(spa_wan0, self.sp1wan0)

    def tearDown(self):
        if self.src_sess != None and self.dst_sess != None:
            self.src_sess.execute("killall ping")
            list(map(lambda x: x.close(), [self.src_sess, self.dst_sess]))
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        deleteTunnel(self.spsessions)
        self.removeMGMTRouteOnAppliance()
        # self.subinterfaceNO = 0
        # clearAllTgInfos(self.tgs)
        self.tgs = createSpecificTgInfos(["tga", "tgb"])  # offshore2-tgb
        # self.retoreTGConfig()
        self.restoreDHCPConfiguration()
        self.removeDHCPServer(self.wanemsession)
        self.stopDHCPServer(self.wanemsession)
        list(map(lambda x: x.close(), self.spsessions))
        clearAllTgInfos(self.tgs)
