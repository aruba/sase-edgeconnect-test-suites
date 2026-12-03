import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_amdin,
    pytest.mark.set_smtp,
    pytest.mark.test_set_smtp_dialog_cfg,
    pytest.mark.skip()
]
class TestSetSMTPDialogCfg(unittest.TestCase):
    """
    Change any setting of SMTP, Verify it can be saved.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_setSMTPDialogCfg(self):
        self.step.genStep('Open dailog of SMTP server settings.')
        self.ssmtp = ssmtp = SetSMTP()
        self.menu = menu = Menu()
        menu.open(ssmtp.menu_nav[0], ssmtp.menu_nav[1])
        
        self.step.genStep('Change All the settings to others and click ok.')
        ckb_ssl = ssmtp.be.checkbox(ui_name=ssmtp.el['checkbox en_ssl'], section=ssmtp.el['text def_title'])
        ckb_ssl.set(False)
        ckb_auth = ssmtp.be.checkbox(ui_name=ssmtp.el['checkbox en_auth'], section=ssmtp.el['text def_title'], axes='following')
        ckb_auth.set(False)
        ipb_svr = ssmtp.be.inputbox(ui_name=ssmtp.el['inputbox smtp_svr'], section=ssmtp.el['text def_title'])
        svr_val = genRandomChar('alphabet', 5) + '.' + genRandomChar('alphabet', 5) + '.' + genRandomChar('alphabet', 5)
        ipb_svr.set(svr_val)
        ipb_usr = ssmtp.be.inputbox(ui_name=ssmtp.el['inputbox smtp_usr'], section=ssmtp.el['text def_title'], axes='following')
        usr_val = genRandomChar('alphabet', 5) + '.' + genRandomChar('alphabet', 5) + '@' + genRandomChar('alphabet', 5) + '.' + genRandomChar('alphabet', 5)
        ipb_usr.set(usr_val)
        ipb_snd = ssmtp.be.inputbox(ui_name=ssmtp.el['inputbox email_snd'], section=ssmtp.el['text def_title'], axes='following')
        snd_val = genRandomChar('alphabet', 5) + '@' + genRandomChar('alphabet', 5) + '.' + genRandomChar('alphabet', 5)
        ipb_snd.set(snd_val)
        ipb_rec = ssmtp.be.inputbox(ui_name=ssmtp.el['inputbox email_rec'], section=ssmtp.el['text def_title'], axes='following')
        rec_val = genRandomChar('alphabet', 5) + '@' + genRandomChar('alphabet', 5) + '.' + genRandomChar('alphabet', 5)
        ipb_rec.set(rec_val)
        ssmtp.be.button(ui_name=ssmtp.el['button def_ok'], section=ssmtp.el['text def_title']).click(0.5)
        
        self.step.genStep('Open dailog of SMTP server and verify all the setting are changed.')
        menu.open(ssmtp.menu_nav[0], ssmtp.menu_nav[1])
        ckb_ssl = ssmtp.be.checkbox(ui_name=ssmtp.el['checkbox en_ssl'], section=ssmtp.el['text def_title'])
        assert_equal(ckb_ssl.value, False)
        ckb_auth = ssmtp.be.checkbox(ui_name=ssmtp.el['checkbox en_auth'], section=ssmtp.el['text def_title'], axes='following')
        assert_equal(ckb_auth.value, False)
        ipb_svr = ssmtp.be.inputbox(ui_name=ssmtp.el['inputbox smtp_svr'], section=ssmtp.el['text def_title'])
        assert_equal(svr_val, ipb_svr.value)
        ipb_usr = ssmtp.be.inputbox(ui_name=ssmtp.el['inputbox smtp_usr'], section=ssmtp.el['text def_title'], axes='following')
        assert_equal(usr_val, ipb_usr.value)
        ipb_snd = ssmtp.be.inputbox(ui_name=ssmtp.el['inputbox email_snd'], section=ssmtp.el['text def_title'], axes='following')
        assert_equal(snd_val, ipb_snd.value)
        ipb_rec = ssmtp.be.inputbox(ui_name=ssmtp.el['inputbox email_rec'], section=ssmtp.el['text def_title'], axes='following')
        assert_equal('', ipb_rec.value)
        ssmtp.be.button(ui_name=ssmtp.el['button def_ok'], section=ssmtp.el['text def_title']).click(0.5)
    def tearDown(self):
        try:
            self.step.genStep('Restore all SMTP settings.')
            Sel().refresh()
            time.sleep(15)
            self.menu.open(self.ssmtp.menu_nav[0], self.ssmtp.menu_nav[1])
            self.ssmtp.be.checkbox(ui_name=self.ssmtp.el['checkbox en_ssl'], section=self.ssmtp.el['text def_title']).set(True)
            self.ssmtp.be.checkbox(ui_name=self.ssmtp.el['checkbox en_auth'], section=self.ssmtp.el['text def_title'], axes='following').set(True)
            self.ssmtp.be.inputbox(ui_name=self.ssmtp.el['inputbox smtp_svr'], section=self.ssmtp.el['text def_title']).set(self.ssmtp.el['text smtp_svr'])
            self.ssmtp.be.inputbox(ui_name=self.ssmtp.el['inputbox smtp_usr'], section=self.ssmtp.el['text def_title'], axes='following').set(self.ssmtp.el['text smtp_usr'])
            self.ssmtp.be.inputbox(ui_name=self.ssmtp.el['inputbox email_snd'], section=self.ssmtp.el['text def_title'], axes='following').set(self.ssmtp.el['text email_snd'])
            self.ssmtp.be.inputbox(ui_name=self.ssmtp.el['inputbox email_rec'], section=self.ssmtp.el['text def_title'], axes='following').set('')
            self.ssmtp.be.button(ui_name=self.ssmtp.el['button def_ok'], section=self.ssmtp.el['text def_title']).click(0.5)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
