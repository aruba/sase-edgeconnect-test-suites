import pytest
from api.common.gms_apmgm_dependency import *
import random

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsslcerts,
    pytest.mark.test_template_groups_sslcerts_apply_default,
    pytest.mark.sanity_test
]
class TestTemplateGroupsSslcertsApplyDefault(unittest.TestCase):
    """
    Verify the functions of applying ssl certificates template in default template group
    author: xjiang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(LoginGms().login())
        self.gms_win = Sel().getCurrentWindow()
        self.tg =  TemplateGroupsGms()
        MenuGms().open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.tgname = genRandomChar('alphabet', 8)
        
    def test_TemplateGroupSslcertsApplyDefault(self):
        tg =  self.tg
        path = self.drive_data['path'][0]
        els = dict(list(tg.be.el["gms_templates"].items()) + list(tg.be.el["gms_templates_sslcerts"].items()) + list(tg.be.el["gms_main_menu"].items()))

        tg.switchTemplate(els["link tn_sslcerts"])
        certs = list(self.drive_data['cert_files'])
        
        self.step.genStep("Select an appliance in the tree")
        spa = ApMgmGlobals.getAppliance()
        self.test_app = spa['mgmt_addr'] + ' ' + '(' + spa['name'].upper() + ')'
        self.tree = DynaTreeGms()
        self.tree.select(self.test_app)

        self.step.genStep("Login the appliance selected and open configuration -> SSL certificates")
        self.ap_win = Sel().openNewWindow()
        Sel().switchWindow(self.ap_win)
        assert_true(LoginAp().login())
        apssl = SslCertsAp()

        self.step.genStep("Remove all certificates on the appliance")
        apssl.tb.delete()
        
        self.step.genStep("Add certificates to appliance")
        ap_certs = random.sample(certs, random.randint(1,len(certs)))
        for name in ap_certs:
            self.step.genStep('Add certificate file %s' % name)
            apssl.be.button(ui_name=apssl.el['button def_add']).click()
            apssl.be.uploadfile(ui_name=apssl.el['uploadfile cert'], section=apssl.el['section add_cert']).set(apssl.path + name + '.pem')
            apssl.be.uploadfile(ui_name=apssl.el['uploadfile key'], section=apssl.el['section add_cert']).set(apssl.path + name + '.key')
            if 'none' not in name:
                 apssl.be.inputbox(ui_name=apssl.el['inputbox passphrase'], section=apssl.el['section add_cert']).set(self.drive_data['passphrase'])
            apssl.be.button(ui_name=apssl.el['button dialog_add'], section=apssl.el['section add_cert']).click(1)
            apssl.waitWaitingDialogInvisiable()
        self.step.genStep('Click Apply button and verify data')
        apssl.be.button(ui_name=apssl.el['button def_apply']).click(1)
        apssl.waitWaitingDialogInvisiable()
        rest_tb_before = apssl.parseSslCertsRest()
        self.step.genInfo("Certificates with REST: %s" % rest_tb_before)

        self.step.genStep("Apply the template to appliance")
        Sel().switchWindow(self.gms_win)
        status = tg.applyTemp([els["link tn_sslcerts"]])
        assert_equal(els['text apply_success'], status[spa['name'].upper()][els['link tn_sslcerts']])

        self.step.genStep("Verify the certificates are cleaned up on appliances")
        rest_tb_after = apssl.parseSslCertsRest()
        self.step.genInfo("Certificates with REST: %s" % rest_tb_after)
        assert_false(rest_tb_after)
        
    def tearDown(self):
        try:
            Sel().switchWindow(self.gms_win)
            self.step.genStep("Delete the new template group")
            self.tg.delTempGroup()
            LogoutGms().logout()
            Sel().switchWindow(self.ap_win)
            LogoutAp().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
