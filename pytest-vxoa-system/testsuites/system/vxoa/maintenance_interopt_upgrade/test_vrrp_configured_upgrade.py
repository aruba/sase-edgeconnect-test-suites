import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
import UpgradeAppliance
import appliancehelper

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade_vrrp,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestVRRPConfiguredUpgrade,
    pytest.mark.skip()
]
class TestVRRPConfiguredUpgrade(TestCase):
    """
    vxoa-4482:TC#43_VRRP Configured & Upgrade
    works on offshore3 test bed
    author: ytan
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        self.prev_version = ['8.0', '7.3']
        self.next_version = ['8.1', '8.1']

    # Overload the 'init' method to initialize appliance variable
    def init_sps(self):
        pass

    def __getCurrentVersion(self, spsession):
        """
        Get current appliance version.
        """
        response = spsession.execute("show version")
        version = re.findall(r'ECOS|VXOA ([0-9\._]+)', response)[0]
        self.step.genInfo("Current version: %s." % version)
        return version

    def __systemNetworkMemoryErase(self):
        self.step.genStep("Use the system network-memory command to erase system network memory.")
        for sess in self.spsessions:
            sess.execute("system network-memory erase")
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)

    def __configTunnels(self):
        # On both appliances spa and spb, create tunnel for wan
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions)
        for num,sess in enumerate(self.spsessions[:3]):
            self.step.genStep("Create tunnels on appliance %s." % self.sp_names[num])
            for tn in self.tunnels:
                if tn[-1] == num:
                    sess.execute("interface tunnel %s create %s %s 32 auto udp" % (tn[0], tn[1], tn[2]))
                    # sess.execute("interface tunnel %s ipsec enable" % tn[0])
                    sess.execute("interface tunnel %s admin up" % tn[0])
        # Tunnels are created and up/active
        for num,sess in enumerate(self.spsessions[:3]):
            exp_tn = 2 if num==0 else 1
            self.step.genStep("Verify %s tunnels are created and up/active on %s." % (exp_tn, self.sp_names[num]))
            count = 0
            for j in range(20):
                response = sess.execute("show tunnel summary")
                count = response.count("Up - Active")
                self.step.genInfo("%s tunnels are created and up/active." % count)
                if count == exp_tn:
                    break
                time.sleep(10)
            assert_equal(count, exp_tn)

    def __deleteVRRP(self, sp):
        self.step.genStep('Delete all existing VRRP configuration on %s.' % self.sp_names[sp])
        output = self.spsessions[sp].execute('show vrrp brief')
        lines = output.split("\r\n")
        lines_count = len(lines)
        for j in range(lines_count):
            row = lines[j].strip().split()
            if row[0] != "show" and row[0] != "Intf" and row[0] != "%":
                self.spsessions[sp].execute('no interface %s vrrp %s' % (row[0], row[1]))

    def __addVRRP(self, sp):
        self.step.genStep('Add new VRRP configuration on %s.' % self.sp_names[sp])
        for rp in self.vrrp:
            if rp[-1] == sp:
                self.spsessions[sp].execute('interface %s vrrp %s ip %s' % (rp[1], rp[0], rp[2]))
                self.spsessions[sp].execute('interface %s vrrp %s priority %s' % (rp[1], rp[0], rp[3]))
                self.spsessions[sp].execute('interface %s vrrp %s admin up' % (rp[1], rp[0]))
                self.spsessions[sp].execute("write memory")

    def __vrifyVRRP(self):
        self.step.genStep("Check and Verify VRRP master/slave")
        for sp in range(1, 3):
            output = self.spsessions[sp].execute('show vrrp brief')
            if sp == 1:
                count = output.count("master")
                assert_equal(count, 2)
            elif sp == 2:
                count = output.count("backup")
                assert_equal(count, 2)

    def __configVRRP(self):
        # Add VRRP on spb and spc
        for sp in range(1, 3):
            self.__deleteVRRP(sp)
            self.__addVRRP(sp)
        self.step.genInfo("Sleep 30 seconds to wait for VRRP take into effect.")
        time.sleep(30)
        self.__vrifyVRRP()

    def __sendFlow(self):
        self.step.genStep('Send traffic from tga to tgb with tcpperf')
        sendTrafficsOnPortsByIperf(self.tgs[2], self.tgs[1], self.ports, protocol='udp')

    def __verifyFlow(self, spsession):
        # Sleep 30 seconds for the flow to change status from pass-through to tunnel a2b/a2c.
        self.step.genInfo("Sleep 30 seconds for the flow to change status from pass-through to tunnel a_b/a_b2")
        time.sleep(30)
        # Verify flows
        assert_true(self.fCli.verifyFlowsCount(spsession, expected=1, loops=30, interval=10, ports=self.ports))
        self.step.genInfo('Matched flows: %s' % self.fCli.flows)
        return self.fCli.flows['Flows'][0]['tunnel']

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.init_sps()
        # Nodes info for both appliances
        self.sp_names = ['offshore3-vxa', 'offshore3-vxb', 'offshore3-vxb2', 'offshore3-vxa2']
        self.sps = []
        for name in self.sp_names:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        # CLI Sessions for both appliances
        self.tb = GmsTestGlobals.getTestbed().name
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tCli = TunnelsCli()
        self.fCli = FlowsCli()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.wanIPs = []
        self.tg_names = ['offshore3-tga2', 'offshore3-tga', 'offshore3-tgb']
        self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        self.components = ApMgmGlobals.getTestbed().testbed['components']
        self.orig_version = ApMgmGlobals.getApVer()
        self.image_url = "http://mi3/builds/latest/image-%s.img"
        self.spa_wan = self.tb_para['vxa-wan0-ip']
        self.spb_wan = self.tb_para['vxb-wan0-ip']
        self.spc_wan = self.tb_para['vxb2-wan0-ip']
        self.vrrp_wan = self.tb_para['VRRP_W']
        self.vrrp_lan = self.tb_para['VRRP_L']
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['a_b', self.spa_wan, self.spb_wan, 0],
            ['a_b2', self.spa_wan, self.spc_wan, 0],
            ['b_a', self.spb_wan, self.spa_wan, 1],
            ['b2_a', self.spc_wan, self.spa_wan, 2],
        ]
        self.vrrp = [
            # [Group ID, Interface, Virtual IP, Priority, Appliance]
            [10, 'wan0', self.vrrp_wan, 130, 1],
            [11, 'lan0', self.vrrp_lan, 130, 1],
            [10, 'wan0', self.vrrp_wan, 128, 2],
            [11, 'lan0', self.vrrp_lan, 128, 2]
        ]
        self.exp_ret = [
            ['master', 'a_b'],
            ['slave', 'a_b2']
        ]
        self.other_app = 'no'
        self.ports = ["5001"]

        self.init()
        self.skip_errors = True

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
        for i in [0, 1, 2, 3]:
            image_url = self.image_url % (version, version)
            UpgradeAppliance.upgrade_func(self.spsessions[i], version, image_url)

    def test_VRRPConfiguredUpgrade(self):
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
            for i in range(4):
                try:
                    self.spsessions[i].execute('reboot empty-db')
                    time.sleep(2)
                except Exception as e:
                    self.step.genWarning("Exception: %s" % e)
                finally:
                    result = session.waitForAppliancesToReboot([self.spsessions[i]], unreachableTimeout=300, rebootTimeout=300)
                    time.sleep(10)
                    self.spsessions[i].close()
                    self.spsessions[i] = ApplianceSession(self.sps[i])
                    if not result:
                        self.step.genInfo("Reboot empty-db on spa was failed.")
                    assert_true(result)

            for i in range(4):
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
                time.sleep(2)
                spsession.execute('wr m')
                time.sleep(2)
                spsession.execute('reboot')
                time.sleep(2)

            result = session.waitForAppliancesToReboot(self.spsessions, unreachableTimeout=300, rebootTimeout=300)
            time.sleep(10)
            list(map(lambda x: x.close(), self.spsessions))
            self.spsessions = [ApplianceSession(x) for x in self.sps]

            self.__systemNetworkMemoryErase()

            for sess in self.spsessions:
                configSubnetsSharing(sess, status="enable")
                configLocalSubnetsSharing(sess, status="enable", side='both')

            self.step.genStep("Create tunnels between the two appliances on Wan0/Wan1 interfaces")
            self.__configTunnels()

            self.step.genStep("Configure VRRP on the top Ecorg appliances")
            self.__configVRRP()

            self.step.genInfo("Sleep 15 seconds.")
            time.sleep(15)

            for sess in self.spsessions:
                deleteRoutePolicies(sess)

            self.__test_Flow()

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

            self.step.genStep("Verify that traffic flow as per the above mentioned criteria")
            self.__test_Flow()

    def __test_Flow(self):
        # Send Traffic
        self.__sendFlow()
        # Verify Traffic goes out the master tunnel
        select_tunnel = self.__verifyFlow(self.spsessions[0])
        next_tunnel = ""
        reboot_appliance_num = 0
        if select_tunnel == "a_b":
            reboot_appliance_num = 1
            next_tunnel = "a_b2"
        if select_tunnel == "a_b2":
            reboot_appliance_num = 2
            next_tunnel = "a_b"
        # Shutdown/Reboot the master appliance
        self.step.genStep('Shutdown/Reboot the master appliance: spb')
        time.sleep(2)
        self.spsessions[reboot_appliance_num].execute("write memory")
        time.sleep(2)
        self.spsessions[reboot_appliance_num].execute('reboot')

        time.sleep(30)
        assert_true(self.__verifyFlow(self.spsessions[0]), next_tunnel)

        # Wait for spb to reboot
        time.sleep(80)
        self.spsessions[reboot_appliance_num].close()

        # Verify Traffic switch to slave tunnel
        # Abort Traffic
        self.step.genStep('Abort udp traffic')
        abortSendTrafficsByIperf(self.tgs[2], self.tgs[1])

        # Regain spb session otherwise teardown will have Exception: [Errno 9] Bad file descriptor
        self.step.genStep('regain spb session otherwise teardown will have Exception: [Errno 9] Bad file descriptor')
        self.spsessions[reboot_appliance_num] = ApplianceSession(self.sps[reboot_appliance_num])

    def __update_image_cli(self, location):
        retVal = 0
        # image boot next
        cliCmd = 'image install {}'.format(location)
        for i in range(4):
            self.spsessions[i].execute('boot system next')
            cliRet = self.spsessions[i].execute(cliCmd)
            # check if the image "in progress"
            if "in progress" in cliRet:
                self.step.genStep('Download and Install in progress')

        time.sleep(5)

        self.step.genStep('Wait 15 seconds to check if download is happening')
        time.sleep(5)
        # Fixme, test should stop if no Download is detected as if image name is wrong
        cnt = 0
        while cnt < 20:
            cliRet = self.spsessions[3].execute('show image status')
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
        time.sleep(2)
        for i in range(4):
            self.spsessions[i].execute('wr m')
            time.sleep(2)
            self.spsessions[i].execute('reboot')
            time.sleep(2)
        session.waitForAppliancesToReboot(self.spsessions)
        time.sleep(50)

    def tearDown(self):
        try:
            #self.step.genStep('Restore all appliances to the original version.')
            #UpgradeAppliance.main(['', '-t', self.tb, '-b', self.orig_version])
            self.step.genStep('Restore settings.')
            self.step.genStep('Abort udp traffic')
            abortSendTrafficsByIperf(self.tgs[2], self.tgs[1])
            clearAllTgInfos(self.tgs)
            resetTunnel(self.spsessions, self.sps)
            # Restore VRRP config on spb and spc
            for sp in range(1, 3):
                self.__deleteVRRP(sp)
                self.step.genStep("Restore VRRP config on %s" % self.sp_names[sp])
                cmds = [x for x in self.sps[sp]['init_script'].split('\r\n') if 'vrrp' in x]
                list(map(lambda x: self.spsessions[sp].execute(x), cmds))

            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()

        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass
