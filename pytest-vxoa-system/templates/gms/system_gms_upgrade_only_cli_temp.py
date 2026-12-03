from api.common.gms_dependency import *
import os

class SystemGmsUpgradeOnlyCliTemp(object):
    """
    Steps of this template:
    1. Install GMS with an earlier version using script.
    2. Verify the target version is installed and running.
    3. Upgrade GMS to the latest version directly using script.
    4. Verify the latest version is installed and running.
    author: yizhang
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        self.test_version = None

    def __getCurrentVersion(self):
        """
        Get current appliance version.
        """
        response = self.gms_verify_sess.execute("/home/gms/gms/gmsadmin status")
        version = re.findall(r'Release\s*([\.0-9]*)', response)[0]
        return version
    
    def __installViaScript(self, version):
        """
        Install GMS software using script /root/dailyupdate.sh.
        """
        self.gms_install_sess.execute("/root/dailyupdate.sh -v %s -a testAccount -k HSZDukdhidSkc11ekn2rprKUikrowKBh -b 5.2.5.18603 > %s &" % (version, self.fname))
        self.step.genInfo("Verify the installed GMS software is the expected one and it's running.")
        return self.__getStatus(version)
    
    def __getStatus(self, version):
        for i in range(10):
            self.step.genInfo("==============Try %s===============" % int(i+1))
            self.step.genInfo("Wait for 30 seconds.")
            time.sleep(30)
            response = self.gms_verify_sess.execute("/home/gms/gms/gmsadmin status")
            self.step.genInfo(response)
            act_version = self.__getCurrentVersion()
            if version in act_version:
                if "6.2" in version or "7.1" in version:
                    if "Standalone Server uptime" in response:
                        return True
                else:
                    if "GMS Server is up and servicing requests." in response:
                        return True
        self.step.genInfo(self.gms_verify_sess.execute("cat %s" % self.fname))
        return False
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        host = dict(GmsTestGlobals.getGMSHost())
        host['login'] = 'root'
        host['password'] = os.environ.get('GMS_ROOT_PASSWORD', '<set-gms-root-password>')
        # GMS root session, used to install software
        self.gms_install_sess = session.Gms_Shell(host)
        # Another GMS root session, used to configure file /home/gms/currentVersion.txt and get version
        self.gms_verify_sess = session.Gms_Shell(host)
        self.orig_version = self.__getCurrentVersion()
        self.fname = "SystemGmsUpgradeOnlyCliTemp.out"
        self.step.genInfo("GMS version is: %s" % self.orig_version)
        self.init()
    
    def systemGmsUpgradeOnlyCliTemp(self):
        # Initially installation
        # Fistly switch to 5.2.5.18603, then upgrade to self.test_version
        self.step.genStep("Install GMS with version %s." % self.test_version)
        self.gms_verify_sess.execute("echo '%s' > /home/gms/currentVersion.txt" % self.test_version)
        assert_true(self.__installViaScript(self.test_version))
        
        # Upgrade phrase
        # Upgrade from self.test_version to 7.3 directly
        # A little trick - input text "5.2.5.18603" to /home/gms/currentVersion.txt 
        # Installation script will skip the phrase - switch to 5.2.5.18603, so it can upgrade to 7.3 directly
        self.step.genStep("Upgrade GMS to version 7.3.")
        self.gms_verify_sess.execute("echo '5.2.5.18603' > /home/gms/currentVersion.txt")
        assert_true(self.__installViaScript('7.3'))
        
        self.step.genStep("Wait for another 30 seconds to make sure gms server is still up.")
        assert_true(self.__getStatus('7.3'))
        
    def tearDown(self):
        try:
            self.step.genStep("Restore to original version.")
            assert_true(self.__installViaScript(self.orig_version))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.gms_verify_sess.execute("rm -f %s" % self.fname)
            self.gms_install_sess.close()
            self.gms_verify_sess.close()

