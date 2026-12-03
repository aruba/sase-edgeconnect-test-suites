import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.sslcertstab,
    pytest.mark.test_sslcertstab_edit_validation
]

class TestSslCertsTabEditValidation(unittest.TestCase):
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
        self.report = SslCertsTab()
        self.common_el = self.report.be.el['common_element']
        self.report.vel=self.report.be.el['vxoa_conf_sslcerts']
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])

    def test_SslCertsTabEditValidation(self):
        self.step.genStep("click edit icon")
        self.report.tb.select(row=1,column=self.report.el['table edit'],click=20)
        self.edit_sec = self.report.be.icon(attr=self.common_el['icon edit_dialog'], attr_partial=False)
        self.edit_section = self.edit_sec.xpath
        self.report.vtb = self.report.tb(table=self.edit_section)

        path = self.drive_data['path'][0]
        path_expire = self.drive_data['ex_files'][0]
        ex_key = self.drive_data['ex_files'][1]
        self.error = self.report.be.icon(attr=self.report.vel['icon error'])
        cert = random.choice([x for x in self.drive_data['cert_files'] if 'none' in x])
        passphrase = self.drive_data['passphrase'][0]
        self.step.genStep("click add button then add related infor")
        self.report.be.button(ui_name=self.report.vel['button def_add'],section=self.edit_section).click(1)
        self.report.be.uploadfile(ui_name=self.report.vel['uploadfile cert'], section=self.report.vel['section add_cert']).set(path + cert + '.pfx')
        self.report.be.uploadfile(ui_name=self.report.vel['uploadfile key'], section=self.report.vel['section add_cert']).set(path_expire + ex_key + '.key')
        time.sleep(2)
        self.report.be.inputbox(ui_name=self.report.vel['inputbox passphrase'], section=self.report.vel['section add_cert']).set(passphrase)
        self.report.be.button(ui_name=self.report.vel['button dialog_add'], section=self.report.vel['section add_cert']).click(5)
        self.report.waitWaitingDialogInvisiable()
        assert_true(self.report.vel['text apply_error'] in self.report.be.icon(attr=self.report.el['icon add_content'],ignore_hidden = True,section=self.report.vel['section add_cert']).text)

        self.step.genStep("Upload an expired ca certificate.")
        self.report.be.uploadfile(ui_name=self.report.vel['uploadfile cert'], section=self.report.vel['section add_cert']).set(path_expire + ex_key + '.pem')
        self.report.be.uploadfile(ui_name=self.report.vel['uploadfile key'], section=self.report.vel['section add_cert']).set(path_expire + ex_key + '.key')
        self.report.be.inputbox(ui_name=self.report.vel['inputbox passphrase'], section=self.report.vel['section add_cert']).set(passphrase)
        self.report.be.button(ui_name=self.report.vel['button dialog_add'], section=self.report.vel['section add_cert']).click(5)
        self.report.waitWaitingDialogInvisiable()
        self.step.genStep("Verify expiration date is highlighted in red.")
        assert_true("color:red" in self.report.vtb.select(row=1, column=self.report.vel['table hdr_date'])['loc'].get_attribute('innerHTML'))
        self.report.vtb.delete()
        
        self.step.genStep("Upload a right file but enter wrong password.")
        self.report.be.button(ui_name=self.report.vel['button def_add'],section=self.edit_section).click(1)
        self.report.be.uploadfile(ui_name=self.report.vel['uploadfile cert'], section=self.report.vel['section add_cert']).set(path + cert + '.pfx')
        self.report.be.uploadfile(ui_name=self.report.vel['uploadfile key'], section=self.report.vel['section add_cert']).set(path + cert + '.key')
        self.report.be.inputbox(ui_name=self.report.vel['inputbox passphrase'], section=self.report.vel['section add_cert']).set("test")
        self.report.be.button(ui_name=self.report.vel['button dialog_add'], section=self.report.vel['section add_cert']).click(5)
        self.report.waitWaitingDialogInvisiable()
        assert_true(self.report.vel['text apply_error'] in self.report.be.icon(attr=self.report.el['icon add_content'],ignore_hidden = True,section=self.report.vel['section add_cert']).text)
        self.report.be.button(ui_name=self.report.vel['button def_cancel'], section=self.report.vel['section add_cert']).click(1)

        self.step.genStep("Upload a pem file but enter wrong password.")
        self.report.be.button(ui_name=self.report.vel['button def_add'],section=self.edit_section).click(1)
        self.report.be.uploadfile(ui_name=self.report.vel['uploadfile cert'], section=self.report.vel['section add_cert']).set(path + cert + '.pem')
        self.report.be.uploadfile(ui_name=self.report.vel['uploadfile key'], section=self.report.vel['section add_cert']).set(path + cert + '.pem')
        self.report.be.inputbox(ui_name=self.report.vel['inputbox passphrase'], section=self.report.vel['section add_cert']).set("test")
        self.report.be.button(ui_name=self.report.vel['button dialog_add'], section=self.report.vel['section add_cert']).click(5)
        self.report.waitWaitingDialogInvisiable()
        self.step.genStep("Verify error '%s' is displayed." % self.report.vel['text internal_error'])
        assert_true(self.error.is_displayed())
        assert_equal(self.error.text, self.report.vel['text internal_error'])
        self.report.be.button(ui_name=self.report.vel['button def_cancel'], section=self.report.vel['section add_cert']).click(1)

        self.step.genStep("Upload a right file but donot enter password.")
        self.report.be.button(ui_name=self.report.vel['button def_add'],section=self.edit_section).click(1)
        self.report.be.checkbox(ui_name=self.report.vel['checkbox pfx'], section=self.report.vel['section add_cert']).set(True)
        self.report.be.uploadfile(ui_name=self.report.vel['uploadfile cert'], section=self.report.vel['section add_cert']).set(path + cert + '.pfx')
        self.report.be.button(ui_name=self.report.vel['button dialog_add'], section=self.report.vel['section add_cert']).click(5)
        self.report.waitWaitingDialogInvisiable()
        self.step.genStep("Verify error '%s' is displayed." % self.report.vel['text internal_error'])
        assert_true(self.error.is_displayed())
        assert_equal(self.error.text, self.report.vel['text internal_error'])
        
    def tearDown(self):
        try:
            self.report.be.button(ui_name=self.report.vel['button dialog_cancel'],section=self.report.vel['section add_cert']).click(1)
            self.report.be.button(ui_name=self.common_el['button close_dialog'], section=self.edit_section).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
