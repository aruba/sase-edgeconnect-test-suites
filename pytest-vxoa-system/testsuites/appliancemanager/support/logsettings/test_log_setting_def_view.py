import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.support,
    pytest.mark.logsettings,
    pytest.mark.TestLogSettingsDefView
]
class TestLogSettingsDefView(unittest.TestCase):
    """
    Verify the default view of web 'Log Settings' is right.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
    
    def test_LogSettingsDefView(self):
        als = SupportLogSetting()
        els_list = []
        els_list.append([als.be.dict_filter(als.ens, ['button']), None])
        els_list.append([als.be.dict_filter(als.ens, ['text title', 'log_set', 'log_cfg']), als.be.icon(attr=als.ens['section log_section_cfg']).xpath])
        els_list.append([als.be.dict_filter(als.ens, ['log_fac']), als.be.icon(attr=als.ens['section log_section_fac']).xpath])
        els_list.append([als.be.dict_filter(als.ens, ['log_receiver']), als.be.icon(attr=als.ens['section log_section_receiver']).xpath])
        for sec in els_list:
            for key, val in list(sec[0].items()):
                self.step.genStep('Verify element %s is displayed.' % key)
                assert_true(als.be.auto_detect(element_type=key, ui_name=val, section=sec[1]).is_displayed())
        
        self.step.genStep('Verify buttons "Apply" and "Cancel" are disabled.')
        assert_false(als.be.button(ui_name=als.ens['button apply']).is_enabled())
        assert_false(als.be.button(ui_name=als.ens['button cancel']).is_enabled())
        
        self.step.genStep('Verify button "Add" is enabled.')
        assert_true(als.be.button(ui_name=als.ens['button def_add']).is_enabled())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
