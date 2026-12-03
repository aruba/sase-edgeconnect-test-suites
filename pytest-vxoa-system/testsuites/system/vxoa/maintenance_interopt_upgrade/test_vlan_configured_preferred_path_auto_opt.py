import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
import UpgradeAppliance
import appliancehelper

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestVlanConfiguredPreferredPathAutoOpt
]
class TestVlanConfiguredPreferredPathAutoOpt(TestCase):
    """
    vxoa-4408:TC#16_VLAN Configured With Preferred Path & Auto Optimization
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

    def __installImage(self):
        """
        Upgrade appliance with specific image version using CLI.
        """
        self.step.genInfo("Image '%s' will be installed." % self.image)
        self.step.genInfo(self.spsessions[0].execute("image upgrade http://mi3/builds/latest/image-%s.img" % self.image))
        time.sleep(5)
        self.step.genInfo(self.spsessions[1].execute("image upgrade http://mi3/builds/latest/image-%s.img" % self.image))

    def __verifyFlow(self):
        """
        Send and verify TCP flow .
        """
        configLocalSubnetsSharing(self.spsessions[0], status="enable", side='both')
        configLocalSubnetsSharing(self.spsessions[1], status="enable", side='both')
        time.sleep(10)
        loop_times = 0
        for port in self.app_ports.values():
            self.step.genStep("Start traffic testing.")
            self.tgs[1]["tgsess"].execute("nohup tcpperf -s %d &" % port)
            time.sleep(5)
            self.tgs[0]["tgsess"].execute("nohup tcpperf -c %s %d -i 1 -e 100000000000 -r 5000000 &" % (self.tb_para["TG2_DPIP"], port))
            self.tgs[0]["tgsess"].execute("nohup tcpperf -c %s %d -i 2 -e 100000000000 -r 5000000 &" % (self.tb_para["TG4_DPIP"], port))

            self.step.genStep("Sleep 5 seconds for flow to go into stable.")
            time.sleep(5)

            self.step.genStep("Verify flow count.")
            flows = self.fCli.getFlows(self.spsessions[0], [str(port)])
            for i in range(len(flows["Flows"])):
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
            self.spsessions[i].execute("route-map %s %s set tunnel %s if-down pass-through" % (self.map_name, self.priority, self.tunnels[1][0]))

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
        self.tCli = TunnelsCli()
        self.fCli = FlowsCli()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.wanIPs = []
        self.app_ports = {"cvs": 2401}
        self.acl_name = genRandomChar('alphabet', 8)
        self.map_name = "map1"
        self.priority = str(random.randint(1, 1000))
        self.orig_version = ApMgmGlobals.getApVer()
        self.image_url = "http://mi3/builds/latest/image-%s.img"
        self.tgs = createSpecificTgInfos(["tga", "tgb"])
        self.skip_errors = True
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
            spsession.execute("interface bvi%d:%s ip address %s /24 nexthop %s" % (i, vlans[i], vips[i], nexthops[i]))
            spsession.execute("interface bvi%d outbound-max-bw 2000" % (i))

    def __configureVlan73(self, spsession, interfaces, vips, nexthops,vids):
        for i in range(len(vips)):
            cmds = ["interface bvi%d.%s create" % (interfaces[i], vids[i]),
                    "no interface bvi%d.%s dhcp" % (interfaces[i], vids[i]),
                    "interface bvi%d.%s display" % (interfaces[i], vids[i]),
                    "interface bvi%d.%s ip address %s /24 nexthop %s" %(interfaces[i], vids[i], vips[i], nexthops[i]),
                    "no interface bvi%d.%s ipv6 dhcp" % (interfaces[i], vids[i]),
                    "interface bvi%d.%s mtu 1500" % (interfaces[i], vids[i]),
                    "no interface bvi%d.%s shutdown" % (interfaces[i], vids[i]),
                    "interface bvi%d.%s speed-duplex auto/auto" % (interfaces[i], vids[i]),
                    "interface bvi%d.%s wan-if" % (interfaces[i], vids[i])]
            for cmd in cmds:
                spsession.execute(cmd)
            spsession.execute("wr m")

    def installAppliance(self, version):
        self.image_url = "http://hq-img-srv/builds/releases/%s/image-%s.zip"
        image_url = self.image_url % (version, version)
        self.__update_image_cli(image_url)
        self.__reboot_appliance()
        list(map(lambda x: x.close, self.spsessions))
        self.spsessions = [ApplianceSession(x) for x in self.sps]

    def test_VlanConfiguredPreferredPathAutoOpt(self):
        for i in range(len(self.prev_version)):
            self.mx_version = self.prev_version[i]
            self.nx_version = self.next_version[i]

            self.step.genStep("Start to testing from %s to %s......" % (self.mx_version, self.nx_version))

            self.step.genStep("Install Mx on spa/spb.")
            if not self.__getCurrentVersion(self.spsessions[0]).startswith(self.mx_version) or not self.__getCurrentVersion(self.spsessions[1]).startswith(self.mx_version):
                latest_release_version = appliancehelper.getLatestReleaseImageVersion(self.mx_version)
                self.installAppliance(latest_release_version)

                self.step.genStep("Verify appliance is installed correctly.")

                assert_true(latest_release_version in self.__getCurrentVersion(self.spsessions[0]))

                list(map(lambda x: x.close(), self.spsessions))
                self.spsessions = [ApplianceSession(x) for x in self.sps]

            # self.step.genStep("Carry out 'reboot empty-db' on the appliances")
            try:
                self.spsessions[0].execute('reboot empty-db')
            except Exception as e:
                self.step.genWarning("Exception: %s" % e)
            finally:
                result = session.waitForAppliancesToReboot([self.spsessions[0]], unreachableTimeout=300, rebootTimeout=300)
                time.sleep(10)
                self.spsessions[0].close()
                self.spsessions[0] = ApplianceSession(self.sps[0])
                if not result:
                    self.step.genInfo("Reboot empty-db on spa was failed.")
                assert_true(result)

            try:
                self.spsessions[1].execute('reboot empty-db')
            except Exception as e:
                self.step.genWarning("Exception: %s" % e)
            finally:
                result = session.waitForAppliancesToReboot([self.spsessions[1]], unreachableTimeout=300, rebootTimeout=300)
                time.sleep(10)
                self.spsessions[1].close()
                self.spsessions[1] = ApplianceSession(self.sps[1])
                if not result:
                    self.step.genInfo("Reboot empty-db on spb was failed.")
                assert_true(result)

            cmds = [x for x in self.sps[0]['init_script'].split('\r\n') if x.startswith('system') or x.startswith('hostname') or x.startswith(
                'interface') or x.startswith('iflabel') or x.startswith('license') or x.startswith(
                'web') or x.startswith('no')]
            list(map(lambda x: self.spsessions[0].execute(x), cmds))

            cmds = [x for x in self.sps[1]['init_script'].split('\r\n') if x.startswith('system') or x.startswith('hostname') or x.startswith(
                'interface') or x.startswith('iflabel') or x.startswith('license') or x.startswith(
                'web') or x.startswith('no')]
            list(map(lambda x: self.spsessions[1].execute(x), cmds))

            list(map(lambda x: self.spsessions[0].execute(x), ["no interface lan1 shutdown", "no interface wan1 shutdown"]))
            list(map(lambda x: self.spsessions[1].execute(x), ["no interface lan1 shutdown", "no interface wan1 shutdown"]))

            for spsession in self.spsessions:
                spsession.execute('wr m')
                spsession.execute('reboot')

            result = session.waitForAppliancesToReboot(self.spsessions, unreachableTimeout=300, rebootTimeout=300)
            time.sleep(10)
            list(map(lambda x: x.close(), self.spsessions))
            self.spsessions = [ApplianceSession(x) for x in self.sps]
            self.step.genStep("Configure the appliances in Inline Router Mode")
            #Run on dual inline-router mode

            vid1 = "100"
            vid2 = "200"

            vip1 = (lab_credentials.get('ip_3033'))
            vnh1 = re.findall(r'.*\.', vip1)[0] + '1'
            vip2 = (lab_credentials.get('ip_3039'))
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
            response = self.spsessions[0].execute("show interface bvi0.%s" % vid1)
            assert_true(vid1 in response)
            response = self.spsessions[0].execute("show interface bvi1.%s" % vid2)
            assert_true(vid2 in response)

            for tunnel in self.tunnels:
                assert_true(self.tCli.verifyTunnelUp(self.spsessions[0], tunnel[0]))

            self.__verifyRules()

            self.step.genStep("Verify that traffic flow as per the above mentioned criteria")
            self.__verifyFlow()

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
            abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
            list(map(lambda x: x.close(), self.spsessions))
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass
