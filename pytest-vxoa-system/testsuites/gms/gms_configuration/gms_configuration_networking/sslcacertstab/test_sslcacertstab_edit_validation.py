import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.sslcacertstab,
    pytest.mark.test_sslcacertstab_edit_validation
]
class TestSslCaCertsTabEditValidation(unittest.TestCase):
    """
    Validations for SSL CA Certificates tab Edit dialog
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tree = DynaTree()
        self.app = ApMgmGlobals.getAppliance()
        self.app_name = self.app['mgmt_addr'] + ' ' + '(' + self.app['name'].upper() + ')'
        self.tree.select(self.app_name)
        self.menu = Menu()
        self.report = SslCaCertsTab()
        self.report.vel = self.report.be.el['vxoa_conf_sslcacerts']
        self.common_el = self.report.be.el['common_element']
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
    def test_SslCaCertsTabEditValidation(self):
        self.step.genStep("click edit icon")
        self.report.tb.select(row=1,column=self.report.el['table edit'],click=10)
        self.edit_sec = self.report.be.icon(attr=self.common_el['icon edit_dialog'], attr_partial=False)
        self.edit_section = self.edit_sec.xpath
        self.report.vtb = self.report.tb(table=self.edit_section)
        
        self.msg_bar = self.report.be.icon(attr=self.common_el['icon global_msg'])
        self.error = self.report.be.icon(attr=self.report.vel['icon error'])
        self.path = "resources/certs/"
        self.expath = "resources/certs/expiredcerts/"
        
        self.step.genStep("Upload an expired ca certificate.")
        self.report.vtb.delete()
        self.__config(self.expath + self.drive_data['ex_files'][0] + ".pem")
        self.step.genStep("Verify expiration date is highlighted in red.")
        assert_true("color:red" in self.report.vtb.select(row=1, column=self.report.vel['table hdr_date'])['loc'].get_attribute('innerHTML'))
        self.report.vtb.delete()
        
        self.step.genStep("Add duplicated certificates.")
        self.__config(self.path + self.drive_data['cert_files'][0] + '.pem')
        self.__config(self.path + self.drive_data['cert_files'][0] + '.pem')
        self.step.genStep("Verify error '%s' is displayed." % self.report.vel['text add_error_msg'])
        assert_true(self.msg_bar.is_displayed())
        assert_equal(self.msg_bar.text, self.report.vel['text add_error_msg'])
        self.report.vtb.delete()
        
        self.step.genStep("Upload a wrong file like PEM cert into PFX certificate.")
        self.__config(self.path + self.drive_data['cert_files'][0] + '.pem', True, self.drive_data['password'][0])
        self.step.genStep("Verify error '%s' is displayed." % self.report.vel['text internal_error'])
        assert_true(self.error.is_displayed())
        assert_equal(self.error.text, self.report.vel['text internal_error'])
        self.report.be.button(ui_name=self.report.vel['button def_cancel'], section=self.report.vel['section add_cert']).click(1)
        
        self.step.genStep("Upload a right file but enter wrong password.")
        self.__config(self.path + self.drive_data['cert_files'][0] + '.pfx', True, genRandomChar('alphabet', 9))
        self.step.genStep("Verify error '%s' is displayed." % self.report.vel['text internal_error'])
        assert_true(self.error.is_displayed())
        assert_equal(self.error.text, self.report.vel['text internal_error'])
        self.report.be.button(ui_name=self.report.vel['button def_cancel'], section=self.report.vel['section add_cert']).click(1)
        
    def __config(self, name, pfx=False, password=None):
        self.step.genStep('Add a PEM certificate file: %s, is pfx: %s, password: %s.' % (name, pfx, password))
        self.report.be.button(ui_name=self.report.vel['button def_add']).click(2)
        self.report.be.checkbox(ui_name=self.report.vel['checkbox sub_box'], section=self.report.vel['section add_cert']).set(pfx)
        self.report.be.uploadfile(ui_name=self.report.vel['uploadfile cert'], section=self.report.vel['section add_cert']).set(name)
        if password != None: self.report.be.inputbox(ui_name=self.report.vel['inputbox password'], section=self.report.vel['section add_cert']).set(password)
        self.report.be.button(ui_name=self.report.vel['button dialog_add'], section=self.report.vel['section add_cert']).click(2)
        self.report.waitWaitingDialogInvisiable()
        
    def tearDown(self):
        try:
            self.report.be.button(ui_name=self.common_el['button close_dialog'], section=self.edit_section).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
