import pytest
from api.common.apmgm_dependency import *
from selenium.webdriver.common.by import By

pytestmark = [
    pytest.mark.awavx,
    pytest.mark.awart,
    pytest.mark.test_config_wizard_interface_change_mac
]
class TestConfigWizardInterfaceChangeMac(unittest.TestCase):
    """
    VXOA-50728:Verify MAC address of interface can be changed, unassigned and reused by other interface.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
    
    def test_config_wizard_interface_change_mac(self):
        icw = InitConfWizard()
        self.el_section = icw.be.icon(attr=icw.el['icon sec_wizard_dlg']).xpath

        un_assign = 'Unassigned'
        intf_macs = applianceGetByIndex(RestURL.INTERFACES, icw.test_app)[5]['dynamic']['macAssignments']
        for key, value in list(intf_macs.items()):
            if value != un_assign:
                intf = key
                break
        intf_mac = intf_macs[intf]
        self.step.genStep("Change mac of {} to unassigned.".format(intf))
        icw.tb.set(intf, {icw.el['table mac']:un_assign})

        self.step.genStep('Click button save and verify dialog of rebooting appliance is popped out.')
        icw.be.button(ui_name=icw.el['button def_save'], section=self.el_section).click(2)
        assert_true(icw.be.text(ui_name=icw.el['text reboot_app']).is_displayed())

        self.step.genStep('Click button reboot later and verify the mac is changed to "unassigned" through checking web UI and rest URL.')
        icw.be.button(ui_name=icw.el['button reboot_later']).click(3)
        icw.menu.select()
        tb_dt = icw.tb.data()
        for td in tb_dt:
            if td[0] == intf:
                assert_equal(td[1], un_assign)
        cur_mac = applianceGetByIndex(RestURL.INTERFACES, icw.test_app)[5]['dynamic']['macAssignments'][intf]
        assert_equal(cur_mac, '')

        self.step.genStep('Change mac of {} to "{}".'.format(intf, intf_mac))
        icw.tb.set(intf, {icw.el['table mac']: intf_mac})

        self.step.genStep('Click button save and reboot.')
        icw.be.button(ui_name=icw.el['button def_save'], section=self.el_section).click(1)
        icw.be.button(ui_name=icw.el['button reboot_now']).click(2)
        assert_true(icw.be.text(ui_name=icw.el['text rebooting']).is_displayed())

        self.step.genStep('Wait appliance to up.')
        icw.be.wait(300).until(icw.be.ec.presence_of_element_located((By.ID, icw.be.el['vxoa_login']['id login'])))
        self.step.genStep('Verify the mac is restored through checking web UI and rest URL.')
        assert_true(Login().login())
        tb_dt = icw.tb.data()
        for td in tb_dt:
            if td[0] == intf:
                assert_equal(td[1], intf_mac)
        cur_mac = applianceGetByIndex(RestURL.INTERFACES, icw.test_app)[5]['dynamic']['macAssignments'][intf]
        assert_equal(cur_mac, intf_mac)

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()