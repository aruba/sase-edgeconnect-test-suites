import lab_credentials
from api.common.apmgm_dependency import *
import UpgradeAppliance
import appliancehelper

class SystemVxoaUpgradeInteropCliTemp(object):
    """
    Precondition:
    Upgrade both appliances to specific version defined by environment variable INTEROP_SPECIFIC_VERSION using upgrade script
    Steps of this template:
    1. Upgrade appliance A with an earlier version using CLI.
    2. Verify alarm "Tunnel software version mismatch" is generated.
    3. Send traffic between tga and tgb.
    4. Verify output of "show tunnel <tunnel_name> stats flow": Active/Accelerated TCP Flow is 1.
    5. Abort the traffic.
    6. Configure ACL, Route Policy, QoS Policy, Optimization Policy, Subnets, TCP auto-opt, Deployment on appliance.
    7. Upgrade appliance A with the vxoa of specific version using CLI.
    8. Verify alarm "Tunnel software version mismatch" is disappeared.
    9. Send traffic between tga and tgb.
    10. Verify output of "show tunnel <tunnel_name> stats flow": Active/Accelerated TCP Flow is 1.
    11. Abort the traffic.
    12. Verify things created in step#6 still exist.
    13. Restore all appliances to the specific version using upgrade script.
    author: yizhang
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        self.test_version = None

    def __getCurrentVersion(self):
        """
        Get current appliance version.
        """
        self.spssession.close()
        self.spssession = ApplianceSession(self.sp1)
        response = self.spssession.execute("show version")
        version = re.findall(r'VXOA ([0-9\._]+)', response)[0]
        self.step.genInfo("Current version: %s." % version)
        return version

    def __installImage(self):
        """
        Upgrade appliance with specific image version using CLI.
        """
        self.step.genInfo("Image '%s' will be installed." % self.image)
        self.step.genInfo(self.spssession.execute("image upgrade http://%s/builds/latest/image-%s.img" % (self.img_srv, self.image)))
        self.step.genInfo("Wait for a few minutes.")
        result = session.waitForAppliancesToReboot([self.spssession], unreachableTimeout=300, rebootTimeout=300)
        if not result:
            self.step.genInfo("Upgrade was failed for this reason: %s." % self.spssession.execute("show image status"))
        assert_true(result)
        time.sleep(180)
    
    def __verifyFlow(self, verifyNoLoss=0):
        """
        Send TCP flow and verify "Accelerated TCP Flow" and "Active TCP Flow" are all 1.
        """
        self.step.genInfo("Get init loss summary.")
        init_loss = []
        for sess in [self.spssession, self.spssession_b]:
            applianceCliToShell(sess)
            # Reset loss
            sess.execute("tunbug lr")
            # Get initial loss
            init_loss.append(sess.execute("tunbug l1"))
            applianceShellToCli(sess)
        self.step.genInfo("Send TCP traffic.")
        sendTrafficsOnPortsByIperf(self.tgs[0], self.tgs[1], ['2401'])
        time.sleep(60)
        cmd = "show tunnel %s stats flow" % self.tn
        self.step.genInfo("Run command '%s'." % cmd)
        response = self.spssession.execute(cmd)
        self.step.genInfo("Verify flow info is correct: %s." % response)
        accel_flow = re.findall(r'Accelerated TCP Flow :.*(\d+)', response)[0]
        active_flow = re.findall(r'Active TCP Flow :.*(\d+)', response)[0]
        assert_true(int(active_flow) >= 1)
        if '6.' in self.image[:2] or "5.2" in self.image[:3] or (compareApplianceVersion(self.spssession, (lab_credentials.get('ip_0330'))) and not compareApplianceVersion(self.spssession, (lab_credentials.get('ip_0339')))):
            assert_equal(accel_flow, '0')
        else:
            assert_equal(accel_flow, '1')
        self.step.genInfo("Get running loss summary.")
        run_loss = []
        for sess in [self.spssession, self.spssession_b]:
            applianceCliToShell(sess)
            # Get loss after traffic running for 1 minute
            run_loss.append(sess.execute("tunbug l2"))
            applianceShellToCli(sess)
        self.step.genInfo("Abort traffic.")
        abortSendTrafficsByIperf(self.tgs[0], self.tgs[1])
        self.step.genInfo("Verify there's no loss for the traffic.")
        self.step.genInfo("Init loss: %s, run loss: %s." % (init_loss, run_loss))
        if verifyNoLoss:
            for info in init_loss:
                assert_true(info.strip() == "")
            # Example of run_loss:
            # run loss: ['Delta (current-baseline) packet loss summary:\r\n
            #             LAN Tx zci fifo full              :           36\r\n
            #             POC Rx dup pkt                    :            1',
            #            'Delta (current-baseline) packet loss summary:\r\n
            #             No internal packet loss']
            # Validate if the number of packet loss(except zci) exceeds 1
            for info in run_loss:
                flag = True
                if "No internal packet loss" not in info:
                    items = [_f for _f in info.splitlines() if _f]
                    for item in items:
                        if "zci" not in item.lower() and 'loss summary' not in item.lower():
                            type_packet_loss, num_packet_loss = re.findall(r'(.*)\s+:\s+(\d+)', item)[0]
                            if int(num_packet_loss) > 1:
                                flag = False
                                break
                            assert_true(flag, 'Number of packet loss "%s" is more than 1' % type_packet_loss.strip())

    def __configRules(self):
        """
        Configure ACL, Route Policy, Optimization Policy, QoS Policy rules using CLI.
        """
        self.step.genInfo("Add ACL.")
        self.spssession.execute("access-list %s %s permit protocol ip any any" % (self.acl_name, self.priority))
        self.step.genInfo("Add Route Policy.")
        self.spssession.execute("route-map %s %s match acl %s" % (self.map_name, self.priority, self.acl_name))
        self.spssession.execute("route-map %s %s set tunnel %s" % (self.map_name, self.priority, self.tn))
        self.step.genInfo("Add Optimization Policy.")
        self.spssession.execute("opt-map %s %s match acl %s" % (self.map_name, self.priority, self.acl_name))
        if "5.2" in self.test_version:
            self.spssession.execute("opt-map %s %s set protocol-specific none network-memory balanced payload enable tcp enable" % (self.map_name, self.priority))
        else:
            self.spssession.execute("opt-map %s %s set protocol-specific none network-memory balanced payload enable header enable tcp enable" % (self.map_name, self.priority))
        self.step.genInfo("Add QoS Policy.")
        self.spssession.execute("qos-map %s %s match acl %s" % (self.map_name, self.priority, self.acl_name))
        self.spssession.execute("qos-map %s %s set traffic-class 1 lan-qos trust-lan wan-qos trust-lan" % (self.map_name, self.priority))
        if not self.test_version.startswith('5.') and not self.test_version.startswith('6.0'):
            self.step.genInfo("Add subnet rule.")
            if self.beyond83:
                self.spssession.execute("subnet %s" % self.subnet_ipmask)
            else:
                self.spssession.execute("subnet %s advertize enable" % self.subnet_ipmask)
            self.step.genInfo("Change TCP auto optimization option.")
            if self.auto_opt == 'no': self.spssession.execute("system auto-syn disable")
            else: self.spssession.execute("system auto-syn enable")
        if not self.test_version.startswith('5.') and not self.test_version.startswith('6.'):
            self.step.genInfo("Add a sub-interface for deployment.")
            self.spssession.execute("interface bvi0:1 ip address %s /24 nexthop %s" % (self.ipaddr, self.nexthop))
        self.step.genInfo("Write memory.")
        self.spssession.execute("write memory")
    
    def __verifyRules(self):
        """
        Verify configured ACL, Route Policy, Optimization Policy, QoS Policy still exist.
        """
        self.step.genInfo("Verify ACL rule exists.")
        response = self.spssession.execute("show access-list %s" % self.acl_name)
        assert_true(self.acl_name in response and self.priority in response)
        self.step.genInfo("Verify Route Policy exists.")
        response = self.spssession.execute("show route-map %s %s" % (self.map_name, self.priority))
        assert_true(self.acl_name in response and self.tn in response)
        self.step.genInfo("Verify Optimizaiton Policy exists.")
        response = self.spssession.execute("show opt-map %s %s" % (self.map_name, self.priority))
        assert_true(self.acl_name in response)
        self.step.genInfo("Verify QoS Policy exists.")
        response = self.spssession.execute("show qos-map %s %s" % (self.map_name, self.priority))
        assert_true(self.acl_name in response)
        if not self.test_version.startswith('5.') and not self.test_version.startswith('6.0'):
            self.step.genInfo("Verify Subnet rule exists.")
            response = self.spssession.execute("show subnet")
            assert_true(self.subnet_ipmask in response)
            self.step.genInfo("Verify TCP auto optimization options is correct.")
            system_info = getSystemInfo(self.spssession)
            assert_equal(system_info['Auto SYN Enabled'], self.auto_opt)
        if not self.test_version.startswith('5.') and not self.test_version.startswith('6.'):
            self.step.genInfo("Verify sub-interface in deployment exists.")
            response = self.spssession.execute("show interfaces bvi0")
            assert_true('bvi0:1' in response and self.ipaddr in response)

    def __verifyTunnelUp(self):
        tunnel_dict = getTunnelInfo(self.spssession)
        assert_true('up' in tunnel_dict['Oper'].lower())
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.tb = GmsTestGlobals.getTestbed().name
        self.sp1 = ApMgmGlobals.getAppliance()
        self.sp2 = ApMgmGlobals.getOtherAppliance()
        self.spssession = ApplianceSession(self.sp1)
        self.spssession_b = ApplianceSession(self.sp2)
        self.tn = "gms_%s_%s" % (self.sp1['name'].upper(), self.sp2['name'].upper())
        self.acl_name = genRandomChar('alphabet', 8)
        self.map_name = genRandomChar('alphabet', 8)
        self.priority = str(random.randint(1, 1000))
        self.subnet_ipmask = "%s.%s.%s.0/24" % (random.randint(1,126), random.randint(0,255), random.randint(0,255))
        self.auto_opt = random.choice(['yes', 'no'])
        prefix = "%s.%s.%s" % (random.randint(1,126), random.randint(0,255), random.randint(0,255))
        self.ipaddr = "%s.20" % prefix
        self.nexthop = "%s.1" % prefix
        self.orig_version = ApMgmGlobals.getApVer()
        self.final_version = os.environ['INTEROP_SPECIFIC_VERSION'] if "INTEROP_SPECIFIC_VERSION" in os.environ else ApMgmGlobals.getApVer()
        self.img_srv = self.drive_data['img_srv'][1]
        self.image_url = "http://" + self.img_srv + "/builds/releases/%s/image-%s.zip"
        self.tgs = createAllTgInfos()
        self.skip_errors = True
        self.init()
        self.beyondTestVersion = compareApplianceVersion(self.spssession, self.test_version)
        self.beyond83 = compareApplianceVersion(self.spssession, '8.3')

    def systemVxoaUpgradeInteropCliTemp(self):
        if self.beyondTestVersion:
            self.interoptUpgradeTest()
        else:
            self.step.genStep("Test version is newer than the current version, so skip the upgrade test.")
            pass

    def interoptUpgradeTest(self):
        self.step.genStep("Initializing...")
        if self.__getCurrentVersion() != self.final_version:
            UpgradeAppliance.main(['', '-t', self.tb, '-b', self.final_version])
            self.spssession.close()
            self.spssession_b.close()
            self.spssession = ApplianceSession(self.sp1)
            self.spssession_b = ApplianceSession(self.sp2)
        
        self.step.genStep("Upgrade appliance with an earlier version %s using CLI." % self.test_version)
        self.image = self.test_version
        image_url = self.image_url % (self.image, self.image)
        UpgradeAppliance.upgrade_func(self.spssession, self.image, image_url)
        self.step.genInfo("Wait for 180 seconds.")
        time.sleep(180)
        self.spssession.close()
        self.spssession = ApplianceSession(self.sp1)
        self.spssession_b.close()
        self.spssession_b = ApplianceSession(self.sp2)
        
        self.step.genStep("Verify appliance is installed correctly.")
        assert_true(self.test_version in self.__getCurrentVersion())

        self.step.genStep("Verify tunnel is up.")
        self.__verifyTunnelUp()
        
        self.step.genStep('Verify alarm "Tunnel software version mismatch" is generated.')
        act_alarm = self.spssession.execute("show alarms")
        exp_alarm = "software version mismatch"
        exp_alarm_816 = "tunnel_version_mismatch"
        self.step.genInfo(act_alarm)
        assert_true(exp_alarm in act_alarm.lower() or exp_alarm_816 in act_alarm.lower())
        
        self.step.genStep("Send flow and verify flow info 'Active TCP Flow' and 'Accelerated TCP Flow' are all 1.")
        configSubnetsSharing(self.spssession, status="enable")
        configSubnetsSharing(self.spssession_b, status="enable")
        configLocalSubnetsSharing(self.spssession, status="enable", side='both')
        configLocalSubnetsSharing(self.spssession_b, status="enable", side='both')
        self.__verifyFlow()
        
        self.step.genStep("Configure ACL, Route Policy, QoS Policy, Optimization Policy on appliance.")
        self.__configRules()
        
        self.step.genStep("Verify all rules are created.")
        self.__verifyRules()
        
        self.step.genStep("Upgrade appliance with the latest version vxoa using CLI.")
        self.image = self.final_version
        self.__installImage()
        
        self.step.genStep("Verify appliance is upgraded to version %s." % self.final_version)
        assert_equal(self.final_version, self.__getCurrentVersion())

        self.step.genStep("Verify tunnel is up.")
        self.__verifyTunnelUp()
        
        self.step.genStep('Verify alarm "Tunnel software version mismatch" is disappeared.')
        act_alarm = self.spssession.execute("show alarms")
        self.step.genInfo(act_alarm)
        assert_true(exp_alarm not in act_alarm)
        
        self.step.genStep("Send flow and verify flow info 'Active TCP Flow' and 'Accelerated TCP Flow' are all 1 and no loss is found.")
        self.__verifyFlow(verifyNoLoss=1)
        
        self.step.genStep("Verify all rules still exist.")
        self.__verifyRules()
        
    def tearDown(self):
        try:
            if self.beyondTestVersion:
                if self.final_version not in applianceGet(RestURL.SYSTEM_INFO)['release']:
                    self.step.genStep('Restore all appliances to the final version.')
                    UpgradeAppliance.main(['', '-t', self.tb, '-b', self.final_version])
                    abortSendTrafficsByIperf(self.tgs[0], self.tgs[1])
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            clearAllTgInfos(self.tgs)
            self.spssession.close()
            self.spssession_b.close()
