import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.sslforsaastab,
    pytest.mark.test_sslforsaastab_edit_validation
]

class TestSslforsaasTabEditValidation(unittest.TestCase):
    """
    Function validation after click edit
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tree = DynaTree()
        this_app = ApMgmGlobals.getAppliance()
        self.appliance_1 = this_app['mgmt_addr'] + ' ' + '(' + this_app['name'].upper() + ')'
        self.tree.select(self.appliance_1)
        self.menu = Menu()
        self.report = SslforsaasTab()
        self.common_el = self.report.be.el['common_element']
        self.report.vel=self.report.be.el['vxoa_conf_saasopt']
        self.edit_sec = self.report.be.icon(attr=self.common_el['icon edit_dialog'], attr_partial=False)
        self.edit_section = self.edit_sec.xpath
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
    def __verifyStatus(self, btn):
        assert_equal(btn, self.report.be.button(ui_name = self.report.vel['button def_apply'],section=self.edit_section).is_enabled())
        assert_equal(btn, self.report.be.button(ui_name = self.report.vel['button def_cancel'],section=self.edit_section).is_enabled())
        
    def test_SslforsaasTabEditValidation(self):
        self.step.genStep("click edit icon")
        self.report.tb.select(row=1,column=self.report.el['table edit'],click=20)

        path_expire = self.drive_data['ex_files'][0]
        ex_key = self.drive_data['ex_files'][1]
        passphrase = self.drive_data['passphrase'][0]
        self.step.genStep("check the status about apply and cancel button")
        self.__verifyStatus(False)
        
        self.step.genStep('Verify when the expired CA uploaded, the Expiration is displayed in red')
        self.step.genInfo('Uploading an expired CA')
        self.report.be.radiobutton(ui_name=self.report.vel['radiobutton def_decrypt'],ignore_hidden=True,section=self.edit_section).set(True)
        self.report.be.button(ui_name=self.report.vel['button approve'],section=self.report.vel['section ssl_decypt']).click(5)
        self.__verifyStatus(True)
        self.report.be.radiobutton(ui_name = self.report.vel['radiobutton def_custom_ca'],
                               ignore_hidden=True, axes="preceding-sibling",section=self.edit_section).set(True)
        self.report.be.button(ui_name = self.report.vel['button def_upload_replace'],section=self.edit_section).click(1)
        self.report.be.uploadfile(ui_name=self.report.vel['uploadfile cert'], section=self.report.vel['section add_ssl_cert']).set(path_expire + ex_key + '.pem')
        self.report.be.uploadfile(ui_name=self.report.vel['uploadfile key'], section=self.report.vel['section add_ssl_cert']).set(path_expire + ex_key + '.key')
        time.sleep(2)
        self.report.be.inputbox(ui_name=self.report.vel['inputbox passphrase'], section=self.report.vel['section add_ssl_cert']).set(passphrase)
        self.report.be.button(ui_name=self.report.vel['button add_cert'], section=self.report.vel['section add_ssl_cert']).click(5)
        self.report.be.button(ui_name=self.report.vel['button def_apply'],section=self.edit_section).click(3)
        self.report.waitWaitingDialogInvisiable()
        self.step.genStep("verify the expiration Date from black to red")
        colur = "color:red"
        assert_true(colur in self.report.tb.select(row=1, column=self.report.el['table exp_date'])['loc'].get_attribute('innerHTML'))
        
    def tearDown(self):
        try:
            self.report.tb.select(row=1,column=self.report.el['table edit'],click=20)
            self.report.be.radiobutton(ui_name=self.report.vel['radiobutton def_dont_decrypt'],ignore_hidden=True,section=self.edit_section).set(True)
            self.report.be.radiobutton(ui_name = self.report.vel['radiobutton def_builtin_ca'],
                                     ignore_hidden=True, axes="preceding-sibling",section=self.edit_section).set(True)
            self.report.be.button(ui_name=self.report.vel['button def_apply'],section=self.edit_section).click(1)
            self.report.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
