import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.sslcacerts,
    pytest.mark.test_sslcacerts_add_del_pempfx
]
class TestSslcaCertsAddDelpempfx(unittest.TestCase):
    """
    Verify we can add and delete  PEM,PFX certificate files
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def __config(self):
        for name in self.drive_data['cert_files']:
            self.step.genStep('Add PEM certificate file %s' % name)
            self.page.be.button(ui_name=self.page.el['button def_add']).click(1)
            self.page.be.uploadfile(ui_name=self.page.el['uploadfile cert'], section=self.page.el['section add_cert']).set(self.page.path + name + '.pem')
            time.sleep(2)
            self.page.be.button(ui_name=self.page.el['button dialog_add'], section=self.page.el['section add_cert']).click(2)
            self.page.waitWaitingDialogInvisiable()
            
    def __pfx_config(self):
        for name in self.drive_data['cert_files']:
            self.step.genStep('Add pfx certificate file %s' % name)
            self.page.be.button(ui_name=self.page.el['button def_add']).click(1)
            self.page.be.checkbox(ui_name=self.page.el['checkbox sub_box'], section=self.page.el['section add_cert']).click(1)
            self.page.be.uploadfile(ui_name=self.page.el['uploadfile cert'], section=self.page.el['section add_cert']).set(self.page.path + name + '.pfx')
            time.sleep(2)
            self.page.be.inputbox(ui_name=self.page.el['inputbox password'], section=self.page.el['section add_cert']).set(self.drive_data['password'])
            self.page.be.button(ui_name=self.page.el['button dialog_add'], section=self.page.el['section add_cert']).click(2)
            self.page.waitWaitingDialogInvisiable()
        
    def test_sslcacertadddelpempfx(self):
        self.page = SslcaCerts()
        self.page.tb.delete()
        self.step.genStep("click add certificate to make sure PFX is checked and import password is abled")
        self.page.be.button(ui_name=self.page.el['button def_add']).click(1)
        self.page.be.checkbox(ui_name=self.page.el['checkbox sub_box'], section=self.page.el['section add_cert']).click(1)
        assert_true(self.page.be.inputbox(ui_name=self.page.el['inputbox password'], section=self.page.el['section add_cert']).is_enabled())
        self.page.be.checkbox(ui_name=self.page.el['checkbox sub_box'], section=self.page.el['section add_cert']).click(1)
        assert_false(self.page.be.inputbox(ui_name=self.page.el['inputbox password'], section=self.page.el['section add_cert']).is_enabled())
        self.page.be.button(ui_name=self.page.el['button dialog_cancel'], section=self.page.el['section add_cert']).click(2)
        self.__config()
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(3)
        assert_true(self.page.be.text(ui_name=self.page.el['text apply_success_msg']).is_displayed())
        self.orig_table = self.page.tb.data(columns=[self.page.el['table hdr_issuer'],self.page.el['table hdr_issuedto'],self.page.el['table hdr_date']])
        rest_table = self.page.parseSslCaCertsRest()
        assert_true(assertRecordsEqual(self.orig_table,rest_table))
        
        self.step.genStep("delete all and then add pfx certificate")
        self.page.tb.delete()
        self.__pfx_config()
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(3)
        assert_true(self.page.be.text(ui_name=self.page.el['text apply_success_msg']).is_displayed())
        self.pfx_table = self.page.tb.data(columns=[self.page.el['table hdr_issuer'],self.page.el['table hdr_issuedto'],self.page.el['table hdr_date']])
        self.api_table = self.page.parseSslCaCertsRest()
        assert_true(assertRecordsEqual(self.pfx_table,self.api_table))
        
        self.step.genStep("delete all and then add one pem certificate")
        self.page.tb.delete()
        name = self.drive_data['cert_files'][0]
        self.page.be.button(ui_name=self.page.el['button def_add']).click(1)
        dialog_add = self.page.be.button(ui_name=self.page.el['button dialog_add'], section=self.page.el['section add_cert'])
        dialog_cancel = self.page.be.button(ui_name=self.page.el['button dialog_cancel'], section=self.page.el['section add_cert'])
        self.page.be.uploadfile(ui_name=self.page.el['uploadfile cert'], section=self.page.el['section add_cert']).set(self.page.path + name + '.pem')
        time.sleep(2)
        self.page.be.button(ui_name=self.page.el['button dialog_add'], section=self.page.el['section add_cert']).click(2)
        self.page.be.text(ui_name=self.page.el['text sub_view'],section=self.page.be.icon(attr=self.page.el['icon page_content'])).click(2)
        assert_true(name in self.page.be.icon(attr=self.page.el['icon view']).text)
        self.page.be.icon(attr=self.page.el['icon dlg_titlebar_close'],ignore_hidden = True).click(1)
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(3)
        assert_true(self.page.be.text(ui_name=self.page.el['text apply_success_msg']).is_displayed())
        self.page.tb.delete()
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(3)
        self.tb_table = self.page.tb.data(columns=[self.page.el['table hdr_issuer'],self.page.el['table hdr_issuedto'],self.page.el['table hdr_date']])
        self.now_table = self.page.parseSslCaCertsRest()
        assert_equal(self.tb_table,self.now_table)
         
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
