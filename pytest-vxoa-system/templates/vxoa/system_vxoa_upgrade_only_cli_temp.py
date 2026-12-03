from api.common.apmgm_dependency import *
import UpgradeAppliance
import appliancehelper

class SystemVxoaUpgradeOnlyCliTemp(object):
    """
    Steps of this template:
    1. Fresh install appliances with an earlier version using upgrade script
    2. Upgrade appliance to the latest version using CLI
       # image boot next
       # image install <vxoa_url>
    3. Reboot the appliance, but don't save the changes
       # reboot
       Configuration has been modified; save first? [yes] no
       Configuration changes not saved, and will be lost.
    4. Verify appliance is upgraded to the latest version
    5. Restore all appliances to the latest version
    author: yizhang
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        self.test_version = None

    def __getCurrentVersion(self):
        if self.spssession: self.spssession.close()
        self.spssession = ApplianceSession(ApMgmGlobals.getAppliance())
        response = self.spssession.execute("show version")
        #version = re.findall(r'VXOA ([0-9\._]+)', response)[0]
        version = re.search(r'(ECOS|VXOA) ([0-9\._]+)', response)
        assert_true(version)
        version = version.group(2)
        self.step.genInfo("Current version: %s." % version)
        return version

    def __installImage(self, image):
        self.step.genStep("Image '%s' will be installed." % image)
        self.spssession.execute("image boot next")
        cliRet = self.spssession.execute("image install http://%s/builds/latest/image-%s.img" % (self.img_srv, image))
        if "in progress" in cliRet:
            self.step.genInfo('Download and Install in progress.')
        
        self.step.genStep('Wait 15 seconds to check if download is happening.')
        time.sleep(5)
        cnt = 0
        while cnt < 20:
            time.sleep(10)
            cliRet = self.spssession.execute('show image status')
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
            cliRet = self.spssession.execute('show image')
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
    
    def __rebootWithoutSaving(self):
        try:
            self.step.genInfo(self.spssession.execute("reboot"))
            time.sleep(2)
            self.step.genInfo(self.spssession.execute("no"))
        except Exception as e:
            pass
        session.waitForAppliancesToReboot([self.spssession])
        time.sleep(20)
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.spssession = ApplianceSession(ApMgmGlobals.getAppliance())
        self.tb = GmsTestGlobals.getTestbed().name
        self.orig_version = ApMgmGlobals.getApVer()
        self.img_srv = self.drive_data['img_srv'][1]
        self.image_url = "http://" + self.img_srv + "/builds/releases/%s/image-%s.zip"
        self.skip_errors = True

        self.init()
        self.beyondTestVersion = compareApplianceVersion(self.spssession, self.test_version)

    def systemVxoaUpgradeOnlyCliTemp(self):
        if self.beyondTestVersion:
            self.upgradeTest()
        else:
            self.step.genStep("Test version is newer than the current version, so skip the upgrade test.")
            pass
    
    def upgradeTest(self):
        self.step.genStep("Fresh install appliances to %s using upgrade script." % self.test_version)
        image_url = self.image_url % (self.test_version, self.test_version)
        UpgradeAppliance.upgrade_func(self.spssession, self.test_version, image_url)
        
        self.step.genStep("Verify appliance is installed correctly.")
        assert_true(self.test_version in self.__getCurrentVersion())
        
        self.step.genStep("Upgrade appliance to the latest version %s using CLI." % self.orig_version)
        assert_true(self.__installImage(self.orig_version))
        
        self.step.genStep("Reboot appliance, but don't save the changes.")
        self.__rebootWithoutSaving()
        
        self.step.genStep("Verify appliance is upgraded to the latest version.")
        cur_version = self.__getCurrentVersion()
        assert_equal(cur_version, self.orig_version)
        
    def tearDown(self):
        try:
            self.spssession.close()
            if self.beyondTestVersion:
                if self.orig_version not in applianceGet(RestURL.SYSTEM_INFO)['release']:
                    self.step.genStep('Restore all appliances to the latest version.')
                    UpgradeAppliance.main(['', '-t', self.tb, '-b', self.orig_version])
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass
