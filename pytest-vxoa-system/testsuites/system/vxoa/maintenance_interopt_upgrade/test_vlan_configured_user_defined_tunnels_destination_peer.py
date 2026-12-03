import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
import UpgradeAppliance
import appliancehelper

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade_peer,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestVlanConfiguredUserDefinedTunnelDestinationPeer
]
class TestVlanConfiguredUserDefinedTunnelDestinationPeer(TestCase):
    """
    vxoa-4494:TC#18_VLAN Configured With User Defined Tunnel & Destination is a Peer
    author: ytan
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        self.skip_errors = True

    # Overload the 'init' method to initialize appliance variable
    def init_sps(self):
        self.spa = "a"
        self.spb = "b"
        self.spc = "c"

    def __getCurrentVersion(self, spsession):
        """
        Get current appliance version.
        """
        response = spsession.execute("show version")
        version = re.findall(r'ECOS ([0-9\._]+)', response)[0]
        self.step.genInfo("Current version: %s." % version)
        return version

    def __verifyFlow(self):
        """
        Send and verify TCP flow .
        """
        configLocalSubnetsSharing(self.spsessions[0], status="enable", side='both')
        configLocalSubnetsSharing(self.spsessions[1], status="enable", side='both')
        time.sleep(10)
        for i in range(10):
            for port in self.app_ports.values():
                self.step.genStep("Start traffic testing.")
                self.tgs[2]["tgsess"].execute("nohup tcpperf -s %d &" % port)
                time.sleep(5)
                self.tgs[0]["tgsess"].execute("nohup tcpperf -c %s %d -i 1 -e 100000000000 -r 5000000 &" % (self.tb_para["tgb-eth1"], port))

                self.step.genStep("Sleep 5 seconds for flow to go into stable.")
                time.sleep(5)

                self.step.genStep("Verify flow count.")
                flows = self.fCli.getFlows(self.spsessions[0], [str(port)])
                for i in range(len(flows["Flows"])):
                    if flows["Flows"][0]["tunnel"] == self.tunnels[0][0]:
                        abortSendTrafficsByTcpPerf(self.tgs[2], self.tgs[0])
                        return

                self.step.genStep("Stop traffic.")
                abortSendTrafficsByTcpPerf(self.tgs[2], self.tgs[0])
                time.sleep(2)
        assert_true(False, "Try send traffic 10 times and failed!")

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

            self.step.genInfo("Write memory.")
            self.spsessions[i].execute("write memory")
        self.spsessions[0].execute("route-map %s %s set tunnel %s if-down pass-through" % (self.map_name, self.priority, self.tunnels[0][0]))
        self.spsessions[1].execute("route-map %s %s set tunnel %s if-down pass-through" % (self.map_name, self.priority, self.tunnels[2][0]))
    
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

    def __configTunnels(self):
        # On both appliances spa and spb, create tunnel for wan
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions)
        for num, sess in enumerate(self.spsessions):
            self.step.genStep("Create tunnels on appliance %s." % self.sp_names[num])
            for tn in self.tunnels:
                if tn[-1] == num:
                    sess.execute("interface tunnel %s create %s %s 32 auto gre" % (tn[0], tn[1], tn[2]))
                    sess.execute("interface tunnel %s ipsec enable" % tn[0])
                    sess.execute("interface tunnel %s admin up" % tn[0])
        # Tunnels are created and up/active
        for num, sess in enumerate(self.spsessions):
            exp_tn = 2 if num == 0 else 1
            self.step.genStep("Verify %s tunnels are created and up/active on %s." % (exp_tn, self.sp_names[num]))
            count = 0
            for j in range(10):
                response = sess.execute("show tunnel summary")
                count = response.count("Up - Active")
                self.step.genInfo("%s tunnels are created and up/active." % count)
                if count == exp_tn:
                    break
                time.sleep(10)
            assert_equal(count, exp_tn)

        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.init_sps()
        self.tb = GmsTestGlobals.getTestbed().name
        self.sp_names = ['offshore3-vxa', 'offshore3-vxb', 'offshore3-vxb2']
        self.sps = []
        for name in self.sp_names:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tCli = TunnelsCli()
        self.fCli = FlowsCli()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.app_ports = {"cvs": 2401}
        self.acl_name = genRandomChar('alphabet', 8)
        self.map_name = "map1"
        self.priority = str(random.randint(1, 1000))
        self.orig_version = ApMgmGlobals.getApVer()
        self.image_url = "http://mi3/builds/latest/image-%s.img"
        self.tg_names = ['offshore3-tga2', 'offshore3-tga', 'offshore3-tgb']
        self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        self.components = ApMgmGlobals.getTestbed().testbed['components']
        self.spa_wan = self.tb_para['vxa-wan0-ip']
        self.spb_wan = self.tb_para['vxb-wan0-ip']
        self.spc_wan = self.tb_para['vxb2-wan0-ip']
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['a_b', self.spa_wan, self.spb_wan, 0],
            ['a_b2', self.spa_wan, self.spc_wan, 0],
            ['b_a', self.spb_wan, self.spa_wan, 1],
            ['b2_a', self.spc_wan, self.spa_wan, 2],
        ]
        self.other_app = 'no'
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

    def installAppliance(self, version):
        self.image_url = "http://hq-img-srv/builds/releases/%s/image-%s.zip"
        for i in range(3):
            self.step.genStep("Start to install on %s." % self.sp_names[i])
            image_url = self.image_url % (version, version)
            self.__upgrade_func(self.spsessions[i], image_url)

        self.spsessions = [ApplianceSession(x) for x in self.sps]

    def __upgrade_func(self, app_session, image_url):
        """ Upgrade Appliance

        :param app_session:
        :param latest_build:
        :param image_url:
        :return:
        """
        resp = app_session.execute("image install " + image_url)
        if "Download/Install is in progress" in resp:
            # now poll for completion
            start = time.time()
            while True:
                resp = app_session.execute("show image status")
                if "The image file is not found" in resp:
                    logger.info("Unable to find image file at url: " + image_url)
                    return

                if "Installed the boot image successfully" in resp:
                    time.sleep(5)
                    app_session.execute("boot system next")
                    app_session.execute("write memory", timeout=50)

                    app_session.execute('reboot noconfirm')
                    session.waitForAppliancesToReboot([app_session], unreachableTimeout=300,
                                                                       rebootTimeout=300)
                    app_session.close()
                    time.sleep(100)
                    return
                else:
                    time.sleep(10)
                    if (time.time() - start) > 600:
                        logger.info("Timed out downloading image from url:" + image_url + " last resp: " + resp)
                        return

        else:
            logger.info("Unable to download image from url: " + image_url)
            return

        logger.info(app_session.session['mgmt_addr'] + ": Image upgraded successfully from url:" + image_url)

    def test_VlanConfiguredUserDefinedTunnelDestinationPeer(self):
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
            for i in range(3):
                try:
                    self.spsessions[i].execute('reboot empty-db')
                except Exception as e:
                    self.step.genWarning("Exception: %s" % e)
                finally:
                    self.spsessions[i].close()

            session.waitForAppliancesToReboot(self.spsessions, unreachableTimeout=300, rebootTimeout=300)
            time.sleep(200)
            self.spsessions = [ApplianceSession(x) for x in self.sps]

            for i in range(3):
                list(map(lambda x: self.spsessions[i].execute(x), self.sps[i]['init_script'].split('\r\n')))

                if self.mx_version.startswith("7.3") or self.mx_version.startswith("8.0"):
                    if self.sps[i]['name'] == "offshore3-vxa":
                        list(map(lambda x: self.spsessions[i].execute(x),
                            self.components['offshore3-1-73-80']['init_script'].split('\r\n')))
                    if self.sps[i]['name'] == "offshore3-vxa2":
                        list(map(lambda x: self.spsessions[i].execute(x),
                            self.components['offshore3-2-73-80']['init_script'].split('\r\n')))
                    if self.sps[i]['name'] == "offshore3-vxb":
                        list(map(lambda x: self.spsessions[i].execute(x),
                            self.components['offshore3-3-73-80']['init_script'].split('\r\n')))
                    if self.sps[i]['name'] == "offshore3-vxb2":
                        list(map(lambda x: self.spsessions[i].execute(x),
                            self.components['offshore3-4-73-80']['init_script'].split('\r\n')))

            for spsession in self.spsessions:
                spsession.execute('wr m')
                spsession.execute('reboot')

            session.waitForAppliancesToReboot(self.spsessions, unreachableTimeout=300, rebootTimeout=300)
            time.sleep(50)
            list(map(lambda x: x.close(), self.spsessions))
            self.spsessions = [ApplianceSession(x) for x in self.sps]
            self.step.genStep("Configure the appliances in Inline Router Mode")
            #Run on dual inline-router mode

            self.step.genStep("Create tunnels between the two appliances on Wan0/Wan1 interfaces")

            self.__configTunnels()

            self.step.genInfo("Sleep 15 seconds.")
            time.sleep(15)

            self.step.genStep("Configure match criteria of ACL")
            self.sp_version = getApplianceVersion(self.spsessions[0])
            self.step.genStep('Get spa version: %s' % self.sp_version)

            self.step.genStep("Confgure Default Path & Auto Optimization")
            self.__configRules()

            self.step.genStep("Traffic runs fine and verify that traffic takes the default path")
            self.__verifyFlow()

            if self.beyond83:
                for sp, sess in enumerate(self.spsessions):
                    self.step.genInfo("Before upgrade, show ip route on %s" % self.sp_names[sp])
                    sess.execute("show ip route")
                    sess.execute("interface mgmt1 shutdown")

            self.step.genStep("Upgrade the appliances to version Nx")
            self.image = appliancehelper.getLatestImageVersion(self.nx_version)

            location = "http://hq-img-srv/builds/latest/image-%s.img" % self.image
            self.__update_image_cli(location)

            self.__reboot_appliance()

            list(map(lambda x: x.close(), self.spsessions))
            self.spsessions = [ApplianceSession(x) for x in self.sps]

            if self.beyond83:
                for sp, sess in enumerate(self.spsessions):
                    self.step.genInfo("After upgrade, show ip route on %s" % self.sp_names[sp])
                    sess.execute("show ip route")
                    sess.execute("no interface mgmt1 shutdown")

            self.step.genStep("Verify appliance is installed correctly.")
            assert_true(self.nx_version in self.__getCurrentVersion(self.spsessions[0]))
            assert_true(self.nx_version in self.__getCurrentVersion(self.spsessions[1]))
            assert_true(self.nx_version in self.__getCurrentVersion(self.spsessions[2]))

            self.step.genStep("Verify that all the interfaces show after upgrade correctly, and the tunnels are up")
            for num, sess in enumerate(self.spsessions):
                exp_tn = 2 if num == 0 else 1
                self.step.genStep("Verify %s tunnels are created and up/active on %s." % (exp_tn, self.sp_names[num]))
                count = 0
                for j in range(10):
                    response = sess.execute("show tunnel summary")
                    count = response.count("Up - ")
                    self.step.genInfo("%s tunnels are created and up/active." % count)
                    if count == exp_tn:
                        break
                    time.sleep(10)
                assert_equal(count, exp_tn)

            self.__verifyRules()

            self.step.genStep("Verify that traffic flow as per the above mentioned criteria")
            self.__verifyFlow()

    def __update_image_cli(self, location):
        retVal = 0
        # image boot next
        self.spsessions[0].execute('boot system next')
        self.spsessions[1].execute('boot system next')
        self.spsessions[2].execute('boot system next')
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

        cliRet = self.spsessions[2].execute(cliCmd)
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

        while cnt < 20:
            cliRet = self.spsessions[1].execute('show image status')
            cnt += 1
            if '100%' in cliRet:
                if cnt > 0:
                    self.step.genStep('Download done')
                    retVal += 1
                break
            else:
                self.step.genStep('Download status check attempt {0}'.format(cnt))
            time.sleep(10)

        while cnt < 20:
            cliRet = self.spsessions[2].execute('show image status')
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
        self.spsessions[2].execute('wr m')
        self.spsessions[2].execute('reboot')
        session.waitForAppliancesToReboot(self.spsessions)
        time.sleep(150)

    def tearDown(self):
        try:
            #self.step.genStep('Restore all appliances to the original version.')
            #UpgradeAppliance.main(['', '-t', self.tb, '-b', self.orig_version])
            abortSendTrafficsByTcpPerf(self.tgs[2], self.tgs[0])
            list(map(lambda x: x.close(), self.spsessions))
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass
