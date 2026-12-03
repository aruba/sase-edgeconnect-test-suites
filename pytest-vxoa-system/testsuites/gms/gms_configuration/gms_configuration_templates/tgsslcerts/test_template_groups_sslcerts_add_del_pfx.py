import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsslcerts,
    pytest.mark.test_template_groups_sslcerts_add_del_pfx
]
class TestTemplateGroupsSslcertsAddDelPfx(unittest.TestCase):
    """
    Verify user can add/delete different kinds of Pfx certificate files
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tg =  TemplateGroups()
        Menu().open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.tgname = genRandomChar('alphabet', 8)
        
    def test_TemplateGroupSslcertsAddDelPfx(self):
        tg =  self.tg
        path = self.drive_data['path'][0]
        els = dict(list(tg.be.el["gms_templates"].items()) + list(tg.be.el["gms_templates_sslcerts"].items()) + list(tg.be.el["gms_main_menu"].items()))
        certs = list(self.drive_data['cert_files'])
        
        self.step.genStep("Create a new template group and switch to template %s" % els["link tn_sslcerts"])
        tg.addTempGroup(self.tgname)
        tg.switchTemplate(els["link tn_sslcerts"])
        exp_certs = []
        name = random.choice(self.drive_data['cert_files'])

        self.step.genStep("Add one certificate pfx file %s" %name)
        tg.be.button(ui_name = els["button addcert"], ignore_hidden = True).click(1)
        tg.be.checkbox(ui_name=els['checkbox pfx'],ignore_hidden = True).set(True)
        tg.be.uploadfile(ui_name = els['uploadfile cert'], section=els['section add_cert']).set(path + name + '.pfx')
        tg.be.inputbox(ui_name= els['inputbox password'], section=els['section add_cert']).set(self.drive_data['passphrase'])
        tg.be.inputbox(ui_name= els['inputbox passphrase'], section=els['section add_cert']).set(self.drive_data['passphrase'])
        tg.be.inputbox(ui_name = els['inputbox comment'], section=els['section add_cert']).set(name)
        tg.be.button(ui_name = els['button dialog_add'], section=els['section add_cert']).click(1)
        tg.waitWaitingDialogInvisiable()
        exp_certs.append([self.drive_data["issuer"][0], name, name]) 

        self.step.genStep("Verify the the certificates table displaying the correct data")
        assert_true(assertRecordsEqual(exp_certs, tg.tb.data(columns = [els['table hdr_issuer'], els['table hdr_issuedto'],els['table hdr_comment']])))
        
        self.step.genStep("click view to see if content has the correct data")
        tg.be.text(ui_name = els['text sub_view'],section=tg.be.icon(attr=els['icon temp_cont'])).click(5)
        sub_text = tg.be.icon(attr=els['icon view_content']).text
        tg.be.icon(attr=els['icon dlg_titlebar_close'],ignore_hidden = True).click(1)
        assert_true(name in sub_text)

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
