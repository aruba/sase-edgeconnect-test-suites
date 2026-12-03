import pytest
from api.common.gms_apmgm_dependency import *
import random

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsslcacerts,
    pytest.mark.test_template_groups_sslcacerts_apply_default,
    pytest.mark.sanity_test
]
class TestTemplateGroupsSslcacertsapplydefault(unittest.TestCase):
    """
    Verify the functions of applying ssl CA certificates template in default template group
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(LoginGms().login())
        self.gms_win = Sel().getCurrentWindow()
        self.tg =  TemplateGroupsGms()
        MenuGms().open(self.tg.menu_nav[0],self.tg.menu_nav[1])   
        
    def test_TemplateGroupSslcacertsApplydefault(self):
        tg =  self.tg
        path = self.drive_data['path'][0]
        els = dict(list(tg.be.el["gms_templates"].items()) + list(tg.be.el["gms_templates_sslcacerts"].items()))

        tg.switchTemplate(els["link tn_sslcacerts"])
        certs = list(self.drive_data['cert_files'])
        
        self.step.genStep("Select an appliance in the tree")
        spa = ApMgmGlobals.getAppliance()
        self.test_app = spa['mgmt_addr'] + ' ' + '(' + spa['name'].upper() + ')'
        self.tree = DynaTreeGms()
        self.tree.select(self.test_app)

        self.step.genStep("Login the appliance selected and open configuration -> SSL CA certificates")
        self.ap_win = Sel().openNewWindow()
        Sel().switchWindow(self.ap_win)
        assert_true(LoginAp().login())
        apssl = self.apssl = SslcaCertsAp()

        self.step.genStep("Remove all certificates on the appliance")
        apssl.tb.delete()
        apssl.be.button(ui_name=apssl.el['button def_apply']).click(1)
        
        self.step.genStep("Add certificates to appliance")
        for name in random.sample(certs, 2):
            self.step.genStep('Add certificate file %s' % name)
            apssl.be.button(ui_name=apssl.el['button def_add']).click()
            apssl.be.uploadfile(ui_name=apssl.el['uploadfile cert'], section=apssl.el['section add_cert']).set(apssl.path + name + '.pem')
            apssl.be.button(ui_name=apssl.el['button dialog_add'], section=apssl.el['section add_cert']).click(1)
            apssl.waitWaitingDialogInvisiable()
        self.step.genStep('Click Apply button and verify data')
        apssl.be.button(ui_name=apssl.el['button def_apply']).click(1)
        apssl.waitWaitingDialogInvisiable()
        rest_tb_before = apssl.parseSslCaCertsRest()
        self.step.genInfo("Certificates with REST: %s" % rest_tb_before)    
        
        self.step.genStep("back to default template and then apply templates")        
        Sel().switchWindow(self.gms_win)
        self.step.genStep("Apply the template to appliance")
        tg.switchTemplate(els["link tn_sslcacerts"])
        tg.applyTemp(els["link tn_sslcacerts"])
        
        self.step.genStep("Verify the certificates are the same with last data on appliances")
        rest_tb_after = apssl.parseSslCaCertsRest()
        self.step.genInfo("Certificates with REST: %s" % rest_tb_after)
        assert_true(assertRecordsEqual(rest_tb_after,rest_tb_before))
        
    def tearDown(self):
        try:
            Sel().switchWindow(self.gms_win)
            LogoutGms().logout()
            Sel().switchWindow(self.ap_win)
            self.apssl.tb.delete()
            self.apssl.be.button(ui_name=self.apssl.el['button def_apply']).click(1)
            LogoutAp().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
