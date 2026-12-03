import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.set_smtp,
    pytest.mark.test_set_smtp_dialog_default_view,
    pytest.mark.sanity_test
]
class TestSetSMTPDialogDefaultView(unittest.TestCase):
    """
    Verify the default view of setting SMTP dialog.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_setSMTPDialogDefaultView(self):
        self.step.genStep('Open dailog of SMTP server settings.')
        ssmtp = SetSMTP()
        menu = Menu()
        menu.open(ssmtp.menu_nav[0], ssmtp.menu_nav[1])
        
        self.step.genStep('Verify the following elements are displayed')
        for key,val in list(ssmtp.be.dict_filter(ssmtp.el, ['def_']).items()):
            self.step.genInfo("Verify the element '%s' is displayed and enabled." % val)
            emlt = ssmtp.be.auto_detect(element_type=key, ui_name=val, section=ssmtp.el['text def_title'])
            assert_true(emlt.is_displayed() and emlt.is_enabled())
        
        self.step.genStep('Verify default value of "SSL" and "Authentica" are enabled.')
        emlt = ssmtp.be.checkbox(ui_name=ssmtp.el['checkbox en_ssl'], section=ssmtp.el['text def_title'])
        assert_true(emlt.is_displayed() and emlt.is_enabled())
        assert_equal(True,emlt.value)
        emlt = ssmtp.be.checkbox(ui_name=ssmtp.el['checkbox en_auth'], section=ssmtp.el['text def_title'], axes='following')
        assert_true(emlt.is_displayed() and emlt.is_enabled())
        assert_equal(True,emlt.value)
        
        self.step.genStep('Verify default value of "%s" is "%s".' % (ssmtp.el['inputbox smtp_svr'], ssmtp.el['text smtp_svr']))
        emlt = ssmtp.be.inputbox(ui_name=ssmtp.el['inputbox smtp_svr'], section=ssmtp.el['text def_title'])
        assert_true(emlt.is_displayed() and emlt.is_enabled())
        
        self.step.genStep('Verify default value of "%s" is "%s".' % (ssmtp.el['inputbox smtp_usr'], ssmtp.el['text smtp_usr']))
        emlt = ssmtp.be.inputbox(ui_name=ssmtp.el['inputbox smtp_usr'], section=ssmtp.el['text def_title'], axes='following')
        assert_true(emlt.is_displayed() and emlt.is_enabled())
        
        self.step.genStep('Verify default value of "%s" is "%s".' % (ssmtp.el['inputbox smtp_pwd'], ssmtp.el['text smtp_pwd']))
        emlt = ssmtp.be.inputbox(ui_name=ssmtp.el['inputbox smtp_pwd'], section=ssmtp.el['text def_title'], axes='following')
        assert_true(emlt.is_displayed() and emlt.is_enabled())
        
        self.step.genStep('Verify default value of "%s" is "%s".' % (ssmtp.el['inputbox email_snd'], ssmtp.el['text email_snd']))
        emlt = ssmtp.be.inputbox(ui_name=ssmtp.el['inputbox email_snd'], section=ssmtp.el['text def_title'], axes='following')
        assert_true(emlt.is_displayed() and emlt.is_enabled())
        
        self.step.genStep('Verify default value of "%s" is blank.' % ssmtp.el['inputbox email_rec'])
        emlt = ssmtp.be.inputbox(ui_name=ssmtp.el['inputbox email_rec'], section=ssmtp.el['text def_title'], axes='following')
        assert_true(emlt.is_displayed() and emlt.is_enabled())
        assert_equal('',emlt.value)
        
    def tearDown(self):
        try:
            Sel().refresh()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
