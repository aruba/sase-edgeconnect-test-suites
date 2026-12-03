import pytest
from api.common.gms_dependency import *
from api.common.appliancerestsession import RestURL
import UpgradeAppliance

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.apprebootshutdown,
    pytest.mark.TestAppRebootShutdownSwitchPartition,
    pytest.mark.skip()
]
class TestAppRebootShutdownSwitchPartition(unittest.TestCase):
    """
    Verify the reboot operation with "Switch partition before reboot" checked
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tree = DynaTree()
        self.rs = RebootShutdown()
        self.menu = Menu()
        self.sp = ApMgmGlobals.getOtherAppliance()
        self.spsession = ApplianceSession(self.sp)
    
    def __unifyBranches(self):
        patt = re.compile("\d+\.\d+\.\d+\.\d+_")
        self.par = self.__partition()
        self.tb = GmsTestGlobals.getTestbed().name
        if patt.findall(self.par['active'][1])[0] != patt.findall(self.par['not_active'][1])[0]:
            self.step.genInfo('Build branches are not the same, start unifying branches...')
            imgs = getImages(patt.findall(self.par['active'][1])[0],2)
            if self.par['active'][1] in imgs: imgs.remove(self.par['active'][1])
            version = imgs[0]
            assert_equal(UpgradeAppliance.main(['', '-t', self.tb, '-b', version]), 0)
            time.sleep(60)
            self.orig_par = self.__partition()
        else:
            self.step.genInfo('Build branches are the same.')
            self.orig_par = self.par
        
    def __partition(self):
        result = {}
        dbdata = applianceGet(RestURL.SOFTWARE_VERSIONS, 'yes')
        for data in dbdata:
            if data['active']: result['active'] = [data['partition'], data['build_version']]
            else: result['not_active'] = [data['partition'], data['build_version']]
        self.step.genInfo("Current partition info - %s" % result)
        return result
        
    def __switchAndReboot(self):
        main = self.rs.be.el['gms_reboot_shutdown_dialog']
        self.step.genStep("Open Reboot/Shutdown dialog")
        self.menu.open(self.rs.menu_nav[0], self.rs.menu_nav[1])
        self.step.genStep("Select radiobutton 'Reboot'")
        self.rs.be.radiobutton(ui_name=main['radiobutton def_reboot']).click()
        self.step.genStep("Select checkbox 'Switch partition before reboot'")
        self.rs.be.checkbox(ui_name=main['checkbox def_switch_partition']).set(True)
        self.step.genStep("Click on button 'Reboot Now'")
        self.rs.be.button(ui_name=main['button def_reboot_now']).click()
        assert_true(session.waitForAppliancesToReboot([self.spsession]))
        time.sleep(300)
        
    def test_ApprebootShutdownSwitchPartition(self):
        self.__unifyBranches()
        sel_app = "%s (%s)" % (self.sp['mgmt_addr'], self.sp['name'].upper())
        self.step.genStep("Select appliance %s" % sel_app)
        self.tree.select(sel_app)
        self.__switchAndReboot()
        curr_par = self.__partition()
        self.step.genStep('Verify the partition is switched.')
        self.step.genInfo('Orig_par: %s, curr_par: %s.' % (self.orig_par, curr_par))
        assert_equal(self.orig_par['not_active'], curr_par['active'])

    def tearDown(self):
        try:
            if self.par['active'] != self.__partition()['active']:
                UpgradeAppliance.main(['', '-t', self.tb, '-b', self.par['active'][1]])
                time.sleep(300)
            self.spsession.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
