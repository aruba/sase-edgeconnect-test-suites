import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsslcacerts,
    pytest.mark.test_template_groups_sslcacerts_add_del_pem
]
class TestTemplateGroupsSslcacertsAddDelpem(unittest.TestCase):
    """
    Verify user can add/delete different kinds of PEM certificate files
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
       
    def __config(self):
        self.exp_certs = []
        for name in self.drive_data['cert_files']:
            self.step.genStep('Add PEM certificate file %s' % name)
            self.tg.be.button(ui_name = self.els["button addcert"], ignore_hidden = True).click(1)
            self.tg.be.uploadfile(ui_name = self.els['uploadfile cert'], section=self.els['section add_cert']).set(self.path + name + '.pem')
            self.tg.be.button(ui_name = self.els['button dialog_add'], section=self.els['section add_cert']).click(1)
            self.tg.waitWaitingDialogInvisiable()
            self.tg.be.button(ui_name = self.els['button save']).click(1)
            self.tg.waitWaitingDialogInvisiable()
            self.exp_certs.append([name, name]) 
    
    def test_TemplateGroupSslcacertsAddDelpem(self):
        self.tg = TemplateGroups()
        Menu().open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.tgname = genRandomChar('alphabet', 8)
        self.path = self.drive_data['path'][0]
        tg = self.tg
        self.els = dict(list(tg.be.el["gms_templates"].items()) + list(tg.be.el["gms_templates_sslcacerts"].items()))

        self.step.genStep("Create a new template group and switch to template %s" % self.els["link tn_sslcacerts"])
        tg.addTempGroup(self.tgname)
        tg.switchTemplate(self.els["link tn_sslcacerts"])
       
        self.step.genStep("first to add kinds of PEM certificate files")
        self.__config()
        midata = tg.tb.data(columns = [self.els['table hdr_issuer'], self.els['table hdr_issuedto']])
        self.step.genInfo("publish : %s" % self.exp_certs)
        self.step.genInfo("publish: %s" % midata)
        self.step.genStep("Verify the the certificates table displaying the correct data")
        assert_true(assertRecordsEqual(self.exp_certs, midata))
        
        self.step.genStep("Delete the certificates")
        tg.tb.delete()
        tg.be.button(ui_name = self.els['button save']).click(1)
        tg.waitWaitingDialogInvisiable()
        time.sleep(3)
        
        self.step.genStep("Add just one PEM certificate ")
        pem_cert = []
        name1 = self.drive_data['cert_files'][0]
        tg.be.button(ui_name = self.els["button addcert"], ignore_hidden = True).click(1)
        tg.be.uploadfile(ui_name = self.els['uploadfile cert'], section=self.els['section add_cert']).set(self.path + name1 + '.pem')
        tg.be.button(ui_name = self.els['button dialog_add'], section=self.els['section add_cert']).click(1)
        tg.waitWaitingDialogInvisiable()
        tg.be.button(ui_name = self.els['button save']).click(1)
        tg.waitWaitingDialogInvisiable()
        self.step.genStep("click view to see if content has the correct data")
        tg.be.text(ui_name = self.els['text sub_view'],section=tg.be.icon(attr=self.els['icon temp_cont'])).click(1)
        assert_true( name1 in tg.be.icon(attr=self.els['icon view_content']).text)
        tg.be.icon(attr=self.els['icon dlg_titlebar_close'],ignore_hidden = True).click(1)
        pem_cert.append([name1,name1])
        assert_true(assertRecordsEqual(pem_cert, tg.tb.data(columns = [self.els['table hdr_issuer'], self.els['table hdr_issuedto']])))
        
    def tearDown(self):
        try:
            self.step.genStep("Delete the new template group")
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
