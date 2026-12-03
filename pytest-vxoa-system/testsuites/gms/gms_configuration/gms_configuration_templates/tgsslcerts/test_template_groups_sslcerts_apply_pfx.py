import pytest
from api.common.gms_dependency import *
from api.common.globals import ApMgmGlobals

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsslcerts,
    pytest.mark.test_template_groups_sslcerts_apply_pfx
]
class TestTemplateGroupsSslcertsApplypfx(unittest.TestCase):
    """
    Verify the functions of applying ssl certificates -pfx certfiles -template in default template group
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tree = DynaTree()
        self.tg = TemplateGroups()
        self.init()
        self.menu = Menu()
        self.menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.spa = ApMgmGlobals.getAppliance()
        self.test_app = self.spa['mgmt_addr'] + ' ' + '(' + self.spa['name'].upper() + ')'
        self.tree.select(self.test_app)

    def init(self):
        self.report = SslCertsTab()
        
    def test_TemplateGroupSslcertsApplypfx(self):

        tg =  self.tg
        path = self.drive_data['path'][0]
        self.els = els = dict(list(tg.be.el["gms_templates"].items()) + list(tg.be.el["gms_templates_sslcerts"].items()) + list(tg.be.el["gms_main_menu"].items()))
        certs = list(self.drive_data['cert_files'])
        
        self.tgname = genRandomChar('alphabet', 8)
        
        self.step.genStep("Create a new template group and switch to template %s" % els["link tn_sslcerts"])
        tg.addTempGroup(self.tgname)
        tg.switchTemplate(els["link tn_sslcerts"])
                
        name = random.choice(self.drive_data['cert_files'])
        self.step.genStep("Add one certificate pfx file %s" % name)
        tg.be.button(ui_name = els["button addcert"], ignore_hidden = True).click(1)
        tg.be.checkbox(ui_name=els['checkbox pfx'],ignore_hidden = True).set(True)
        tg.be.uploadfile(ui_name = els['uploadfile cert'], section=els['section add_cert']).set(path + name + '.pfx')
        tg.be.inputbox(ui_name= els['inputbox password'], section=els['section add_cert']).set(self.drive_data['passphrase'])
        tg.be.inputbox(ui_name= els['inputbox passphrase'], section=els['section add_cert']).set(self.drive_data['passphrase'])
        tg.be.inputbox(ui_name = els['inputbox comment'], section=els['section add_cert']).set(name)
        tg.be.button(ui_name = els['button dialog_add'], section=els['section add_cert']).click(1)
        tg.waitWaitingDialogInvisiable()
        
        tg.applyTemp(self.tg.activeTemplate())
        
        self.step.genStep("Get data that user defined by template")
        self.expect_data =tg.tb.data(columns = [els['table hdr_issuer'], els['table hdr_issuedto'],els['table hdr_comment']],included = True)
        
        self.step.genStep('switch to gms->ssl certificate page and get REST API data')

        self.real_data = self.report.parseRest(applianceGet(self.report.rest, other_app='no'))
        self.data = self.real_data[0][:-1]
        real_user_apps = [self.data + [self.real_data[0][1]]]
        self.step.genInfo("certificate with real: %s" % real_user_apps)  
        
        self.step.genStep("Verify the data are right.")
        assert_equal(real_user_apps, self.expect_data)
        
        self.step.genStep('Switch to report tab.')
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.report.waitWaitingDialogInvisiable()
        self.step.genStep('Click on "Refresh from appliance" button.')
        self.report.be.button(ui_name=self.report.el['button def_select_an_action']).click()
        self.report.be.link(ui_name=self.report.el['link refresh_from_app']).click()
        self.report.waitProgressBarInvisiable()
        
        self.ui_rep = self.report.tb.data(columns=(self.report.el['table issuer'],self.report.el['table issued_to']),included=True)

        self.ap_rst = self.report.parseRest(applianceGet(self.report.rest, other_app='no'))
        self.appdata = [self.ap_rst[0][:-1]]
        
        self.step.genInfo('GMS UI report data: %s, Rest data: %s.' % (self.ui_rep, self.appdata))
        assert_true(assertRecordsEqual(self.ui_rep, self.appdata))
        
    def tearDown(self):
        try:
            TabNav().switch(self.tg.menu_nav[1])
            self.step.genStep("Delete the new template group")
            self.tg.delTempGroup()
            self.tg.applyTemp(self.els["link tn_sslcerts"])
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
