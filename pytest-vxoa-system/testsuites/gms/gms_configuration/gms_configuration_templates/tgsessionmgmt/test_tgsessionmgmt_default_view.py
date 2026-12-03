import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsessionmgmt,
    pytest.mark.test_tgsessionmgmt_default_view,
    pytest.mark.sanity_test
]
class TestTGSessionMgmtDefaultView(unittest.TestCase):
    """
    Verify the default view of Session Management Template
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_TGSessionMgmtDefaultView(self):
        tg = TemplateGroups()
        menu = Menu()
        menu.open(tg.menu_nav[0],tg.menu_nav[1])
        el = tg.be.el['gms_templates_session_mgmt']
        self.step.genStep("Switch to '%s' template" % tg.be.el['gms_templates']['link tn_session_mgmt'])
        tg.switchTemplate(tg.be.el['gms_templates']['link tn_session_mgmt'])
        
        self.step.genStep("Verify web elements are displayed.")
        self.step.genInfo("Verify '%s' element is displayed." % el['text title'])
        assert_true(tg.be.text(ui_name=el['text title'], section=tg.be.icon(attr=tg.be.el['gms_templates']['icon temp_content']).xpath).is_displayed())
        for key,val in list(tg.be.dict_filter(el,['text ui_']).items()):
            self.step.genInfo("Verify '%s' element is displayed." % val)
            assert_true(tg.be.auto_detect(element_type=key,ui_name=val).is_displayed())
        for key,val in list(tg.be.dict_filter(el,['inputbox']).items()):
            self.step.genInfo("Verify '%s' element is displayed." % val)
            assert_true(tg.be.auto_detect(element_type=key,ui_name=val, axes="following-sibling", ignore_hidden=True).is_displayed())
        for key,val in list(tg.be.dict_filter(el,['radiobutton']).items()):
            self.step.genInfo("Verify '%s' element is displayed." % val)
            assert_true(tg.be.auto_detect(element_type=key,ui_name=val, axes="preceding-sibling", ignore_hidden=True).is_displayed())
        
        self.step.genStep("Verify the default value of auto logout")
        assert_equal(tg.be.inputbox(ui_name=el['inputbox auto_logout'], axes="following-sibling", ignore_hidden=True).value, '15')
        
        self.step.genStep("Verify the default value of max session")
        assert_equal(tg.be.inputbox(ui_name=el['inputbox max_session'], axes="following-sibling", ignore_hidden=True).value, '10')
        
        self.step.genStep("Verify 'HTTP' is not selected")
        assert_false(tg.be.radiobutton(ui_name=el['radiobutton http'], axes="preceding-sibling", ignore_hidden=True).value)
        
        self.step.genStep("Verify 'HTTPS' is selected")
        assert_false(tg.be.radiobutton(ui_name=el['radiobutton https'], axes="preceding-sibling", ignore_hidden=True).value)
        
        self.step.genStep("Verify 'Both' is selected")
        assert_true(tg.be.radiobutton(ui_name=el['radiobutton both'], axes="preceding-sibling", ignore_hidden=True).value)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
