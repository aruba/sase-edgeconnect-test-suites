import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.ScheduleTZ,
    pytest.mark.TestScheduleTZDialogDefaultView,
    pytest.mark.sanity_test
]
class TestScheduleTZDialogDefaultView(unittest.TestCase):
    """
    Verify the default view of schedule timezone dialog
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_scheduleTZDialogDefaultView(self):
        self.step.genStep('Open dailog of schedule timezone.')
        self.skdtz = skdtz = ScheduleTZ()
        menu = Menu()
        menu.open(skdtz.menu_nav[0], skdtz.menu_nav[1])
        
        self.step.genStep('Verify the following elements are displayed')
        for key,val in list(skdtz.be.dict_filter(skdtz.el, ['def_']).items()):
            self.step.genInfo("Verify the element '%s' is displayed and enabled." % val)
            emlt = skdtz.be.auto_detect(element_type=key, ui_name=val, section=skdtz.el['text def_title'])
            if key == 'button def_save':
                assert_true(emlt.is_displayed() and (not emlt.is_enabled()))
            else:
                assert_true(emlt.is_displayed() and emlt.is_enabled())
        
    def tearDown(self):
        try:
            self.step.genStep('Close the dialog.')
            self.skdtz.be.button(ui_name=self.skdtz.el['button def_close']).click(0.5)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
