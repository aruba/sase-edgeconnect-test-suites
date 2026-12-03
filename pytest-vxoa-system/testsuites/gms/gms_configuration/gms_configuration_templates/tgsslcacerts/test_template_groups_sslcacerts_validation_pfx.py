import pytest
from api.common.gms_dependency import *
import os


pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsslcacerts,
    pytest.mark.test_template_groups_sslcacerts_validation_pfx
]
class TestTemplateGroupsSslcacertsValidationpfx(unittest.TestCase):
    """
    Verify different kinds of PFX certificates can get right information
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login()) 
        
    def __config(self,name,pwd):
        self.step.genStep('Add PFX certificate file %s' % name)
        self.tg.be.button(ui_name = self.els["button addcert"], ignore_hidden = True).click(1)
        self.tg.be.checkbox(ui_name = self.els["checkbox pfx"],section=self.els['section add_cert']).set(True)
        self.tg.be.uploadfile(ui_name = self.els['uploadfile cert'], section=self.els['section add_cert']).set("./" + name)
        self.tg.be.inputbox(ui_name= self.els['inputbox password'], section=self.els['section add_cert']).set(pwd)
        self.tg.be.button(ui_name = self.els['button dialog_add'], section=self.els['section add_cert']).click(1)
        self.tg.waitWaitingDialogInvisiable()
        assert_true(self.els["text add_error"] in self.tg.be.icon(attr=self.els["icon add_content"],ignore_hidden = True).text)
        self.tg.be.button(ui_name = self.els['button dialog_cancel'], section=self.els['section add_cert']).click(1)
        
    def test_TemplateGroupSslcacertsvalidationpfx(self):
        self.tg = TemplateGroups()
        Menu().open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.tgname = genRandomChar('alphabet', 8)
        self.path = self.drive_data['path'][0]
        tg = self.tg
        self.els = els = dict(list(tg.be.el["gms_templates"].items()) + list(tg.be.el["gms_templates_sslcacerts"].items()))
        pwd2 = genRandomChar('alphabet', 8)

        self.step.genStep("Create a new template group and switch to template %s" % els["link tn_sslcacerts"])
        tg.addTempGroup(self.tgname)
        tg.switchTemplate(els["link tn_sslcacerts"])
        
        self.step.genStep("enter a wrong password into when upload a right file")
        mifile = self.drive_data['cert_files'][0]
        gotfile = self.path + mifile + '.pfx'
        self.__config(gotfile,pwd2)
        
        self.step.genStep("upload a wrong file into it to check if error msg is right")
        file1 = self.path + mifile + '.key'
        password = self.drive_data['password'][0]
        self.__config(file1,password)
        
        self.step.genStep("upload a empty file into it to check ")
        name2 = self.name2 = "mi.txt"
        if os.path.exists(name2): 
            os.remove(name2)
            os.mknod(name2) 
        else:
            os.mknod(name2)
        self.__config(name2,password)
        
    def tearDown(self):
        try:
            self.step.genStep("Delete the new template group")
            self.tg.delTempGroup()
            Logout().logout()
            os.remove(self.name2)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
