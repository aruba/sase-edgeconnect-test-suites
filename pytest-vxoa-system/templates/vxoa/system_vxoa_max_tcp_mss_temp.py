import lab_credentials
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import UpgradeAppliance
import appliancehelper

class SystemVxoaMaxTCPMSSTemp(FlowsHelpers,object):
    """
    Steps of this template:
    1. Logon appliance(s)
    2. Configure Maximum TCP MSS on appliance
    3. Verify Maximum TCP MSS via CLI
    4. Send TCP traffic
    5. Tcpdump on wan0 on appliance(s). (tcpdump -i wan0 > /tmp/p1.pcap) open /tmp/p1.pcap
    6. Abort the TCP traffic
    7. Restore settings
    author: lyang
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        pass

    # Overload the 'before' method for some special cases
    def before(self):
        pass

    #Overload the 'after' method for some special cases
    def after(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.spa_wan0 = self.tb_para['SP1_APPIP']
        self.spb_wan0 = self.tb_para['SP2_APPIP']
        self.wan0_subnet = re.findall(r'.*\.', self.tb_para['SP1_APPIP'])[0] + '0'
        self.wan1_subnet = re.findall(r'.*\.', self.tb_para['SP3_APPIP'])[0] + '0'
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.orig_version = getApplianceVersion(self.spsessions[0], 'first_3d_str')
        self.test_version = ''
        self.specified_version = ''
        self.tgs = createAllTgInfos()
        self.tga = self.tgs[0]  # Traffic Generator A
        self.tgb = self.tgs[1]  # Traffic Generator B
        self.default_max_tcp_mss = "9000"
        self.traffic_port = self.drive_data['port'][0]
        self.sp1_default_max_tcp_mss = '9000'
        self.sp2_default_max_tcp_mss = '9000'
        self.reboot_required = False
        self.skip_errors = False
        self.sp1_max_tcp_mss = None
        self.sp2_max_tcp_mss = None
        self.traffic_port = None
        self.tcp_mss_should_match = None
        self.reboot_required = False
        self.skip_errors = True
        self.isBoost = False
        self.bidirectional_traffic = False
        self.pt_name = ""
        self.beyond817 = compareApplianceVersion(self.spsessions[0], "8.1.7")
        self.beyond8200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0367')))
        self.beyond8300 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0369')))
        self.system_mod = getSystemInfo(self.spsessions[0])['System Mode']

        if self.system_mod == "bridge":
            if self.beyond8200:
                self.interface = "lan0"
                self.interface1 = "lan1"
            else:
                self.interface = "bvi0"
                self.interface1 = "bvi1"

        else:
            self.interface = "lan0"
            self.interface1 = "lan1"
        self.priority1 = '10'
        self.priority2 = '5'
        self.init()

    # Overload the 'reboot' method to reboot
    # - In some cases, such as convertion from server to bridge, mgmt ip will be changed,
    #   so 'waitForAppliancesToReboot' will not take effect.
    def reboot(self):
        self.step.genStep("Reboot appliance.")
        response = self.spsessions[0].execute("reboot")
        if "save first" in response:
            self.spsessions[0].execute("yes")
        time.sleep(15)
        assert_true(session.waitForAppliancesToReboot([self.spsessions[0]]))
        self.spsessions[0].close()
        self.step.genInfo("Sleep 60 seconds.")
        time.sleep(60)

    def enableLocalSubnets(self, status='enable'):
        """
        :param status:enable, disable
        """
        self.step.genStep("Enable Local Subnets.")
        for sess in self.spsessions:
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)
        self.step.genInfo("Sleep 10 seconds.")
        time.sleep(10)

    def setBoostBandwidth(self, bw, switch='enable'):
        self.step.genStep('Set boost bandwidth to %s kbps' % bw)
        for sess in self.spsessions:
            sess.execute('system eclicense boost bandwidth %s' % bw)
            sess.execute('system eclicense boost %s' % switch)
        self.step.genStep("Wait for 10 secs.")
        time.sleep(10)

    def configPassthroughRoutePolicy(self, type="unshaped"):
        """
        :param type: shaped/unshaped type
        :return: nothing
        """
        self.step.genStep("Delete existing route policies")
        deleteRoutePolicies(self.spsessions[0])
        deleteRoutePolicies(self.spsessions[1])
        self.step.genStep("Add a new higher priority route policy, Set Action to Pass-through-Unshaped or pass-through shaped")

        for i, sess in enumerate(self.spsessions):
            sess.execute("route-map map1 10 match matchstr any")
            sess.execute("route-map map1 10 set pass-through %s" % type)

    def addRoutePolicies(self):
        self.step.genInfo('Add a Route policy rule with priority: 10')
        for i, sess in enumerate(self.spsessions):
            sess.execute("route-map map1 10 match matchstr any")
            sess.execute("route-map map1 10 set auto-optimize if-down pass-through")
        self.step.genInfo('waiting for sleep: 10s')
        time.sleep(10)

    def configOptPolicy(self, tcp_acc='enable'):
        for i, sess in enumerate(self.spsessions):
            sess.execute("no opt-map map1 %s" % self.priority1)
            sess.execute("no opt-map map1 %s" % self.priority2)
            self.step.genStep("Add Opt policy priority: %s on appliance SPA and set TCP Accel to enable")
            sess.execute('opt-map map1 %s match matchstr any' % self.priority1)
            sess.execute('opt-map map1 %s set protocol-specific none network-memory balanced payload enable header enable tcp %s' % (self.priority1, tcp_acc))

    def removeRoutePolicies(self):
        for sess in self.spsessions:
            sess.execute("no route-map map1 10")

    def configOptMapTcpAdvancedOption(self, type):
        """
        :param type:standard, optimized, aggressive
        """
        self.step.genStep("TCP advanced option setting")
        for sess in self.spsessions:
            sess.execute("opt-map map1 10 comment ''")
            sess.execute("opt-map map1 10 match matchstr any")
            sess.execute("opt-map map1 10 set advanced-tcp congestion-control %s" % type)
            sess.execute("opt-map map1 10 set protocol-specific none network-memory balanced payload enable header enable tcp enable")

    def removeOptMapTcpAdvancedOption(self):
        for sess in self.spsessions:
            sess.execute("no opt-map map1 10")

    def configureWanemMTU(self, mtu):
        self.wanemsession = createWanemCliSession()
        self.wanemsession.execute("echo '%s' > /sys/class/net/eth1/mtu" % mtu)

    def configureTgMTU(self, mtu):
        self.step.genStep("Config TG MTU")
        self.step.genInfo("Set TGA MTU: %s" % mtu)
        self.tga['tgsess'].execute("echo '%s' > /sys/class/net/eth1/mtu" % mtu)
        self.step.genInfo("Set TGB MTU: %s" % mtu)
        self.tgb['tgsess'].execute("echo '%s' > /sys/class/net/eth1/mtu" % mtu)

    def createTunnels(self, type):
        """
        :param type: string of ipsec,udp, gre
        :return: tunnel_names
        """
        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions)
        self.step.genStep('Use CLI to create a new tunnel between appliances.')
        tunnel_names = []
        for i,sess in enumerate(self.spsessions):
            hostname = re.findall(r'Hostname: (\S*)', sess.execute("show hosts"))[0]
            local_ip = self.tga['app_ip'].strip() if i == 0 else self.tgb['app_ip'].strip()
            remote_ip = self.tgb['app_ip'].strip() if i == 0 else self.tga['app_ip'].strip()
            # name = "%s_%s_to_%s" % (hostname, local_ip, remote_ip)
            # (.) not allowed in tunnel name when create tunnel
            name = "%s" % hostname
            tunnel_names.append(name)

            if type == 'ipsec':
                sess.execute("interface tunnel %s create %s %s 32 auto gre" % (name, local_ip, remote_ip))
                sess.execute("interface tunnel %s ipsec enable" % name)
            else:
                 sess.execute("interface tunnel %s create %s %s 32 auto %s" % (name, local_ip, remote_ip, type))
            sess.execute("interface tunnel %s admin up" % name)

        return tunnel_names

    def createPassthroughTunnel(self, sess, from_ip="", to_ip="", type="ipsec_ip"):
        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions)
        self.step.genStep('Create Passthrough Tunnel on appliance')
        sess.execute('no interface tunnel %s' % self.pt_name)
        sess.execute('interface tunnel %s create %s %s 32 auto %s' % (self.pt_name, from_ip, to_ip, type))
        sess.execute('interface tunnel %s admin up' % self.pt_name)

    def verifyTunnelStatus(self):
        self.step.genStep('Verify that tunnel state changes to up')
        for sess in self.spsessions:
            for i in range(30):
                response = getTunnelInfo(sess)
                if response['Oper'] == 'Up - Active' or response['Oper'] == 'Up - Active - Idle':
                    return True
                self.step.genInfo('Wait for 10 seconds.')
                time.sleep(10)
            return False

    def configMTU(self):
        self.step.genStep('Configure Applicances MTU for %s and lan0' % self.interface)
        for sess in self.spsessions:
            sess.execute("interface wan0 mtu 9000")
            sess.execute("interface lan0 mtu 9000")

    def restoreMTU(self):
        self.step.genStep('Configure Applicances MTU for %s and lan0' % self.interface)
        for sess in self.spsessions:
            sess.execute("interface wan0 mtu 1500")
            sess.execute("interface lan0 mtu 1500")

    def configMaxTcpMss(self, sps, max_tcp_mss):
        self.step.genStep('Config max-tcp-mss on appliance: %s.' % max_tcp_mss)
        if max_tcp_mss is None:
            max_tcp_mss = "9000"
        sps.execute("system max-tcp-mss %s" % max_tcp_mss)

    def verifyMaxTcpMss(self, sps, max_tcp_mss, tcp_mss_should_match=True):
        self.step.genStep('Verify max-tcp-mss on appliance.')
        if max_tcp_mss is None:
            max_tcp_mss = "9000"
        max_tcp_mss_value = getSystemInfo(sps)['Maximum TCP MSS option value']
        self.step.genInfo('max_tcp_mss_value: %s, max_tcp_mss: %s.' % (max_tcp_mss_value, max_tcp_mss))
        if len(max_tcp_mss_value)>0:
            if tcp_mss_should_match:
                self.step.genInfo('max_tcp_mss_value: %s should match to max_tcp_mss: %s.' % (max_tcp_mss_value, max_tcp_mss))
                assert_true(max_tcp_mss_value == max_tcp_mss)
            else:
                self.step.genInfo(
                    'max_tcp_mss_value: %s should not match to max_tcp_mss: %s.' % (max_tcp_mss_value, max_tcp_mss))
                assert_false(max_tcp_mss_value == max_tcp_mss)
        else:
            assert_false(len(max_tcp_mss_value) == 0)

    def __sendTraffic(self):
        if self.bidirectional_traffic:
            self.step.genStep('Use tcpperf to send traffic from tga to tgb through ports %s.' % self.traffic_port)
            abortSendTrafficsByTcpPerf(self.tgb, self.tga)
            sendTrafficsOnPortsByTcpPerf(self.tgb, self.tga, duration=60, ports=self.traffic_port, endByte=500000000)
            self.step.genStep('Use tcpperf to send traffic from tgb to tga through ports %s.' % self.traffic_port)
            abortSendTrafficsByTcpPerf(self.tga, self.tgb)
            sendTrafficsOnPortsByTcpPerf(self.tga, self.tgb, duration=60, ports=self.traffic_port, endByte=500000000)
        else:
            self.step.genStep('Use tcpperf to send traffic from tga to tgb through ports %s.' % self.traffic_port)
            abortSendTrafficsByTcpPerf(self.tgb, self.tga)
            sendTrafficsOnPortsByTcpPerf(self.tgb, self.tga, duration=60, ports=self.traffic_port, endByte=500000000)

    def check_tcp_dump(self, sps, sp1_max_tcp_mss, sp2_max_tcp_mss, server, client):
        if sp1_max_tcp_mss is None:
            sp1_max_tcp_mss = "9000"
        if sp2_max_tcp_mss is None:
            sp2_max_tcp_mss = "9000"
        applianceCliToShell(sps)
        sps.execute("killall tcpdump")
        time.sleep(2)
        for port in self.traffic_port:
            sps.execute("tcpdump -nn -i %s -c 100 port %s > /tmp/p1.pcap &" % (self.interface, port))
        self.step.genStep('Use tcpperf to send trafficthrough from %s to %s ports %s.' % (self.traffic_port, client['datapath_ip'], server['datapath_ip']))
        sendTrafficsOnPortsByTcpPerf(server, client, duration=60, ports=self.traffic_port, endByte=500000000)
        self.step.genInfo('waiting for sleep: 30s.')
        time.sleep(30)
        sps.execute("killall tcpdump")
        abortSendTrafficsByTcpPerf(server, client)
        time.sleep(5)

        if self.beyond8300:
            output = sps.execute("cat /tmp/p1.pcap | grep 'mss' |grep 'ack '")
        else:
            output = sps.execute("cat /tmp/p1.pcap | grep ') ack' | grep -v 'sackOK'")
        applianceShellToCli(sps)
        if self.beyond8300:
            act_mss_values = re.findall(r'%s.*%s.*mss (\d+)' % (server['datapath_ip'], client['datapath_ip']), output)
            assert_false(len(act_mss_values) == 0)
            self.step.genInfo("Actual tcp mss value: %s" % act_mss_values)
            act_mss = random.sample(act_mss_values, len(act_mss_values))
        else:
            act_mss_values = re.findall(r'%s.*%s.*\((\d+)\)' % (client['datapath_ip'], server['datapath_ip']), output)
            assert_false(len(act_mss_values) == 0)
            self.step.genInfo("Actual tcp mss value: %s" % act_mss_values)
            act_mss = random.sample(act_mss_values, 3)

        max_tcp_mss = min(int(sp1_max_tcp_mss), int(sp2_max_tcp_mss))
        self.step.genInfo('act_mss: %s, max_tcp_mss: %s.' % (act_mss, max_tcp_mss))
        max_act_tcp_mss = max(list(map(int, act_mss)))
        assert_true(int(max_act_tcp_mss) <= int(max_tcp_mss))

    def restoreMaxTcpMss(self):
        self.step.genStep('On appliance A, config max tcp mss to default')
        self.configMaxTcpMss(self.spsessions[0], self.sp1_default_max_tcp_mss)
        self.verifyMaxTcpMss(self.spsessions[0], self.sp1_default_max_tcp_mss)
        self.configMaxTcpMss(self.spsessions[1], self.sp2_default_max_tcp_mss)
        self.verifyMaxTcpMss(self.spsessions[1], self.sp2_default_max_tcp_mss)

    def upgradeToTestVersion(self):
        #upgrade to test_version
        self.step.genStep("Upgrade to %s..." % self.test_version)
        self.specified_version = self.test_version
        self.upgradeToSpecifiedVersion()

    def upgradeToHigherVersion(self):
        # upgrade to higher
        self.step.genStep("Upgrade to %s or higher..." % self.final_version)
        self.specified_version = self.final_version
        self.upgradeToSpecifiedVersion()

    def upgradeToOrigVersion(self):
        # upgrade to original
        self.step.genStep("Restore to original vxoa version to %s..." % self.orig_version)
        self.specified_version = self.orig_version
        self.upgradeToSpecifiedVersion()

    def upgradeToSpecifiedVersion(self):
        self.step.genInfo("Initializing...")
        version_installed = self.checkVxoaVersionOnAppliances(self.specified_version)
        self.current_version = getApplianceVersion(self.spsessions[0], 'full')

        if version_installed:
            self.step.genInfo("Currently installed version is: %s" % self.current_version)
        else:
            self.step.genStep("Install appliance with version %s using upgrade script." % self.specified_version)

            self.specified_full_version = self.specified_version
            image_url = "http://hq-img-srv/builds/releases/%s/image-%s.zip" % (self.specified_full_version, self.specified_full_version)


            for num, sess in enumerate(self.spsessions):
                sp_num = num + 1
                self.step.genStep("Install VXOA %s appliance on SP%s" % (self.specified_full_version, sp_num))
                cliRet = self.updateApplianceByCLI(sess, image_url)

                if "in progress" in cliRet:
                    self.step.genInfo('Download/Install is in progress on SP%s' % sp_num)

            self.step.genStep("Wait 15 seconds to check if download is happening")
            time.sleep(15)
            for num in range(1, 50):
                self.step.genStep('Download status check attempt {0}/50'.format(num))
                output = self.spsessions[1].execute('show image status')
                percent_complete = int(re.findall(r'Percent complete:\s*([\d+]*)', output, re.M)[0])
                if percent_complete == 100:
                    self.step.genInfo('Download done')
                    break
                else:
                    self.step.genInfo('Sleep 5 seconds and check again')
                    time.sleep(5)

            self.step.genInfo('Wait 90 seconds for installing new image')
            time.sleep(90)

            for num, sess in enumerate(self.spsessions):
                sp_num = num + 1
                self.step.genStep("Get appliance SP%s installed system images and boot parameters" % sp_num)
                boot_var_s1 = self.getBootVar(sess)
                self.step.genStep("Verify appliance version %s has been installed" % self.specified_full_version)
                assert_true(self.specified_full_version in boot_var_s1['partition'])
                self.step.genStep("Set next boot partition to new installed version and reboot")
                self.switchPartitionAndRebootAppliance(num, self.specified_full_version, self.empty_db)

            for num, sess in enumerate(self.spsessions):
                self.step.genStep(
                    "Verify appliance SP%s version is %s after reboot" % (sp_num, self.specified_full_version))
                current_version = getApplianceVersion(sess, 'full')
                self.step.genInfo("Appliance current version is: %s, expected version is: %s"
                                  % (current_version, self.specified_full_version))
                assert_equal(current_version.strip(), self.specified_full_version)

    def checkVxoaVersionOnAppliances(self, specified_version):
        flag = True
        for num, sess in enumerate(self.spsessions):
            sp_num = num + 1
            self.step.genStep(
                "Verify appliance SP%s version is installed: %s" % (sp_num, specified_version))
            current_version = getApplianceVersion(sess, 'full')
            self.step.genInfo("Appliance current version is: %s, expected version is: %s"
                              % (current_version, specified_version))
            if specified_version not in current_version.strip():
                self.step.genInfo("Version is not matched")
                flag = False
                break
        return flag

    def getBootVar(self, sp_session):
        bootvar = {
            'partition': [],
            'last': 1,
            'next': 1
        }
        output = sp_session.execute("show bootvar", timeout=60)
        rows = output.split('\r\n')
        for row in rows:
            if row.strip().startswith('VXOA'):
                version = row.strip().split()[1]
                bootvar['partition'].append(version)
            elif row.strip().startswith('Last'):
                bootvar['last'] = int(row.strip().split(':')[1])
            elif row.strip().startswith('Next'):
                bootvar['next'] = int(row.strip().split(':')[1])
        return bootvar

    def updateApplianceByCLI(self, sp_session, image):
        self.step.genStep('Install image: %s' % image)
        cliCmd = 'image install {}'.format(image)
        cliRet = sp_session.execute(cliCmd)
        return cliRet

        # if "in progress" in cliRet:
        #     self.step.genStep('Download/Install is in progress')
        #
        # self.step.genStep("Wait 15 seconds to check if download is happening")
        # time.sleep(15)
        # for num in range(1, 50):
        #     self.step.genStep('Download status check attempt {0}/50'.format(num))
        #     output = sp_session.execute('show image status')
        #     percent_complete = int(re.findall(r'Percent complete:\s*([\d+]*)', output, re.M)[0])
        #     if percent_complete == 100:
        #         self.step.genStep('Download done')
        #         break
        #     else:
        #         self.step.genStep('Sleep 5 seconds and check again')
        #         time.sleep(5)
        #
        # self.step.genStep('Wait 90 seconds for installing new image')
        # time.sleep(90)

    def switchPartitionAndRebootAppliance(self, sp, next_version, empty_db=0):
        self.switchPartition(sp, next_version)
        self.rebootAppliance(sp, empty_db)
        self.reconfigAppliance(sp, empty_db)
        self.verifyBootPartition(sp, next_version)

    def switchPartition(self, sp, next_version):
        boot_var = self.getBootVar(self.spsessions[sp])
        if next_version:
            if boot_var['partition'][0] == next_version:
                next_boot = 1
            else:
                next_boot = 2
            self.step.genInfo("Switch appliance to boot from partition: %s, vxoa: %s" % (next_boot, next_version))
            self.spsessions[sp].execute('boot system %d' % next_boot)
            time.sleep(3)

    def rebootAppliance(self, sp, empty_db=0):
        if empty_db == 1:
            try:
                self.spsessions[sp].execute('reboot empty-db')
            except Exception as e:
                self.step.genWarning("Exception: %s" % e)
        else:
            self.spsessions[sp].execute('write memory', timeout=60)
            self.spsessions[sp].execute('reboot')

        session.waitForAppliancesToReboot([self.spsessions[sp]])
        self.step.genStep("Wait 90 seconds to reboot sps[%s] appliance" % sp)
        time.sleep(90)
        self.step.genStep("Regain appliance session")
        self.spsessions[sp].close()
        self.spsessions[sp] = ApplianceSession(self.sps[sp])

    def reconfigAppliance(self, sp, empty_db=0):
        if empty_db == 1:
            self.step.genStep("Appliance become server mode after reboot empty db, need to config again")
            init_script = self.sps[sp]['init_script'].split('\r\n')
            self.step.genStep("Config appliance MAC, interface and license")
            mac_cmd = [x for x in init_script if 'mac address' in x or 'internal' in x or 'create interface' in x]
            list(map(lambda x: self.spsessions[sp].execute(x), mac_cmd))
            self.step.genStep("Reboot appliance after configured MAC")
            self.rebootAppliance(sp)
            self.step.genStep("Config appliance other settings")
            non_mac_cmd = [x for x in init_script if 'mac address' not in x and 'internal' not in x and 'create interface' not in x]
            list(map(lambda x: self.spsessions[sp].execute(x), non_mac_cmd))
            appliancehelper.set_portal_bindings(self.spsessions[sp])
            self.step.genStep("Reboot appliance after configured Other settings")
            self.rebootAppliance(sp)

    def verifyBootPartition(self, sp, next_version):
        ret = getApplianceVersion(self.spsessions[sp], 'full')
        self.step.genStep("Current VXOA version: %s" % ret)
        self.step.genInfo("Verify appliance current boot: %s, expected: %s" % (ret, next_version))
        assert_equal(ret.strip(), next_version)

    def SystemVxoaMaxTCPMSSTemp(self):
        if not self.beyond817:
            self.step.genInfo("Appliance current version %s does not support TCP MSS test cases, expected 8.1.7 and higher version" % self.orig_version)
            return
        self.before()
        self.configMTU()
        self.enableLocalSubnets()
        self.step.genStep('On appliance A, config max tcp mss')
        self.configMaxTcpMss(self.spsessions[0], self.sp1_max_tcp_mss)

        self.verifyMaxTcpMss(self.spsessions[0], self.sp1_max_tcp_mss, self.tcp_mss_should_match)

        self.step.genStep('On appliance B, config max tcp mss')
        self.configMaxTcpMss(self.spsessions[1], self.sp2_max_tcp_mss)

        self.verifyMaxTcpMss(self.spsessions[1], self.sp2_max_tcp_mss, self.tcp_mss_should_match)

        self.check_tcp_dump(self.spsessions[0], self.sp1_max_tcp_mss, self.sp2_max_tcp_mss, self.tgb, self.tga)
        if self.bidirectional_traffic:
            self.check_tcp_dump(self.spsessions[1], self.sp1_max_tcp_mss, self.sp2_max_tcp_mss, self.tga, self.tgb)

    def tearDown(self):
        try:
            self.step.genStep("Restore settings.")
            if self.beyond817:
                self.restoreMTU()
                abortSendTrafficsByTcpPerf(self.tgb, self.tga)
                self.restoreMaxTcpMss()
                self.after()
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass