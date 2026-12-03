import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
import UpgradeAppliance
import appliancehelper

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade_router,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestBehindNatEnabledUpgrade,
    pytest.mark.skip()
]
class TestBehindNatEnabledUpgrade(TestCase):
    """
    vxoa-4481:TC#60_Behind NAT enabled & Upgrade
    run on NatTraversal testbed
    author: ytan
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        self.skip_errors = True
        # self.prev_version = ['7.3']
        # self.next_version = ['8.1']

    # Overload the 'init' method to initialize appliance variable
    def init_sps(self):
        self.spa = "a"
        self.spb = "b"

    def __getCurrentVersion(self, spsession):
        """
        Get current appliance version.
        """
        response = spsession.execute("show version", timeout=100)
        version = re.findall(r'[ECOS|VXOA] ([0-9\._]+)', response)[0]
        self.step.genInfo("Current version: %s." % version)
        return version

    def __installImage(self):
        """
        Upgrade appliance with specific image version using CLI.
        """
        self.step.genInfo("Image '%s' will be installed." % self.image)
        self.step.genInfo(self.spsessions[0].execute("image upgrade http://hq-img-srv/builds/latest/image-%s.img" % self.image))
        time.sleep(5)
        self.step.genInfo(self.spsessions[1].execute("image upgrade http://hq-img-srv/builds/latest/image-%s.img" % self.image))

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
        for i in range(1):
            self.step.genInfo("Add ACL.")
            deleteRoutePolicies(self.spsessions[i])
            self.spsessions[i].execute("no access-list %s" % self.acl_name)
            self.spsessions[i].execute("access-list %s 10 permit protocol ip any-ipv4 any-ipv4 app cvs" % self.acl_name)

            self.step.genInfo("Add Route Policy.")
            self.spsessions[i].execute("route-map %s %s match acl %s" % (self.map_name, self.priority, self.acl_name))
            self.spsessions[i].execute("route-map %s %s set tunnel %s if-down pass-through" % (self.map_name, self.priority, self.tunnels[0][i]))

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
        self.image_url = "http://hq-img-srv/builds/latest/image-%s.img"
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

    def __upgrade_func(self, app_session, image_url, vxoa_version):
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
                    self.__switchPartition(app_session, vxoa_version)
                    # app_session.execute("boot system next")
                    app_session.execute("write memory", timeout=50)

                    # app_session.execute('reboot noconfirm')
                    app_session.execute('reboot empty-db')
                    time.sleep(15)
                    session.waitForAppliancesToReboot([app_session], unreachableTimeout=300, rebootTimeout=300)
                    app_session.close
                    self.step.genStep("Sleep 200 seconds.")
                    time.sleep(200)
                    return
                else:
                    time.sleep(10)
                    if (time.time() - start) > 600:
                        logger.info("Timed out downloading image from url:" + image_url + " last resp: " + resp)
                        return
        else:
            logger.info("Unable to download image from url: " + image_url)
            return
        mgmt_addr = app_session.session['mgmt_addr']
        logger.info(mgmt_addr + ": Image upgraded successfully from url:" + image_url)

    def installAppliance(self, version):
        self.image_url = "http://hq-img-srv/builds/releases/%s/image-%s.zip"
        for i in range(2):
            self.step.genStep("Start to install on appliance %d." % i)
            image_url = self.image_url % (version, version)
            self.__upgrade_func(self.spsessions[i], image_url, version)
            # self.__upgrade_func(self.app_session[i], image_url, vxoa_version)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        #self.app_session = map(lambda x: ApplianceSession(x), self.sps)

    def test_BehindNatEnabledUpgrade(self):
        for i in range(len(self.prev_version)):
            self.mx_version = self.prev_version[i]
            self.nx_version = self.next_version[i]

            self.step.genStep("Start to testing from %s to %s......" % (self.mx_version, self.nx_version))

            self.step.genStep("Install Mx on spa/spb.")
            if not self.__getCurrentVersion(self.spsessions[0]).startswith(self.mx_version) or not self.__getCurrentVersion(self.spsessions[1]).startswith(self.mx_version):
                latest_release_version = appliancehelper.getLatestReleaseImageVersion(self.mx_version)
                self.installAppliance(latest_release_version)

                self.step.genStep("Verify appliance is installed correctly.")

                self.step.genStep("Sleep 200 seconds.")
                time.sleep(200)
                self.cu_version0 = self.__getCurrentVersion(self.spsessions[0])
                assert_true(latest_release_version in self.cu_version0)

                list(map(lambda x: x.close(), self.spsessions))
                self.spsessions = [ApplianceSession(x) for x in self.sps]

            # self.step.genStep("Carry out 'reboot empty-db' on the appliances")
            for i in [0,1]:
                try:
                    self.spsessions[i].execute('reboot empty-db')
                except Exception as e:
                    self.step.genWarning("Exception: %s" % e)
                finally:
                    time.sleep(5)
                    session.waitForAppliancesToReboot([self.spsessions[i]], unreachableTimeout=300, rebootTimeout=300)
                    time.sleep(50)
                    self.spsessions[i].close()
                    self.spsessions[i] = ApplianceSession(self.sps[i])


            if self.mx_version.startswith("7.3"):
                cmds = [x for x in self.tgs[0]['init_script'].split('\r\n') if x.startswith('system') or x.startswith('hostname') or x.startswith(
                    'interface') or x.startswith('license') or x.startswith(
                    'web') or x.startswith('no')]
                list(map(lambda x: self.spsessions[0].execute(x), cmds))

                cmds = [x for x in self.tgs[1]['init_script'].split('\r\n') if x.startswith('system') or x.startswith('hostname') or x.startswith(
                    'interface') or x.startswith('license') or x.startswith(
                    'web') or x.startswith('no')]
                list(map(lambda x: self.spsessions[1].execute(x), cmds))

            else:
                cmds = [x for x in self.sps[0]['init_script'].split('\r\n') if x.startswith('system') or x.startswith('hostname') or x.startswith(
                    'interface') or x.startswith('iflabel') or x.startswith('license') or x.startswith(
                    'web') or x.startswith('no')]
                list(map(lambda x: self.spsessions[0].execute(x), cmds))

                cmds = [x for x in self.sps[1]['init_script'].split('\r\n') if x.startswith('system') or x.startswith('hostname') or x.startswith(
                    'interface') or x.startswith('iflabel') or x.startswith('license') or x.startswith(
                    'web') or x.startswith('no')]
                list(map(lambda x: self.spsessions[1].execute(x), cmds))

            self.spsessions[0].execute('wr m')
            self.spsessions[0].execute('reboot')
            self.spsessions[1].execute('wr m')
            self.spsessions[1].execute('reboot')
            self.spsessions[0].close()
            self.spsessions[1].close()

            result = session.waitForAppliancesToReboot(self.spsessions, unreachableTimeout=300, rebootTimeout=300)
            time.sleep(20)
            self.spsessions = [ApplianceSession(x) for x in self.sps]

            self.step.genStep("Configure the appliance in Single Router Mode")
            self.__configRouter()

            self.step.genStep("Configure Interface labels, Inbound max bandwidth, Outbound max bandwidth on the appliances")
            self.__config_others()

            self.step.genStep("Create ipsec tunnels between the two appliances on Wan0/Wan1 interfaces")
            self.wanIPs = [[self.tb_para['SP1_NAT'], self.tb_para['SP2_NAT']]]

            deleteTunnel(self.spsessions)
            self.tunnels = []
            for i, wanIP in enumerate(self.wanIPs):
                tunnel_a = "%s_to_%s_%s" % (self.sps[0]['name'], self.sps[1]['name'], i)
                tunnel_b = "%s_to_%s_%s" % (self.sps[1]['name'], self.sps[0]['name'], i)
                self.tunnels.append([tunnel_a, tunnel_b])
                self.spsessions[0].execute("interface tunnel %s create %s %s 32 auto gre" % (tunnel_a, self.tb_para['SP1_APPIP'], wanIP[1]))
                self.spsessions[0].execute("interface tunnel %s ipsec enable" % tunnel_a)
                self.spsessions[0].execute("interface tunnel %s admin up" % tunnel_a)
                self.spsessions[1].execute("interface tunnel %s create %s %s 32 auto gre" % (tunnel_b, self.tb_para['SP2_APPIP'], wanIP[0]))
                self.spsessions[1].execute("interface tunnel %s ipsec enable" % tunnel_b)
                self.spsessions[1].execute("interface tunnel %s admin up" % tunnel_b)

            self.step.genStep("Verify tunnel(s) is up.")
            for tunnel in self.tunnels:
                assert_true(self.tCli.verifyTunnelUp(self.spsessions[0], tunnel[0]))

            self.step.genInfo("Sleep 15 seconds.")
            time.sleep(15)

            self.step.genStep("Configure match criteria of ACL")
            self.sp_version = getApplianceVersion(self.spsessions[0])
            self.step.genStep('Get spa version: %s' % self.sp_version)

            self.step.genStep("Configure Default Path & Auto Optimization")
            self.__configRules()

            self.step.genStep("Traffic runs fine and verify that traffic takes the default path")
            #Testbed doesn't configure to support inline-route to route mode change with traffic testing
            #self.__verifyFlow()

            self.step.genStep("Upgrade the appliances to version Nx: %s" % self.nx_version)
            self.image = appliancehelper.getLatestImageVersion(self.nx_version)

            location = "http://hq-img-srv/builds/latest/image-%s.img" % self.image
            self.__update_image_cli(location)

            self.__reboot_appliance(self.image)

            list(map(lambda x: x.close(), self.spsessions))

            self.step.genInfo("Sleep 60 seconds.")
            time.sleep(60)

            self.spsessions = [ApplianceSession(x) for x in self.sps]

            self.step.genStep("Verify appliance is installed correctly.")

            self.step.genStep("Sleep 200 seconds.")
            time.sleep(200)
            self.cu_version0 = self.__getCurrentVersion(self.spsessions[0])
            self.step.genStep('Get spa version: %s' % self.cu_version0)
            self.cu_version1 = self.__getCurrentVersion(self.spsessions[1])
            self.step.genStep('Get spb version: %s' % self.cu_version1)
            assert_true(self.nx_version in self.cu_version0)
            assert_true(self.nx_version in self.cu_version1)

            self.step.genStep("Verify that all the interfaces show after upgrade correctly, and the tunnels are up")
            for tunnel in self.tunnels:
                assert_true(self.tCli.verifyTunnelUp(self.spsessions[0], tunnel[0]))

            self.__verifyRules()
            self.step.genStep("Verify that traffic flows fine")
            #self.__verifyFlow()

            self.step.genStep("Verify that traffic flow as per the above mentioned criteria")
            #self.__verifyFlow()

    def __configRouter(self):
        cmds = ["no system routing inline", "no system router rtr1", "no system router rtr2", "system mode router ip %s /24 nexthop %s" %(self.tb_para['SP1_APPIP'], self.tb_para['NT_FWA_INT']), "wr m"]
        list(map(lambda x: self.spsessions[0].execute(x), cmds))
        self.spsessions[0].execute('reboot')
        time.sleep(5)
        session.waitForAppliancesToReboot([self.spsessions[0]], unreachableTimeout=300, rebootTimeout=300)
        time.sleep(30)
        self.spsessions[0] = ApplianceSession(self.sps[0])
        self.step.genInfo(self.spsessions[0].execute('show system'))
        self.step.genInfo(self.spsessions[0].execute('show ip route'))
        self.spsessions[0].execute(("ip route " + lab_credentials.get('ip_1117') + " /24 " + lab_credentials.get('ip_1118') + " wan0"))

    def __config_others(self):
        if self.mx_version.startswith("8.0"):
            cmds = ["iflabel add wan-label 1",
                    "iflabel add wan-label 2",
                    "iflabel add wan-label 3",
                    "interface wan0 label 1",
                    "system mode router wan0 inbound-max-bw 2000",
                    "system mode router wan0 outbound-max-bw 4000"
                    ]
            list(map(lambda x: self.spsessions[0].execute(x), cmds))
            self.spsessions[0].execute('wr mem')

            json_data = applianceGet(RestURL.DEPLOYMENT, other_app="no")
            self.step.genInfo(json_data)
            json_data["modeIfs"][0]["behindNAT"] = "auto"
            ret = appliancePost(RestURL.DEPLOYMENT, json_data, other_app="no")
            self.step.genInfo(ret)


    def __update_image_cli(self, location):
        retVal = 0
        cliCmd = 'image install {}'.format(location)

        cliRet = self.spsessions[0].execute(cliCmd)
        if "in progress" in cliRet:
            self.step.genStep('Download and Install in progress')

        cliRet = self.spsessions[1].execute(cliCmd)
        if "in progress" in cliRet:
            self.step.genStep('Download and Install in progress')

        self.step.genStep('Wait 15 seconds to check if download is happening')
        time.sleep(15)

        for num in range(1, 100):
            self.step.genStep('Download status check attempt {0}/90'.format(num))
            output_0 = self.spsessions[0].execute('show image status')
            if 'Percent complete' in output_0:
                percent_complete_0 = int(re.findall(r'Percent complete:\s*([\d+]*)', output_0, re.M)[0])
                if percent_complete_0 == 100:
                    self.step.genStep('Download done')
                    retVal = 0
                    break
            self.step.genStep('Sleep 10 seconds and check again')
            time.sleep(10)

        for num in range(1, 100):
            self.step.genStep('Download status check attempt {0}/90'.format(num))
            output_1 = self.spsessions[1].execute('show image status')
            if 'Percent complete' in output_1:
                percent_complete_1 = int(re.findall(r'Percent complete:\s*([\d+]*)', output_1, re.M)[0])
                if percent_complete_1 == 100:
                    self.step.genStep('Download done')
                    retVal = 0
                    break
            self.step.genStep('Sleep 10 seconds and check again')
            time.sleep(10)

        self.step.genStep('Wait 300 seconds for installing new image')
        time.sleep(300)

        return retVal

    def __switchPartition(self, app_session, next_version):
        boot_var = {
            'partition': [],
            'last': 1,
            'next': 1
        }
        output = ''
        for i in range(1, 20):
            output = app_session.execute("show bootvar", timeout=60)
            if output.count('Partition') > 1:
                break
            time.sleep(10)
        rows = output.split('\r\n')
        for row in rows:
            if row.strip().startswith('VXOA'):
                version = row.strip().split()[1]
                boot_var['partition'].append(version)
            elif row.strip().startswith('Last'):
                boot_var['last'] = int(row.strip().split(':')[1])
            elif row.strip().startswith('Next'):
                boot_var['next'] = int(row.strip().split(':')[1])
        if next_version:
            if boot_var['partition'][0] == next_version:
                next_boot = 1
                # self.step.genInfo("Switch appliance to boot from partition: %s, vxoa: %s" % (next_boot, next_version))
                # app_session.execute('boot system %d' % 1)
            else:
                next_boot = 2
                # self.step.genInfo("Switch appliance to boot from partition: %s, vxoa: %s" % (next_boot, next_version))
                # app_session.execute('boot system %d' % 2)
            self.step.genInfo("Switch appliance to boot from partition: %s, vxoa: %s" % (next_boot, next_version))
            app_session.execute('boot system %d' % next_boot)
            app_session.execute("show bootvar", timeout=60)

    def __reboot_appliance(self, next_version):
        self.step.genStep('Switch Partition and reboot appliances')
        # bootvar
        self.__switchPartition(self.spsessions[0], next_version)
        self.__switchPartition(self.spsessions[1], next_version)
        # write mem and reboot
        self.spsessions[0].execute('wr m')
        self.spsessions[1].execute('wr m')
        self.spsessions[0].execute('reboot')
        self.spsessions[1].execute('reboot')
        self.step.genStep('Wait 90 seconds')
        time.sleep(90)
        session.waitForAppliancesToReboot(self.spsessions, unreachableTimeout=300, rebootTimeout=300, final_wait=200)
        self.step.genStep('Wait 90 seconds')
        time.sleep(90)

    def tearDown(self):
        try:
            self.step.genStep('Restore all appliances to the original version.')
            UpgradeAppliance.main(['', '-t', self.tb, '-b', self.orig_version])
            abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
            list(map(lambda x: x.close(), self.spsessions))
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass
