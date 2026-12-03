import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.change_log_level,
    pytest.mark.test_clg_close
]
class TestChangeLogLevelClose(unittest.TestCase):
    """
    GMS-10624:Verify close button and icon "X" work well.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())

    def test_ChangeLogLevelClose(self):
        cll = ChangeLogLevel()
        self.step.genStep('Open dialog of "{}".'.format(cll.el['text def_title_cll']))
        gms_menu = Menu()
        gms_menu.open(cll.menu_nav[0], cll.menu_nav[1])
        
        self.step.genStep('Verify the dialog is dispalyed.')
        whole_icon = cll.be.icon(attr=cll.be.el['common_element']['icon whole_dlg'])
        assert_true(whole_icon.is_displayed())
        
        self.step.genStep('Click button close and verify this dialog is closed.')
        cll.be.button(ui_name=cll.el['button def_close']).click(0.5)
        assert_false(whole_icon.is_displayed())
        
        self.step.genStep('Open dialog of "{}".'.format(cll.el['text def_title_cll']))
        gms_menu.open(cll.menu_nav[0], cll.menu_nav[1])
        
        self.step.genStep('Verify the dialog is dispalyed.')
        whole_icon = cll.be.icon(attr=cll.be.el['common_element']['icon whole_dlg'])
        assert_true(whole_icon.is_displayed())
        
        self.step.genStep('Click close icon "X" and verify this dialog is closed.' )
        cll.be.button(ui_name=cll.el['button def_close_x'], section=cll.el['text def_title_cll']).click(0.5)
        assert_false(whole_icon.is_displayed())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning('Exception: %s' % e)
        finally:
            Sel().quit()
