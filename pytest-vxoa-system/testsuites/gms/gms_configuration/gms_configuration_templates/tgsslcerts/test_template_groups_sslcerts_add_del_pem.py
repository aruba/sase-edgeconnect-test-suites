import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsslcerts,
    pytest.mark.test_template_groups_sslcerts_add_del_pem
]
class TestTemplateGroupsSslcertsAddDelPem(unittest.TestCase):
    """
    Verify user can add/delete different kinds of PEM certificate files
    author: xjiang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tg =  TemplateGroups()
        Menu().open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.tgname = genRandomChar('alphabet', 8)
        
    def test_TemplateGroupSslcertsAddDelPem(self):
        tg =  self.tg
        path = self.drive_data['path'][0]
        els = dict(list(tg.be.el["gms_templates"].items()) + list(tg.be.el["gms_templates_sslcerts"].items()) + list(tg.be.el["gms_main_menu"].items()))

        self.step.genStep("Create a new template group and switch to template %s" % els["link tn_sslcerts"])
        tg.addTempGroup(self.tgname)
        tg.switchTemplate(els["link tn_sslcerts"])
        exp_certs = []
        for name in self.drive_data['cert_files']:
            self.step.genStep('Add certificate file %s' % name)
            tg.be.button(ui_name = els["button addcert"], ignore_hidden = True).click(1)
            tg.be.uploadfile(ui_name = els['uploadfile cert'], section=els['section add_cert']).set(path + name + '.pem')
            tg.be.uploadfile(ui_name = els['uploadfile key'], section=els['section add_cert']).set(path + name + '.key')
            if 'none' not in name:
                tg.be.inputbox(ui_name= els['inputbox passphrase'], section=els['section add_cert']).set(self.drive_data['passphrase'])
            tg.be.inputbox(ui_name = els['inputbox comment'], section=els['section add_cert']).set(name)
            tg.be.button(ui_name = els['button dialog_add'], section=els['section add_cert']).click(1)
            tg.waitWaitingDialogInvisiable()
            tg.be.button(ui_name = els['button save']).click(1)
            tg.waitWaitingDialogInvisiable()
            exp_certs.append([self.drive_data["issuer"][0], name, name]) 
            time.sleep(3)
        self.step.genStep("Verify the the certificates table displaying the correct data")
        assert_true(assertRecordsEqual(exp_certs, tg.tb.data(columns = [els['table hdr_issuer'], els['table hdr_issuedto'], els['table hdr_comment']])))

        self.step.genStep("Delete the certificates")
        tg.tb.delete()
        tg.be.button(ui_name = els['button save']).click(1)
        tg.waitWaitingDialogInvisiable()
        time.sleep(3)
        
        self.step.genStep("Verify the certificates are deleted")
        assert_false(tg.tb.data())
        
    def tearDown(self):
        try:
            self.step.genStep("Delete the new template group")
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
