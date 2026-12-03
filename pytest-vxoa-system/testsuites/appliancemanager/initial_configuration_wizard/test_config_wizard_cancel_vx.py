import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.awavx,
    pytest.mark.awart,
    pytest.mark.test_config_wizard_cancel_vx
]
class TestConfigWizardCancelVx(unittest.TestCase):
    """
    VXOA-50788:Verify button cancel works well in model VX.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
    
    def test_config_wizard_cancel_vx(self):
        self.step.genStep('Get original value of configuration wizard.')
        icw = InitConfWizard()
        dlg_elmt = icw.be.icon(attr=icw.el['icon sec_wizard_dlg'])
        self.el_section = dlg_elmt.xpath
        ipb_host_name = icw.be.inputbox(ui_name=icw.el['inputbox def_app_name'], section=self.el_section)
        org_host_name = ipb_host_name.value
        org_intf_mac = icw.tb.data()
        ipb_account = icw.be.inputbox(ui_name=icw.el['inputbox def_account_name'], section=self.el_section)
        ipb_key = icw.be.inputbox(ui_name=icw.el['inputbox def_account_name'], section=self.el_section, num=2)
        ipb_tag = icw.be.inputbox(ui_name=icw.el['inputbox def_account_name'], section=self.el_section, num=3)
        org_account = ipb_account.value
        org_key = ipb_key.value
        org_tag = ipb_tag.value

        self.step.genStep('Change every thing of configuration wizard.')
        ipb_host_name.set('VXOA-50788-name')
        for intf in [x[0] for x in org_intf_mac]:
            icw.tb.set(intf, {icw.el['table mac']:'Unassigned'})
        ipb_account.set('VXOA-50788-account')
        ipb_key.set('VXOA-50788-keyVXOA-50788-keyVXOA-50788-keyVXOA-50788-key')
        ipb_tag.set('VXOA-50788-tag')

        self.step.genStep('Verify button cancel is enabled.')
        btn_cancel = icw.be.button(ui_name=icw.el['button def_cancel'], section=self.el_section)
        assert_true(btn_cancel.is_enabled())

        self.step.genStep('Click button cancel and verify test dialog is closed.')
        btn_cancel.click()
        assert_true(icw.be.ec.invisibility_of_element(dlg_elmt.loc))

        self.step.genStep('Reopen test dialog and verify every thing is restored.')
        icw.menu.select()
        time.sleep(3)
        assert_equal(org_host_name, icw.be.inputbox(ui_name=icw.el['inputbox def_app_name'], section=self.el_section).value)
        cur_td = icw.tb.data()
        assert_equal(org_intf_mac, cur_td)
        assert_equal(org_account, icw.be.inputbox(ui_name=icw.el['inputbox def_account_name'], section=self.el_section).value)
        assert_equal(org_key, icw.be.inputbox(ui_name=icw.el['inputbox def_account_name'], num=2, section=self.el_section).value)
        assert_equal(org_tag, icw.be.inputbox(ui_name=icw.el['inputbox def_account_name'], num=3, section=self.el_section).value)
        icw.be.button(ui_name=icw.el['button def_cancel'], section=self.el_section)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()