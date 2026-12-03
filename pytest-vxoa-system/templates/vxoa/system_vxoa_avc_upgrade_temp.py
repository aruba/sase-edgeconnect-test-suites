from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
import UpgradeAppliance
import appliancehelper

class SystemVxoaAvcUpgradeTemp(unittest.TestCase):
    """
    Steps of this template:
    1.Upgrade appliance to 6.x/7.x/8.0
    2.Verify appliances version
    3.Add ACL Policy
    4.Add Qos Policy
    5.Add Route policy
    6.Add Opt policy
    7.Upgrade appliance to 8.1
    8.Verify appliances version
    9.Verify all policies config parameters in 8.1

    author: xkong
    """
    #Overload the 'init' method to initialize or change variable
    def init(self):
        self.test_version = None

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createSpecificTgInfos(["tga", "tgb"])
        self.acl_name = genRandomChar("alphabet", 8)
        self.tb = GmsTestGlobals.getTestbed().name
        self.orig_version = ApMgmGlobals.getApVer()
        self.image_url = "http://mi3/builds/latest/%s/image-%s.img"
        self.init()

    def systemVxoaAvcUpgradeTemp(self):
        self.step.genStep("Fresh install appliances to %s using upgrade script." % self.test_version)
        image_url = self.image_url % (self.test_version, self.test_version)
        UpgradeAppliance.upgrade_func(self.spsessions[0], self.test_version, image_url)
        UpgradeAppliance.upgrade_func(self.spsessions[1], self.test_version, image_url)

        if self.test_version.startswith("7.3"):
            self.__installFor7Dot3Version()

        self.__verifyAppliancesVersion(self.test_version)

        self.__configACLPolicy()
        self.__configQosPolicy()
        self.__configRoutePolicy()
        self.__configOptPolicy()

        self.__verifyAclRules()
        self.__verifyQosRules()
        self.__verifyRouteRules()
        self.__verifyOptRules()

        self.step.genInfo('Upgrade appliance to %s' % (self.orig_version))
        self.image_url = "http://hq-img-srv/builds/latest/image-%s.img"
        self.__upgradeApplianceAndSaveDBData()

        self.__verifyAppliancesVersion(self.orig_version)

        self.__verifyAclRules()
        self.__verifyQosRules()
        self.__verifyRouteRules()
        self.__verifyOptRules()

    def __installFor7Dot3Version(self):
        #Fix:using the inline-route mode upgrade to 7.3,the mode was changed to server
        list(map(lambda x: x.close(), self.spsessions))
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # self.step.genStep("Carry out 'reboot empty-db' on the appliances")
        for i,spsession in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            try:
                spsession.execute('reboot empty-db')
            except Exception as e:
                self.step.genWarning("Exception: %s" % e)
            finally:
                result = session.waitForAppliancesToReboot([spsession], unreachableTimeout=300,rebootTimeout=300)
                time.sleep(10)
                spsession.close()
                spsession = ApplianceSession(self.sps[i])
                if not result:
                    self.step.genInfo("Reboot empty-db on %s was failed." % app)
                assert_true(result)

            cmds = [x for x in self.tgs[i]['init_script'].split('\r\n') if x.startswith('system') or x.startswith('hostname') or x.startswith('interface')or x.startswith('license') or x.startswith('web') or x.startswith('no')]
            list(map(lambda x: spsession.execute(x), cmds))
            spsession.execute('wr m')
            spsession.execute('reboot')
            self.step.genInfo("Waiting fo 90 seconds.")
            time.sleep(90)

    def __configACLPolicy(self):
        self.__deleteAllACLPolicies()
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            self.step.genStep("Add a ACL %s and ACL policy on appliance %s" % (self.acl_name,app))
            sess.execute('access-list %s 10 permit protocol ip any any app https' % (self.acl_name))
        time.sleep(3)

    def __verifyAclRules(self):
        """
        Verify configured Opt Map still exist.
        """
        self.step.genInfo("Verify ACL Policy rule exists.")
        response = self.spsessions[0].execute("show access-list %s" % self.acl_name)
        assert_true(self.acl_name in response)

    def __configRoutePolicy(self):
        #Add route policy both appliance, so as that flow traffic can pass though tunnel.
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match acl %s' % self.acl_name)
            sess.execute('route-map map1 10 set auto-optimize if-down pass-through')
        time.sleep(3)

    def __verifyRouteRules(self):
        """
        Verify configured Opt Map still exist.
        """
        self.step.genInfo("Verify Route Policy rule exists.")
        response = self.spsessions[0].execute("show route-map map1 10")
        assert_true(self.acl_name in response)

    def __configQosPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteQoSPolicies(sess)
            self.step.genStep("Using the acl %s to add QOS policy on appliance %s " % (self.acl_name, app))
            sess.execute('qos-map map1 10 match acl %s' % self.acl_name)
            sess.execute('qos-map map1 10 set traffic-class 1 lan-qos trust-lan wan-qos trust-lan')
        time.sleep(3)

    def __verifyQosRules(self):
        """
        Verify configured Opt Map still exist.
        """
        self.step.genInfo("Verify Qos Policy rule exists.")
        response = self.spsessions[0].execute("show qos-map map1 10")
        assert_true(self.acl_name in response)

    def __configOptPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteOptPolicies(sess)
            self.step.genStep("Using the acl %s to add Opt policy on appliance %s " % (self.acl_name, app))
            sess.execute('opt-map map1 10 match acl %s' % self.acl_name)
            self.step.genStep('Set default opt rule')
            sess.execute('opt-map map1 10 set protocol-specific none network-memory balanced payload enable header enable tcp enable')
        time.sleep(3)

    def __verifyOptRules(self):
        """
        Verify configured Opt Map still exist.
        """
        self.step.genInfo("Verify Opt Policy rule exists.")
        response = self.spsessions[0].execute("show opt-map map1 10")
        assert_true(self.acl_name in response)

    def __upgradeApplianceAndSaveDBData(self):
        for session in self.spsessions:
            isInstallDone = self.__installImage(self.orig_version,session)
            if isInstallDone:
                self.__rebootAppliance(session)

    def __installImage(self, image, spssession):
        self.step.genStep("Image '%s' will be installed." % image)
        spssession.execute("image boot next")
        cliRet = spssession.execute('image install %s' % (self.image_url % (image)))
        if "in progress" in cliRet:
            self.step.genInfo('Download and Install in progress.')

        self.step.genStep('Wait 15 seconds to check if download is happening.')
        time.sleep(5)
        cnt = 0
        while cnt < 20:
            time.sleep(10)
            cliRet = spssession.execute('show image status')
            cnt += 1
            if "The image file is not found" in cliRet:
                self.step.genInfo("The image file is not found.")
                return False
            elif not 'Downloading' in cliRet:
                self.step.genInfo('Download done.')
                break
            else:
                self.step.genInfo('Download status check attempt %s.' % cnt)

        if cnt == 20:
            return False

        self.step.genStep('Wait 25 seconds to check if install is happening.')
        cnt = 0
        time.sleep(15)
        while cnt < 20:
            time.sleep(10)
            cliRet = spssession.execute('show image')
            cnt += 1
            if not 'ERROR' in cliRet:
                self.step.genInfo('Install done.')
                break
            else:
                self.step.genInfo('Install status check attempt %s.' % cnt)

        if cnt == 20:
            return False
        else:
            return True

    def __rebootAppliance(self, spssession):
        try:
            spssession.execute('write memory')
            self.step.genInfo(spssession.execute("reboot"))
            time.sleep(2)
        except Exception as e:
            pass
        session.waitForAppliancesToReboot([spssession])
        time.sleep(20)

    def __getCurrentVersion(self, session, sps):
        """
        Get current appliance version.
        """
        response = session.execute("show version concise")
        version = re.findall(r'VXOA ([0-9\._]+)', response)[0]
        self.step.genInfo("Current version: %s." % (version))
        return version

    def __verifyAppliancesVersion(self, expected, message=None):
        list(map(lambda x: x.close(), self.spsessions))
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        for i,session in enumerate(self.spsessions):
             self.step.genStep('Verify appliance is installed correctly - expected version %s' % (expected))
             actual = self.__getCurrentVersion(session, self.sps[i])
             assert_equal(actual, expected)

    def __checkApplianceVersionIsOld(self):
        session_checked = []
        for i,session in enumerate(self.spsessions):
            currentVersion = self.__getCurrentVersion(session, self.sps[i])
            if currentVersion != self.orig_version:
                self.step.genStep('Restore all appliances to the latest version.')
                session.execute("boot system next")
                session.execute("wr m")
                session.execute("reboot noconfirm")
                session_checked.append(session)
                # UpgradeAppliance.upgrade_func(session, self.orig_version, self.image_url % (self.orig_version,self.orig_version))
        session.waitForAppliancesToReboot(session_checked)

    def __deleteAllACLPolicies(self):
        for i,spsession in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            self.step.genStep('Delete ACL policy on appliance %s' % app)
            response = spsession.execute("show access-list")
            acl = re.findall(r'ACL (.*) configuration', response)
            list(map(lambda x: spsession.execute("no access-list %s" % x), acl))

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            deleteRoutePolicies(self.spsessions[0])
            deleteRoutePolicies(self.spsessions[1])
            deleteQoSPolicies(self.spsessions[0])
            deleteQoSPolicies(self.spsessions[1])
            deleteOptPolicies(self.spsessions[0])
            deleteOptPolicies(self.spsessions[1])
            self.__deleteAllACLPolicies()
            self.__checkApplianceVersionIsOld()
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


