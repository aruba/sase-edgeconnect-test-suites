import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.change_log_level,
    pytest.mark.test_clg_save
]
class TestChangeLogLevelSave(unittest.TestCase):
    """
    GMS-10623:Verify every level of log can be selected and saved successfully.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())

    def test_ChangeLogLevelSave(self):
        cll = ChangeLogLevel()
        self.step.genStep('Open dialog of "{}".'.format(cll.el['text def_title_cll']))
        gms_menu = Menu()
        gms_menu.open(cll.menu_nav[0], cll.menu_nav[1])
        whole_icon = cll.be.icon(attr=cll.be.el['common_element']['icon whole_dlg'])
        
        self.step.genStep('Verify every log level can be showed.')
        slt_ll = cll.be.select(ui_name=cll.el['select def_log_level'])
        assert_equal(['DEBUG', 'INFO', 'ERROR', 'WARN'], slt_ll.options)
        
        self.step.genStep('Change the log level to others.')
        cur_val = slt_ll.value
        opts = slt_ll.options
        opts.remove(cur_val)
        new_val = random.choice(opts)
        slt_ll.set(new_val)
        
        self.step.genStep('Verify save button is enabled and click it.')
        btn_save = cll.be.button(ui_name=cll.el['button def_save'])
        assert_true(btn_save.is_enabled())
        btn_save.click(1.5)
        
        self.step.genStep('Verify this dialog is closed.' )
        assert_false(whole_icon.is_displayed())
        
        self.step.genStep('Verify successful message is given.')
        msg = cll.el['text success_msg'] + ' ' + new_val
        assert_true(cll.be.text(ui_name=msg).is_displayed())
        
        self.step.genStep('Verify this change is success from checking rest URL.')
        assert_equal(new_val, getGmsRestSession(GmsRestURL.GMS_LOG_LEVEL)['level'])
        
        self.step.genStep('Verify log level is changed through checking web ui.')
        gms_menu.open(cll.menu_nav[0], cll.menu_nav[1])
        slt_ll = cll.be.select(ui_name=cll.el['select def_log_level'])
        assert_equal(new_val, slt_ll.value)
        
        self.step.genStep('Resotre log level.')
        cll.be.select(ui_name=cll.el['select def_log_level']).set('INFO')
        cll.be.button(ui_name=cll.el['button def_save']).click(0.5)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning('Exception: %s' % e)
        finally:
            Sel().quit()
