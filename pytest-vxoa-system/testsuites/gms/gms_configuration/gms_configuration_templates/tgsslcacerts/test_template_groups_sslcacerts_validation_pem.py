import pytest
from api.common.gms_dependency import *
import os


pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsslcacerts,
    pytest.mark.test_template_groups_sslcacerts_validation_pem
]
class TestTemplateGroupsSslcacertsValidationpem(unittest.TestCase):
    """
    Verify different kinds of PEM certificates can get right information
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login()) 
        
    def __config(self,name):
        self.step.genStep('Add PEM certificate file %s' % name)
        self.tg.be.button(ui_name = self.els["button addcert"], ignore_hidden = True).click(1)
        self.tg.be.uploadfile(ui_name = self.els['uploadfile cert'], section=self.els['section add_cert']).set("./" + name)
        self.tg.be.button(ui_name = self.els['button dialog_add'], section=self.els['section add_cert']).click(1)
        self.tg.waitWaitingDialogInvisiable()
        assert_true(self.els["text error_msg"] in self.tg.be.icon(attr=self.els["icon add_content"],ignore_hidden = True).text)
        self.tg.be.button(ui_name = self.els['button dialog_cancel'], section=self.els['section add_cert']).click(1)
       
    def test_TemplateGroupSslcacertsvalidationpem(self):
        self.tg = TemplateGroups()
        Menu().open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.tgname = genRandomChar('alphabet', 8)
        self.path = self.drive_data['path'][0]
        tg = self.tg
        self.els = els = dict(list(tg.be.el["gms_templates"].items()) + list(tg.be.el["gms_templates_sslcacerts"].items()))

        self.step.genStep("Create a new template group and switch to template %s" % els["link tn_sslcacerts"])
        tg.addTempGroup(self.tgname)
        tg.switchTemplate(els["link tn_sslcacerts"])
        
        self.step.genStep("upload a wrong file to check if error msg can be showed")
        mifile = self.drive_data['cert_files'][0]
        gotfile = self.path + mifile + '.key'
        self.__config(gotfile)
        
        self.step.genStep("upload a empty file to check if error msg is right")
        name1 =self.name1 = "test.txt"
        if os.path.exists(name1): 
            os.remove(name1)
            os.mknod(name1) 
        else:
            os.mknod(name1)
        self.__config(name1)
        
    def tearDown(self):
        try:
            self.step.genStep("Delete the new template group")
            self.tg.delTempGroup()
            Logout().logout()
            os.remove(self.name1)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
        
        
