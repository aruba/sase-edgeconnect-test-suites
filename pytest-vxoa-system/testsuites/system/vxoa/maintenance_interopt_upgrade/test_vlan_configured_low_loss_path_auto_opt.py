import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
import UpgradeAppliance
import appliancehelper

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade_inline,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestVlanConfiguredLowLossPathAutoOpt
]
class TestVlanConfiguredLowLossPathAutoOpt(TestCase):
    """
    vxoa-4320:TC#14_VLAN Configured With Low Loss Path & Auto Optimization
    author: ytan
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        self.skip_errors = True

    # Overload the 'init' method to initialize appliance variable
    def init_sps(self):
        self.spa = "a"
        self.spb = "b"

    def __getCurrentVersion(self, spsession):
        """
        Get current appliance version.
        """
        response = spsession.execute("show version")
        version = re.findall(r'VXOA ([0-9\._]+)', response)[0]
        self.step.genInfo("Current version: %s." % version)
        return version

    def installAppliance(self, version):
        self.image_url = "http://hq-img-srv/builds/releases/%s/image-%s.zip"
        image_url = self.image_url % (version, version)
        self.__update_image_cli(image_url)

    def configureDeloyment(self):
        ips = [[self.tb_para["SP1_APPIP"], self.tb_para["WANEM_DPIP1"], self.tb_para["SP3_APPIP"], self.tb_para["WANEM2_DPIP1"], self.tb_para["vxa-lan0-ip"], self.tb_para["vxa-lan1-ip"]],
               [self.tb_para["SP2_APPIP"], self.tb_para["WANEM_DPIP2"], self.tb_para["SP4_APPIP"], self.tb_para["WANEM2_DPIP2"], self.tb_para["vxb-lan0-ip"], self.tb_para["vxb-lan1-ip"]]]
        for i in range(len(ips)):
            json_data = {
              "sysConfig": {
                "mode": "router",
                "bonding": False,
                "tenG": False,
                "maxBW": 4000,
                "useMgmt0": False,
                "propagateLinkDown": False,
                "singleBridge": False,
                "inline": True
              },
              "modeIfs": [
                {
                  "devNum": "rtr0",
                  "ifName": "wan0",
                  "applianceIPs": [
                    {
                      "ip": ips[i][0],
                      "mask": 24,
                      "subif": "0",
                      "wanNexthop": ips[i][1],
                      "wanSide": True,
                      "maxBW": {"outbound": "2000"},
                      "lanSide": False,
                      "dhcp": False,
                      "harden": False
                    }
                  ]
                },
                {
                  "devNum": "rtr1",
                  "ifName": "wan1",
                  "applianceIPs": [
                    {
                      "ip": ips[i][2],
                      "mask": 24,
                      "subif": "0",
                      "wanNexthop": ips[i][3],
                      "wanSide": True,
                      "maxBW": {"outbound": "2000"},
                      "lanSide": False,
                      "dhcp": False,
                      "harden": False
                    }
                  ]
                },
                {
                  "devNum": "rtr2",
                  "ifName": "lan0",
                  "applianceIPs": [
                    {
                      "ip": ips[i][4],
                      "mask": 24,
                      "subif": "0",
                      "wanNexthop": "",
                      "wanSide": False,
                      "lanSide": True,
                      "dhcp": False,
                      "harden": False
                    }
                  ]
                },
                {
                  "devNum": "rtr3",
                  "ifName": "lan1",
                  "applianceIPs": [
                    {
                      "ip": ips[i][5],
                      "mask": 24,
                      "subif": "0",
                      "wanNexthop": "",
                      "wanSide": False,
                      "lanSide": True,
                      "dhcp": False,
                      "harden": False
                    }
                  ]
                }
              ],
              "dpRoutes": []
            }
            ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[i])
            self.step.genInfo(ret)

        self.__reboot_appliance()

        list(map(lambda x: x.close(), self.spsessions))
        self.spsessions = [ApplianceSession(x) for x in self.sps]

    def __verifyFlow(self):
        """
        Send and verify TCP flow .
        """
        configLocalSubnetsSharing(self.spsessions[0], status="enable", side='both')
        configLocalSubnetsSharing(self.spsessions[1], status="enable", side='both')
        time.sleep(10)
        loop_times = 0
        for port in self.app_ports.values():
            self.step.genInfo(self.spsessions[0].execute("tunbug c23"))

            self.step.genStep("Start traffic testing.")
            self.tgs[1]["tgsess"].execute("nohup tcpperf -s %d &" % port)
            time.sleep(5)
            self.tgs[0]["tgsess"].execute("nohup tcpperf -c %s %d -i 1 -e 100000000000 -r 5000000 &" % (self.tb_para["TG2_DPIP"], port))
            self.tgs[0]["tgsess"].execute("nohup tcpperf -c %s %d -i 2 -e 100000000000 -r 5000000 &" % (self.tb_para["TG4_DPIP"], port))

            self.step.genStep("Sleep 60 seconds to start new traffic.")
            time.sleep(60)
            self.tgs[0]["tgsess"].execute("nohup tcpperf -c %s %d -i 3 -e 100000000000 -r 5000000 &" % (self.tb_para["TG2_DPIP"], port))
            self.tgs[0]["tgsess"].execute("nohup tcpperf -c %s %d -i 4 -e 100000000000 -r 5000000 &" % (self.tb_para["TG4_DPIP"], port))

            self.step.genStep("Sleep 5 seconds for flow to go into stable.")
            time.sleep(5)

            self.step.genStep("Verify flow count.")
            flows = self.fCli.getFlows(self.spsessions[0], [str(port)])
            tunnels = []
            for i in range(len(flows["Flows"])):
                if flows["Flows"][i]["tunnel"] not in tunnels:
                    tunnels.append(flows["Flows"][i]["tunnel"])

            while (sorted(tunnels) != sorted([self.tunnels[1][0]])):
                self.tgs[0]["tgsess"].execute("killall -9  tcpperf")
                if loop_times > 100:
                    break
                time.sleep(5)
                self.tgs[0]["tgsess"].execute("nohup tcpperf -c %s %d -i 1 -e 100000000000 -r 5000000 &" % (self.tb_para["TG2_DPIP"], port))
                self.tgs[0]["tgsess"].execute("nohup tcpperf -c %s %d -i 2 -e 100000000000 -r 5000000 &" % (self.tb_para["TG4_DPIP"], port))
                time.sleep(10)
                self.tgs[0]["tgsess"].execute("nohup tcpperf -c %s %d -i 3 -e 100000000000 -r 5000000 &" % (self.tb_para["TG2_DPIP"], port))
                self.tgs[0]["tgsess"].execute("nohup tcpperf -c %s %d -i 4 -e 100000000000 -r 5000000 &" % (self.tb_para["TG4_DPIP"], port))
                tunnels = []
                flows = self.fCli.getFlows(self.spsessions[0], [str(port)])
                loop_times += 1
                for i in range(len(flows["Flows"])):
                    if flows["Flows"][i]["tunnel"] not in tunnels:
                        tunnels.append(flows["Flows"][i]["tunnel"])

            if loop_times < 100:
                #time.sleep(60 * 15)
                self.step.genStep("Stop traffic until no flow exists.")
                self.tgs[0]["tgsess"].execute("killall -9  tcpperf")
                self.spsessions[0].execute("active-flows reset-all")
                #self.step.genInfo(self.spsessions[0].execute("tunbug c23"))

                time.sleep(10)
                assert_true(self.fCli.verifyFlowsCount(self.spsessions[0], 0, ports=[str(port)]))

                self.step.genStep("Start new traffic testing.")
                self.tgs[0]["tgsess"].execute("nohup tcpperf -c %s %d -e 100000000000 -r 5000000 &" % (self.tb_para["TG4_DPIP"], port))

                self.step.genStep("Sleep 5 seconds for flow to go into stable.")
                time.sleep(5)

                self.step.genStep("Verify flow count.")
                for port in self.app_ports.values():
                    assert_true(self.fCli.verifyFlowsCount(self.spsessions[0], 1, ports=[str(port)]))
                    flows = self.fCli.getFlows(self.spsessions[0], [str(port)])
                    assert_true(flows["Flows"][0]["tunnel"] == self.tunnels[1][0])

        self.step.genStep("Stop traffic.")
        abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
        time.sleep(2)

    def __configRules(self):
        """
        Configure ACL, Route Policy, Optimization Policy, QoS Policy rules using CLI.
        """
        for i in range(2):
            self.step.genInfo("Add ACL.")
            deleteRoutePolicies(self.spsessions[i])
            self.spsessions[i].execute("no access-list %s" % self.acl_name)
            self.spsessions[i].execute("access-list %s 10 permit protocol ip any-ipv4 any-ipv4 app cvs" % self.acl_name)

            self.step.genInfo("Add Route Policy.")
            self.spsessions[i].execute("route-map %s %s match acl %s" % (self.map_name, self.priority, self.acl_name))
            self.spsessions[i].execute("route-map %s %s set auto-opt-low-loss if-down pass-through" % (self.map_name, self.priority))

            self.step.genInfo("Write memory.")
            self.spsessions[i].execute("write memory")
    
    def __verifyRules(self):
        """
        Verify configured ACL, Route Policy still exist.
        """
        self.step.genInfo("Verify ACL rule exists.")
        response = self.spsessions[0].execute("show access-list %s" % self.acl_name)
        assert_true(self.acl_name in response)
        self.step.genInfo("Verify Route Policy exists.")
        response = self.spsessions[0].execute("show route-map %s %s" % (self.map_name, self.priority))
        assert_true(self.acl_name in response)

        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.init_sps()
        # Nodes info for both appliances
        self.sps = [dict(ApMgmGlobals.getApplianceByIndex(self.spa)), dict(ApMgmGlobals.getApplianceByIndex(self.spb))]
        # CLI Sessions for both appliances
        self.tb = GmsTestGlobals.getTestbed().name
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.wanemsession = createWanemCliSession(0)
        self.tCli = TunnelsCli()
        self.fCli = FlowsCli()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.wanIPs = []
        self.vlanids = [self.tb_para['SP1_VLANID'], self.tb_para['SP3_VLANID']]
        self.app_ports = {"cvs": 2401}
        self.acl_name = genRandomChar('alphabet', 8)
        self.map_name = "map1"
        self.priority = str(random.randint(1, 1000))
        self.orig_version = ApMgmGlobals.getApVer()
        self.image_url = "http://mi3/builds/latest/image-%s.img"
        self.tgs = createSpecificTgInfos(["tga", "tgb"])
        self.init()

        self.beyond82 = compareApplianceVersion(ApplianceSession(ApMgmGlobals.getAppliance()), '8.2')
        self.beyond83 = compareApplianceVersion(ApplianceSession(ApMgmGlobals.getAppliance()), '8.3')
        if self.beyond83:
            self.step.genInfo("Current version is 8.3, So change to 8.1/8.2 > 8.3")
            self.prev_version = ['8.1', '8.2']
            self.next_version = [self.orig_version, self.orig_version]
        elif self.beyond82:
            self.step.genInfo("Current version is 8.2, So change to 8.0/8.1 > 8.2")
            self.prev_version = ['8.0', '8.1']
            self.next_version = [self.orig_version, self.orig_version]
        else:
            self.prev_version = ['8.0']
            self.next_version = ['8.1']


    def __configureVlan(self, spsession, vips, nexthops, vlans):
        for i in range(len(vips)):
            spsession.execute("system router rtr%d ip %s /24 nexthop %s vlan %s" % (i+3, vips[i], nexthops[i], vlans[i]))
            spsession.execute("system router rtr%d ip %s outbound-max-bw 1000" % (i+3, vips[i]))

    def __configureVlan73(self, spsession, interfaces, vips, nexthops,vids):
        for i in range(len(vips)):
            cmds = ["interface wan%d.%s create" % (interfaces[i], vids[i]),
                    "no interface wan%d.%s dhcp" % (interfaces[i], vids[i]),
                    "interface wan%d.%s display" % (interfaces[i], vids[i]),
                    "interface wan%d.%s ip address %s /24 nexthop %s" %(interfaces[i], vids[i], vips[i], nexthops[i]),
                    "no interface wan%d.%s ipv6 dhcp" % (interfaces[i], vids[i]),
                    "interface wan%d.%s mtu 1500" % (interfaces[i], vids[i]),
                    "no interface wan%d.%s shutdown" % (interfaces[i], vids[i]),
                    "interface wan%d.%s speed-duplex auto/auto" % (interfaces[i], vids[i]),
                    "interface wan%d.%s wan-if" % (interfaces[i], vids[i])]
            for cmd in cmds:
                spsession.execute(cmd)
            spsession.execute("wr m")

    def test_VlanConfiguredLowLossPathAutoOpt(self):
        for i in range(len(self.prev_version)):
            self.mx_version = self.prev_version[i]
            self.nx_version = self.next_version[i]

            self.step.genStep("Start to testing from %s to %s......" % (self.mx_version, self.nx_version))

            self.step.genStep("Install Mx on spa/spb.")
            if not self.__getCurrentVersion(self.spsessions[0]).startswith(self.mx_version) or not self.__getCurrentVersion(self.spsessions[1]).startswith(self.mx_version):
                latest_release_version = appliancehelper.getLatestReleaseImageVersion(self.mx_version)
                self.installAppliance(latest_release_version)

                self.__reboot_appliance()

                list(map(lambda x: x.close(), self.spsessions))
                self.spsessions = [ApplianceSession(x) for x in self.sps]

                self.step.genStep("Verify appliance is installed correctly.")
                assert_true(latest_release_version in self.__getCurrentVersion(self.spsessions[0]))

            # self.step.genStep("Carry out 'reboot empty-db' on the appliances")
            try:
                self.spsessions[0].execute('reboot empty-db')
                self.spsessions[1].execute('reboot empty-db')
            except Exception as e:
                self.step.genWarning("Exception: %s" % e)
            finally:
                session.waitForAppliancesToReboot(self.spsessions)

            time.sleep(30)

            list(map(lambda x: x.close(), self.spsessions))
            self.spsessions = [ApplianceSession(x) for x in self.sps]

            if self.mx_version.startswith("7.3"):
                cmds = [x for x in self.tgs[0]['init_script'].split('\r\n') if x.startswith('hostname') or x.startswith(
                    'interface') or x.startswith('license') or x.startswith(
                    'web') or x.startswith('no')]
                list(map(lambda x: self.spsessions[0].execute(x), cmds))

                cmds = [x for x in self.tgs[1]['init_script'].split('\r\n') if x.startswith('hostname') or x.startswith(
                    'interface') or x.startswith('license') or x.startswith(
                    'web') or x.startswith('no')]
                list(map(lambda x: self.spsessions[1].execute(x), cmds))
            else:
                cmds = self.sps[0]['init_script'].split('\r\n')
                list(map(lambda x: self.spsessions[0].execute(x), cmds))

                cmds = self.sps[1]['init_script'].split('\r\n')
                list(map(lambda x: self.spsessions[1].execute(x), cmds))

            for spsession in self.spsessions:
                spsession.execute('wr m')
                spsession.execute('reboot')

            result = session.waitForAppliancesToReboot(self.spsessions, unreachableTimeout=300, rebootTimeout=300)
            time.sleep(10)
            list(map(lambda x: x.close(), self.spsessions))
            self.spsessions = [ApplianceSession(x) for x in self.sps]
            self.step.genStep("Configure the appliances in Inline Router Mode")

            #Run on dual inline-router mode
            if self.mx_version.startswith("7.3"):
                self.configureDeloyment()

            vid1 = self.tb_para['SP1_VLANID']
            vid2 = self.tb_para['SP3_VLANID']

            vip1 = self.tb_para['SP1_VLANIP']
            vnh1 = re.findall(r'.*\.', vip1)[0] + '1'
            vip2 = self.tb_para['SP3_VLANIP']
            vnh2 = re.findall(r'.*\.', vip2)[0] + '1'
            if self.mx_version.startswith("7.3"):
                self.__configureVlan73(self.spsessions[0],[0,1], [vip1, vip2], [vnh1, vnh2], [vid1, vid2])
            else:
                self.step.genStep("Create VLAN and Sub-Interface on each interface")
                self.__configureVlan(self.spsessions[0], [vip1, vip2], [vnh1, vnh2], [vid1, vid2])

            self.step.genStep("Create tunnels between the two appliances on Wan0/Wan1 interfaces")
            self.wanIPs = [[self.tb_para['SP1_APPIP'], self.tb_para['SP2_APPIP']],
                           [self.tb_para['SP3_APPIP'], self.tb_para['SP4_APPIP']]]

            deleteTunnel(self.spsessions)
            self.tunnels = []
            for i, wanIP in enumerate(self.wanIPs):
                tunnel_a = "%s_to_%s_%s" % (self.sps[0]['name'], self.sps[1]['name'], i)
                tunnel_b = "%s_to_%s_%s" % (self.sps[1]['name'], self.sps[0]['name'], i)
                self.tunnels.append([tunnel_a, tunnel_b])
                self.spsessions[0].execute("interface tunnel %s create %s %s 32 auto udp" % (tunnel_a, wanIP[0], wanIP[1]))
                self.spsessions[0].execute("interface tunnel %s admin up" % tunnel_a)
                self.spsessions[1].execute("interface tunnel %s create %s %s 32 auto udp" % (tunnel_b, wanIP[1], wanIP[0]))
                self.spsessions[1].execute("interface tunnel %s admin up" % tunnel_b)

            self.step.genStep("Verify tunnel(s) is up.")
            for tunnel in self.tunnels:
                assert_true(self.tCli.verifyTunnelUp(self.spsessions[0], tunnel[0]))

            self.step.genInfo("Sleep 15 seconds.")
            time.sleep(15)

            self.step.genStep("Configure match criteria of ACL")
            self.sp_version = getApplianceVersion(self.spsessions[0])
            self.step.genStep('Get spa version: %s' % self.sp_version)

            self.step.genStep("Confgure Default Path & Auto Optimization")
            self.__configRules()

            self.step.genStep("Confgure Wanem loss.")
            self.__cfgWanDelayLoss(self.wanemsession, "4096000 4096000 0 10", "4096000 4096000 0 10")

            self.step.genStep("Traffic runs fine and verify that traffic takes the default path")
            self.__verifyFlow()

            self.step.genStep("Upgrade the appliances to version Nx")
            self.image = appliancehelper.getLatestImageVersion(self.nx_version)

            location = "http://hq-img-srv/builds/latest/image-%s.img" % self.image
            self.__update_image_cli(location)

            self.__reboot_appliance()

            list(map(lambda x: x.close(), self.spsessions))
            self.spsessions = [ApplianceSession(x) for x in self.sps]

            self.step.genStep("Verify appliance is installed correctly.")
            assert_true(self.nx_version in self.__getCurrentVersion(self.spsessions[0]))
            assert_true(self.nx_version in self.__getCurrentVersion(self.spsessions[1]))

            self.step.genStep("Verify that all the interfaces show after upgrade correctly, and the tunnels are up")
            response = self.spsessions[0].execute("show interface wan0.%s" % self.tb_para['SP1_VLANID'])
            assert_true(self.tb_para['SP1_VLANIP'] in response)
            response = self.spsessions[0].execute("show interface wan1.%s" % self.tb_para['SP3_VLANID'])
            assert_true(self.tb_para['SP3_VLANIP'] in response)

            for tunnel in self.tunnels:
                assert_true(self.tCli.verifyTunnelUp(self.spsessions[0], tunnel[0]))

            self.__verifyRules()

            if self.mx_version.startswith("7.3"):
                self.__configBW()

            self.step.genStep("Verify that traffic flow as per the above mentioned criteria")
            self.__verifyFlow()

    def __configBW(self):
        cmds = [x for x in self.spsessions[0].execute('show running-config').splitlines() if 'system router' in x and "wan" in x and "outbound-max-bw" in x]
        for i in range(len(cmds)):
            self.spsessions[0].execute('%s 2000' % ' '.join(cmds[i].split()[:6]))

    def __update_image_cli(self, location):
        retVal = 0
        # image boot next
        self.spsessions[0].execute('boot system next')
        self.spsessions[1].execute('boot system next')
        time.sleep(5)

        cliCmd = 'image install {}'.format(location)
        cliRet = self.spsessions[0].execute(cliCmd)
        # check if the image "in progress"
        if "in progress" in cliRet:
            self.step.genStep('Download and Install in progress')

        cliRet = self.spsessions[1].execute(cliCmd)
        # check if the image "in progress"
        if "in progress" in cliRet:
            self.step.genStep('Download and Install in progress')

        self.step.genStep('Wait 15 seconds to check if download is happening')
        time.sleep(5)
        # Fixme, test should stop if no Download is detected as if image name is wrong
        cnt = 0
        while cnt < 20:
            cliRet = self.spsessions[0].execute('show image status')
            cnt += 1
            if '100%' in cliRet:
                if cnt > 0:
                    self.step.genStep('Download done')
                    retVal += 1
                break
            else:
                self.step.genStep('Download status check attempt {0}'.format(cnt))
            time.sleep(10)
        time.sleep(20)

        return retVal

    def __cfgWanDelayLoss(self, wanemsession, eth1_cfg, eth2_cfg):
        """
        wanemsession: cli session to wanem
        eth1_cfg, eth2_cfg: "'In Rate' 'Out Rate' 'Delay' 'Loss'", e.g. "20000 20000 0 0"
        """

        version = wanemsession.execute("cat /etc/redhat-release|awk '{print $3}'")
        # old: labtools:/export/home/sqa/tools
        # new: sponges1:/sqa/tools
        config_string = ""

        if eth1_cfg == "" and eth2_cfg == "":
            wanemsession.execute('rmmod kwanem')
            return

        if eth1_cfg == "" and eth2_cfg != "":
            logging.info("Need to config eth2: %s" % eth2_cfg)
            config_string = 'echo -ne "eth2 %s\n" > config' % eth2_cfg

        if eth1_cfg != "":
            logging.info("Need to config eth1: %s" % eth1_cfg)
            config_string = 'echo -ne "eth1 %s' % eth1_cfg

        if eth1_cfg != "" and eth2_cfg == "":
            config_string += '\n" > config'

        if eth2_cfg != "" and eth1_cfg != "":
            logging.info("Need to config eth2: %s" % eth2_cfg)
            config_string += '\neth2 %s\n" > config' % eth2_cfg

        cmds = ['mkdir /tools', 'mount -o vers=3 sponges1:/sqa/tools/x86_64/linux/redhat/fedora%s/tools /tools' % version,
                'cp /tools/lib/kwanem.FC%s.ko /root' % version, 'cd /root', 'insmod kwanem.FC%s.ko' % version,
                config_string, 'cat config > /proc/kwanem/config',
                'umount /tools', 'rm -rf /tools config kwanem.FC%s.ko' % version, 'cat /proc/kwanem/config_adapters']
        for cmd in cmds:
            logging.info('Execute cmd: %s' % cmd)
            ret = wanemsession.execute(cmd)
            logging.info('Response: %s' % ret)

    def __reboot_appliance(self):
        # reboot
        self.spsessions[0].execute('wr m')
        self.spsessions[0].execute('reboot')
        self.spsessions[1].execute('wr m')
        self.spsessions[1].execute('reboot')
        session.waitForAppliancesToReboot(self.spsessions)
        time.sleep(50)

    def tearDown(self):
        try:
            #self.step.genStep('Restore all appliances to the original version.')
            #UpgradeAppliance.main(['', '-t', self.tb, '-b', self.orig_version])
            self.wanemsession.execute('rmmod kwanem')
            abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
            self.tgs[0]["tgsess"].execute("killall -9  ping")
            list(map(lambda x: x.close(), self.spsessions))
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass
