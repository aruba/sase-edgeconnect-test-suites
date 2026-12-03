import pytest
from api.common.gms_apmgm_dependency import *
import random

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsslcacerts,
    pytest.mark.test_template_groups_sslcacerts_merge
]
class TestTemplateGroupsSslcacertsMerge(unittest.TestCase):
    """
    Verify user can apply and merge certificates to appliances 
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(LoginGms().login())
        self.gms_win = Sel().getCurrentWindow()
        self.tg =  TemplateGroupsGms()
        self.tgname = genRandomChar('alphabet', 8)
        MenuGms().open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        
    def test_TemplateGroupSslcacertsMerge(self):
        tg =  self.tg
        path = self.drive_data['path'][0]
        els = dict(list(tg.be.el["gms_templates"].items()) + list(tg.be.el["gms_templates_sslcacerts"].items()))

        self.step.genStep("Create a new template group and switch to template %s" % els["link tn_sslcacerts"])
        tg.addTempGroup(self.tgname)
        tg.switchTemplate(els["link tn_sslcacerts"])
        certs = list(self.drive_data['cert_files'])
        
        exp_certs = []
        cert_bs = []
        for name in random.sample(certs, 2):
            self.step.genStep('Add certificate file %s' % name)
            tg.be.button(ui_name = els["button addcert"], ignore_hidden = True).click(1)
            tg.be.uploadfile(ui_name = els['uploadfile cert'], section=els['section add_cert']).set(path + name + '.pem')
            tg.be.button(ui_name = els['button dialog_add'], section=els['section add_cert']).click(1)
            tg.waitWaitingDialogInvisiable()
            tg.be.button(ui_name = els['button save']).click(1)
            tg.waitWaitingDialogInvisiable()
            exp_certs.append([name,name]) 
            cert_bs.append([name,name])
            time.sleep(3)

            certs.remove(name)
            
        self.step.genStep("Verify the the certificates table displaying the correct data")
        assert_true(assertRecordsEqual(exp_certs, tg.tb.data(columns = [els['table hdr_issuer'], els['table hdr_issuedto']])))
        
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
        apunique = random.choice(certs)
        for name in [random.choice(exp_certs)[-1], apunique]:
            self.step.genStep('Add certificate file %s' % name)
            apssl.be.button(ui_name=apssl.el['button def_add']).click()
            apssl.be.uploadfile(ui_name=apssl.el['uploadfile cert'], section=apssl.el['section add_cert']).set(apssl.path + name + '.pem')
            apssl.be.button(ui_name=apssl.el['button dialog_add'], section=apssl.el['section add_cert']).click(1)
            apssl.waitWaitingDialogInvisiable()
        self.step.genStep('Click Apply button and verify data')
        apssl.be.button(ui_name=apssl.el['button def_apply']).click(1)
        apssl.waitWaitingDialogInvisiable()
        exp_certs.append([apunique,apunique]) 
        
        self.step.genStep("Apply the template to appliance")
        Sel().switchWindow(self.gms_win)
        tg.switchTemplate(els["link tn_sslcacerts"])
        tg.applyTemp(els["link tn_sslcacerts"])
        
        self.step.genStep("Verify the certificates are merged on appliances")
        rest_tb = apssl.parseSslCaCertsRest()
        self.step.genInfo("Certificates with REST: %s" % selColumns(rest_tb, [0, 1]))
        self.step.genInfo("Expected Certs: %s" % exp_certs)
        assert_true(assertRecordsEqual(selColumns(rest_tb, [0,1]), exp_certs))
        
        self.step.genStep("select other appliance in the tree")
        spb = self.spb = ApMgmGlobals.getOtherAppliance()
        self.test_bpp = spb['mgmt_addr'] + ' ' + '(' + spb['name'].upper() + ')'
        self.tree = DynaTreeGms()
        self.tree.select(self.test_bpp)
        
        self.step.genStep("Login the other appliance selected and open configuration -> SSL CA certificates")
        self.bp_win = Sel().openNewWindow()
        Sel().switchWindow(self.bp_win)
        assert_true(LoginAp(spb).login())
        bpssl = self.bpssl = SslcaCertsAp()

        self.step.genStep("Remove all certificates on the other appliance")
        bpssl.tb.delete()
        bpssl.be.button(ui_name=bpssl.el['button def_apply']).click(1)
        
        self.step.genStep("Verify the certificates on template are not same as that on the other appliance")
        other_tb = bpssl.parseSslCaCertsRest(other_app='yes')
        self.step.genInfo("Certificates with REST: %s" % selColumns(other_tb,[0,1]))
        self.step.genInfo("Expected Certs: %s" % cert_bs)
        assert_false(assertRecordsEqual(selColumns(other_tb,[0,1]), cert_bs))
        
        self.step.genStep("login to the GMS again and choose the two of the appliance together")
        Sel().switchWindow(self.gms_win)
        self.tree.select(self.tree.el["link tree_root"])
        tg.switchTemplate(els["link tn_sslcacerts"])
        tg.applyTemp(els["link tn_sslcacerts"])
        
        self.step.genStep("verify the certificate is the same with the other appliance")
        other_tb = bpssl.parseSslCaCertsRest(other_app='yes')
        self.step.genInfo("Certificates with REST: %s" % selColumns(other_tb,[0,1]))
        self.step.genInfo("Expected Certs: %s" % cert_bs)
        assert_true(assertRecordsEqual(selColumns(other_tb,[0,1]), cert_bs))
        
    def tearDown(self):
        try:
            Sel().switchWindow(self.gms_win)
            self.step.genStep("Delete the new template group")
            self.tg.delTempGroup()
            LogoutGms().logout()
            Sel().switchWindow(self.ap_win)
            self.apssl.tb.delete()
            self.apssl.be.button(ui_name=self.apssl.el['button def_apply']).click(1)
            LogoutAp().logout()
            Sel().switchWindow(self.bp_win)
            self.bpssl.tb.delete()
            self.bpssl.be.button(ui_name=self.bpssl.el['button def_apply']).click(1)
            LogoutAp().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
