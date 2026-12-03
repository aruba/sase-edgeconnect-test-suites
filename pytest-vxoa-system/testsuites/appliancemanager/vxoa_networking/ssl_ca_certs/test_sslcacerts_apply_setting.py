import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.sslcacerts,
    pytest.mark.test_sslcacerts_apply_setting
]
class TestSslcaCertsApplySetting(unittest.TestCase):
    """
    Verify only one certificate can be applied when same certificate added
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def __config(self):
        name = self.drive_data['cert_files'][0]
        self.page.be.button(ui_name=self.page.el['button def_add']).click(1)
        dialog_add = self.page.be.button(ui_name=self.page.el['button dialog_add'], section=self.page.el['section add_cert'])
        dialog_cancel = self.page.be.button(ui_name=self.page.el['button dialog_cancel'], section=self.page.el['section add_cert'])
        self.page.be.uploadfile(ui_name=self.page.el['uploadfile cert'], section=self.page.el['section add_cert']).set(self.page.path + name + '.pem')
        time.sleep(2)
        self.page.be.button(ui_name=self.page.el['button dialog_add'], section=self.page.el['section add_cert']).click(2)
        self.page.waitWaitingDialogInvisiable()
        
    def test_sslcacertsapplysetting(self):
        self.page = SslcaCerts()
        self.page.tb.delete()
        bef_apply = self.page.be.button(ui_name=self.page.el['button def_apply'],section=self.page.be.icon(attr=self.page.el['icon page_content']))
        bef_cancel = self.page.be.button(ui_name=self.page.el['button def_cancel'],section=self.page.be.icon(attr=self.page.el['icon page_content']))
        self.step.genStep("first time to add a PEM certificate file")
        self.__config()
        self.step.genStep("before click apply, we add PEM certificate again to check error message is displayed")
        self.__config()
        time.sleep(2)
        assert_true(self.page.be.text(ui_name=self.page.el['text add_error_msg']).is_displayed())
        self.page.be.icon(attr=self.page.el['icon msg_close_id']).click(1)
        
        self.step.genStep("click apply and then check data with restapi")
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(3)
        assert_true(self.page.be.text(ui_name=self.page.el['text apply_success_msg']).is_displayed())
        assert_false(bef_apply.is_enabled())
        assert_false(bef_cancel.is_enabled())
        self.orig_table = self.page.tb.data(columns=[self.page.el['table hdr_issuer'],self.page.el['table hdr_issuedto'],self.page.el['table hdr_date']])
        rest_table = self.page.parseSslCaCertsRest()
        assert_true(assertRecordsEqual(self.orig_table,rest_table))
        
        self.step.genStep("repeat the add PEM certificate file process to check it cannot be added")
        self.__config()
        time.sleep(2)
        assert_true(self.page.be.text(ui_name=self.page.el['text add_error_msg']).is_displayed())
        self.page.be.icon(attr=self.page.el['icon msg_close_id']).click(1)
    
        self.step.genStep("verify add other same PFX certificate to check it can not be added")
        self.page.be.button(ui_name=self.page.el['button def_add']).click()
        self.page.be.checkbox(ui_name=self.page.el['checkbox sub_box'], section=self.page.el['section add_cert']).click(1)
        name1 = self.drive_data['cert_files'][0]
        self.page.be.uploadfile(ui_name=self.page.el['uploadfile cert'], section=self.page.el['section add_cert']).set(self.page.path + name1 + '.pfx')
        self.page.be.inputbox(ui_name=self.page.el['inputbox password'], section=self.page.el['section add_cert']).set(self.drive_data['password'])
        self.page.be.button(ui_name=self.page.el['button dialog_add'], section=self.page.el['section add_cert']).click(2)
        assert_true(self.page.be.text(ui_name=self.page.el['text add_error_msg']).is_displayed())
        self.th_table = self.page.tb.data(columns=[self.page.el['table hdr_issuer'],self.page.el['table hdr_issuedto'],self.page.el['table hdr_date']])
        th_data = self.page.parseSslCaCertsRest()
        assert_true(assertRecordsEqual(self.th_table, th_data))
        
    def tearDown(self):
        try:
            self.page.tb.delete()
            self.page.be.button(ui_name=self.page.el['button def_apply']).click(3)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

