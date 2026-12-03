import pytest
from api.common.apmgm_dependency import *
import appliancehelper

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsec_across_build,
    pytest.mark.systemtest_vxoa_ipsec_mini_reg,
    pytest.mark.test_ipsec_setup
]
class TestIpsecSetup(TestCase):
    """
    TE-131:
    ipsec automation across builds
    Install old VXOA version to a appliance, test ipsec with different build on different appliances
    author: lyang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.sp_name = ['VXOA-SPA', 'VXOA-SPB']
        # Appliance current version
        self.step.genStep("Get appliance current version")
        self.vxoa_spa = getApplianceVersion(self.spsessions[0], 'full')
        self.vxoa_spb = getApplianceVersion(self.spsessions[1], 'full')
        self.step.genInfo("vxoa spa version: %s; vxoa spb version: %s" %(self.vxoa_spa, self.vxoa_spb))
        self.step.genStep("Get mix environment with branch newest version")

        # Set a default value for self.vxoa_version when you debug this case
        #

        self.vxoa_version = ''
        self.sp = 0
        self.empty_db = 0
        if "VXOA_BRANCH" in os.environ:
            self.vxoa_version = os.environ["VXOA_BRANCH"]
        assert_false(self.vxoa_version == '')
        self.specified_full_version = appliancehelper.getLatestImageVersion(self.vxoa_version)
        self.image_url = "http://hq-img-srv/builds/latest/image-%s.img" % self.specified_full_version
        self.step.genInfo("Get version branch version, vxoa_version: %s" % self.specified_full_version)

    def __enableLocalSubnet(self):
        # Enable subnet sharing for optimized-flows
        self.step.genStep("Enable subnet sharing for appliances")
        self.spsessions[0].execute("system auto-tunnel enable")
        self.spsessions[0].execute("system auto-subnet add-local-lan  enable")
        self.spsessions[0].execute("system auto-subnet add-local-wan  enable")
        self.spsessions[1].execute("system auto-tunnel enable")
        self.spsessions[1].execute("system auto-subnet add-local-lan  enable")
        self.spsessions[1].execute("system auto-subnet add-local-wan  enable")


    def test_ipsec_setup(self):
        self.__enableLocalSubnet()
        self.step.genStep("Install VXOA %s appliance on %s" % (self.specified_full_version, self.sp_name[self.sp]))
        self.__updateApplianceByCLI(self.spsessions[self.sp], self.image_url)
        assert_true(self.verifyImageInstalled())
        self.step.genStep("Set next boot partition to new installed version and reboot")
        self.__switchPartitionAndRebootAppliance(self.sp, self.specified_full_version, self.empty_db)
        self.step.genStep("Verify appliance %s version is %s after reboot" % (self.sp_name[self.sp], self.specified_full_version))
        current_version = getApplianceVersion(self.spsessions[self.sp], 'full')
        assert_equal(current_version.strip(), self.specified_full_version)

    def verifyImageInstalled(self):
        self.step.genStep("Get appliance %s installed system images and boot parameters" % self.sp_name[self.sp])
        for i in range(30):
            boot_var_s1 = self.getBootVar(self.spsessions[self.sp])
            self.step.genInfo("---------Loop %s: %s." % (i + 1, boot_var_s1['partition']))
            self.step.genInfo("Verify appliance version %s has been installed" % self.specified_full_version)
            if self.specified_full_version in boot_var_s1['partition']:
                return True
            time.sleep(5)
        return False

    def getBootVar(self, sp_session):
        bootvar = {
            'partition': [],
            'last': 1,
            'next': 1
        }
        output = sp_session.execute("show bootvar", timeout=60)
        rows = output.split('\r\n')
        for row in rows:
            #if row.strip().startswith('VXOA'):
            if row.strip().startswith('ECOS'):
                version = row.strip().split()[1]
                bootvar['partition'].append(version)
            elif row.strip().startswith('Last'):
                bootvar['last'] = int(row.strip().split(':')[1])
            elif row.strip().startswith('Next'):
                bootvar['next'] = int(row.strip().split(':')[1])
        return bootvar

    def __updateApplianceByCLI(self, sp_session, image):
        self.step.genStep('Install image: %s' % image)
        cliCmd = 'image install {}'.format(image)
        cliRet = sp_session.execute(cliCmd)

        if "in progress" in cliRet:
            self.step.genStep('Download/Install is in progress')

        self.step.genStep("Wait 15 seconds to check if download is happening")
        time.sleep(15)
        for num in range(1, 50):
            self.step.genStep('Download status check attempt {0}/50'.format(num))
            output = sp_session.execute('show image status')
            percent_complete = int(re.findall(r'Percent complete:\s*([\d+]*)', output, re.M)[0])
            if percent_complete == 100:
                self.step.genStep('Download done')
                break
            else:
                self.step.genStep('Sleep 5 seconds and check again')
                time.sleep(5)

        self.step.genStep('Wait 90 seconds for installing new image')
        time.sleep(90)

    def __switchPartitionAndRebootAppliance(self, sp, next_version, empty_db=0):
        self.__switchPartition(sp, next_version)
        self.__rebootAppliance(sp, empty_db)
        self.__reconfigAppliance(sp, empty_db)
        self.__verifyBootPartition(sp, next_version)

    def __switchPartition(self, sp, next_version):
        boot_var = self.getBootVar(self.spsessions[sp])
        if next_version:
            if boot_var['partition'][0] == next_version:
                next_boot = 1
            else:
                next_boot = 2
            self.step.genInfo("Switch appliance to boot from partition: %s, vxoa: %s" % (next_boot, next_version))
            self.spsessions[sp].execute('boot system %d' % next_boot)

    def __rebootAppliance(self, sp, empty_db=0):
        if empty_db == 1:
            try:
                self.spsessions[sp].execute('reboot empty-db')
            except Exception as e:
                self.step.genWarning("Exception: %s" % e)
        else:
            self.spsessions[sp].execute('write memory', timeout=60)
            self.spsessions[sp].execute('reboot')
        assert_true(session.waitForAppliancesToReboot([self.spsessions[sp]]))
        self.step.genStep("Wait 90 seconds to reboot appliance")
        time.sleep(90)
        self.step.genStep("Regain appliance session")
        self.spsessions[sp].close()
        self.spsessions[sp] = ApplianceSession(self.sps[sp])

    def __reconfigAppliance(self, sp, empty_db=0):
        if empty_db == 1:
            self.step.genStep("Appliance become server mode after reboot empty db, need to config again")
            init_script = self.sps[sp]['init_script'].split('\r\n')
            self.step.genStep("Config appliance MAC, interface and license")
            mac_cmd = [x for x in init_script if 'mac address' in x or 'internal' in x or 'create interface' in x]
            list(map(lambda x: self.spsessions[sp].execute(x), mac_cmd))
            self.step.genStep("Reboot appliance after configured MAC")
            self.__rebootAppliance(sp)
            self.step.genStep("Config appliance other settings")
            non_mac_cmd = [x for x in init_script if 'mac address' not in x and 'internal' not in x and 'create interface' not in x]
            list(map(lambda x: self.spsessions[sp].execute(x), non_mac_cmd))
            self.step.genStep("Reboot appliance after configured Other settings")
            self.__rebootAppliance(sp)

    def __verifyBootPartition(self, sp, next_version):
        ret = getApplianceVersion(self.spsessions[sp], 'full')
        self.step.genStep("Current VXOA version: %s" % ret)
        self.step.genInfo("Verify appliance current boot: %s, expected: %s" % (ret, next_version))
        assert_equal(ret.strip(), next_version)
            
    def tearDown(self):
        list(map(lambda x: x.execute('write memory'), self.spsessions))
        list(map(lambda x: x.close(), self.spsessions))
