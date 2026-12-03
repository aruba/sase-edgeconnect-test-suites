import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsslcacerts,
    pytest.mark.test_template_groups_sslcacerts_validation_expired_cert
]
class TestTemplateGroupsSslcacertsValidationexpiredcert(unittest.TestCase):
    """
    Verify PEM certificates with expired cert can get right information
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
        self.tg.be.button(ui_name = self.els['button dialog_add'], section=self.els['section add_cert']).click(1)
        self.tg.waitWaitingDialogInvisiable()
        
    def test_TemplateGroupSslcacertsvalidationexpiredcert(self):
        self.tg = TemplateGroups()
        Menu().open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.tgname = genRandomChar('alphabet', 8)
        self.path = self.drive_data['expath'][0]
        tg = self.tg
        self.els = els = dict(list(tg.be.el["gms_templates"].items()) + list(tg.be.el["gms_templates_sslcacerts"].items()))

        self.step.genStep("Create a new template group and switch to template %s" % els["link tn_sslcacerts"])
        tg.addTempGroup(self.tgname)
        tg.switchTemplate(els["link tn_sslcacerts"])
        
        self.step.genStep("upload a expired file to check if error msg can be showed")
        mifile = self.drive_data['ex_files'][0]
        gotfile = self.path + mifile + '.pem'
        self.__config(gotfile)
        self.step.genStep("verify the expiration Date from black to red")
        colur = "color:red"
        assert_true(colur in self.tg.tb.select(row=1, column=self.els['table hdr_date'])['loc'].get_attribute('innerHTML'))
        
    def tearDown(self):
        try:
            self.step.genStep("Delete the new template group")
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        

