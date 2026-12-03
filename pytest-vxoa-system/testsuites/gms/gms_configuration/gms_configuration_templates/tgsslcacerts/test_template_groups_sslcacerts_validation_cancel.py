import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsslcacerts,
    pytest.mark.test_template_groups_sslcacerts_validation_cancel
]
class TestTemplateGroupsSslcacertsValidationcancel(unittest.TestCase):
    """
    Verify the cancel button can work normally as we expected
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login()) 
        
    def __config(self,name):
        self.step.genStep('Add PEM certificate file %s' % name)
        self.tg.be.button(ui_name = self.els["button addcert"], ignore_hidden = True).click(1)
        self.tg.be.uploadfile(ui_name = self.els['uploadfile cert'], section=self.els['section add_cert']).set(name)
        self.tg.be.button(ui_name = self.els['button dialog_add'], section=self.els['section add_cert']).click(2)
        self.tg.waitWaitingDialogInvisiable()

    def test_TemplateGroupSslcacertsvalidationcancel(self):
        self.tg = TemplateGroups()
        Menu().open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.tgname = genRandomChar('alphabet', 8)
        self.path = self.drive_data['path'][0]
        tg = self.tg
        self.els = els = dict(list(tg.be.el["gms_templates"].items()) + list(tg.be.el["gms_templates_sslcacerts"].items()))
        temp = self.tg.be.el["gms_templates"]["link tn_sslcacerts"]

        self.step.genStep("Enter into the default template group ")
        tg.switchTemplate(els["link tn_sslcacerts"])
        self.step.genStep("judge the status is ok or not")
        assert_true(self.tg.be.button(ui_name=els["button save"]).is_displayed())
        assert_true(self.tg.be.button(ui_name=els["button cancel"]).is_displayed())
        assert_true(self.tg.be.button(ui_name=els["button save"]).is_enabled())
        assert_true(self.tg.be.button(ui_name=els["button cancel"]).is_enabled())
        assert_true(self.tg.be.button(ui_name=els["button saveas"]).is_enabled())
        
        self.step.genStep("add a PEM certificate, check the unsaved changes can be showed")
        self.exp_certs = exp_certs = tg.tb.data()
        mifile = self.drive_data['cert_files'][0]
        gotfile = self.path + mifile + '.pem'
        self.__config(gotfile)
        self.step.genStep("verify the button is enabled and edit icon is displayed ")
        assert_true(self.tg.be.button(ui_name=els["button saveas"]).is_enabled())
        assert_true(self.tg.be.button(ui_name=els["button cancel"]).is_enabled())
        
        self.step.genStep("click cancel and compare with the data, it should be empty")
        self.tg.be.button(ui_name=els["button cancel"]).click(5)
        midata = tg.tb.data(columns = [self.els['table hdr_issuer'], self.els['table hdr_issuedto']])
        self.step.genInfo("publish : %s" % self.exp_certs)
        self.step.genInfo("publish: %s" % midata)
        self.step.genStep("Verify the the certificates table displaying the correct data")
        assert_true(assertRecordsEqual(self.exp_certs, midata))
        assert_true(self.tg.be.button(ui_name=els["button saveas"]).is_enabled())
        assert_false(self.tg.be.button(ui_name=els["button cancel"]).is_enabled()) 
        
        self.step.genStep("repeat to add PEM certificate and save as another template group")
        self.__config(gotfile)
        self.tg.be.button(ui_name=els["button saveas"]).click(5)
        self.tg.be.inputbox(ui_name=self.els['inputbox tg_name']).set(self.tgname)
        self.tg.be.button(ui_name = self.els['button save'], section = self.els['section createtg']).click(3)
        
        self.step.genStep("in the new template group, delete all data")
        
        tg.switchTemplate(els["link tn_sslcacerts"])
        self.tg.tb.delete()
        assert_true(self.tg.be.button(ui_name=els["button save"]).is_enabled())
        assert_true(self.tg.be.button(ui_name=els["button saveas"]).is_enabled())
        assert_true(self.tg.be.button(ui_name=els["button cancel"]).is_enabled())
        
        self.step.genStep("click save and compare with the data")
        self.tg.be.button(ui_name=els["button save"]).click(5)
        exdata = tg.tb.data(columns = [self.els['table hdr_issuer'], self.els['table hdr_issuedto']])
        assert_true(assertRecordsEqual(self.exp_certs, exdata))
        
        self.step.genStep("add one PEM certificate and click save")
        self.__config(gotfile)
        self.tg.be.button(ui_name=els["button save"]).click(5)
        self.exp_certs.append([mifile,mifile])
        
        self.step.genStep("add other PEM certificate and then click cancel")
        otherfile = self.drive_data['cert_files'][1]
        file2 = self.path + otherfile + '.pem'
        self.__config(file2)
        self.tg.be.button(ui_name=els["button cancel"]).click(5)
        now_data = tg.tb.data(columns = [self.els['table hdr_issuer'], self.els['table hdr_issuedto']])
        self.step.genInfo("Certificates with NOW data: %s" % now_data)
        self.step.genInfo("Certificates with REST: %s" % self.exp_certs)
        assert_true(assertRecordsEqual(self.exp_certs, now_data))
        
        assert_false(self.tg.be.button(ui_name=els["button save"]).is_enabled())
        assert_true(self.tg.be.button(ui_name=els["button saveas"]).is_enabled())
        assert_false(self.tg.be.button(ui_name=els["button cancel"]).is_enabled())
        
    def tearDown(self):
        try:
            self.step.genStep("Delete the new template group")
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
