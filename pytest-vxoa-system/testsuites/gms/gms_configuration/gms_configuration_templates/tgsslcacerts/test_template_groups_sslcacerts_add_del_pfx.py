import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsslcacerts,
    pytest.mark.test_template_groups_sslcacerts_add_del_pfx
]
class TestTemplateGroupsSslcacertsAddDelpfx(unittest.TestCase):
    """
    Verify user can add/delete different kinds of PFX certificate files
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())

    def pfx_config(self):
        self.exp_certs = []
        for name in self.drive_data['cert_files']:
            self.step.genStep('Add PFX certificate file %s' % name)
            self.tg.be.button(ui_name = self.els["button addcert"], ignore_hidden = True).click(1)
            self.tg.be.checkbox(ui_name = self.els["checkbox pfx"],section=self.els['section add_cert']).click(1)
            self.tg.be.uploadfile(ui_name = self.els['uploadfile cert'], section=self.els['section add_cert']).set(self.path + name + '.pfx')
            self.tg.be.inputbox(ui_name= self.els['inputbox password'], section=self.els['section add_cert']).set(self.drive_data['password'])
            self.tg.be.button(ui_name = self.els['button dialog_add'], section=self.els['section add_cert']).click(1)
            self.tg.waitWaitingDialogInvisiable()
            self.exp_certs.append([name, name])
            
    def test_TemplateGroupSslcacertsAddDelpfx(self):
        self.tg = TemplateGroups()
        Menu().open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.tgname = genRandomChar('alphabet', 8)
        self.path = self.drive_data['path'][0]
        tg = self.tg
        self.els = dict(list(tg.be.el["gms_templates"].items()) + list(tg.be.el["gms_templates_sslcacerts"].items()))
        
        self.step.genStep("Create a new template group and switch to template %s" % self.els["link tn_sslcacerts"])
        tg.addTempGroup(self.tgname)
        tg.switchTemplate(self.els["link tn_sslcacerts"])
        
        self.step.genStep("first to add kinds of PFX certificate files")
        self.pfx_config()
        midata = tg.tb.data(columns = [self.els['table hdr_issuer'], self.els['table hdr_issuedto']])
        assert_true(assertRecordsEqual(self.exp_certs, midata))
        
        self.step.genStep("Delete the certificates")
        tg.tb.delete()
        tg.be.button(ui_name = self.els['button save']).click(1)
        tg.waitWaitingDialogInvisiable()
        time.sleep(3)
        
    def tearDown(self):
        try:
            self.step.genStep("Delete the new template group")
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
