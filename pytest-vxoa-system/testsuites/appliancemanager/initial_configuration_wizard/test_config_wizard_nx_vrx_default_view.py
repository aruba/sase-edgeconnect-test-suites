import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.awanx,
    pytest.mark.awavr,
    pytest.mark.test_config_wizard_nx_vrx_default_view
]
class TestConfigWizardNxVrxDefaultView(unittest.TestCase):
    """
    VXOA-50727:Verify default view of "Configuration Wizard" is right for NX and VRX.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
    
    def test_config_wizard_nx_vrx_default_view(self):
        icw = InitConfWizard()
        whole_dlg = icw.be.icon(attr=icw.el['icon sec_wizard_dlg'])
        self.el_section = whole_dlg.xpath

        self.step.genStep("Verify the title is '%s'." % icw.el['text title'])
        assert_true(icw.be.text(ui_name=icw.el['text title'], section=self.el_section).is_displayed())

        elements = iter(icw.be.dict_filter(icw.el, ['inputbox def_', 'checkbox def_', 'text def_', 'button def_']).items())
        for key,val in elements:
            if key != 'text def_mac_assign':
                self.step.genStep("Verify '%s' is displayed and enabled." % val)
                tgt_el = icw.be.auto_detect(element_type=key, ui_name=val, section=self.el_section)
                assert_true(tgt_el.is_displayed())
                if key != 'button def_save':
                    assert_true(tgt_el.is_enabled())

        self.step.genStep('Verify MAC Address table is not showed.')
        assert_false(icw.be.text(ui_name=icw.el['text def_mac_assign'], section=self.el_section).is_displayed())
    
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()