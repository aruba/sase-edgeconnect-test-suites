import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.sslcertstab,
    pytest.mark.test_sslcertstab_edit_expire_validation
]

class TestSslCertsTabEditExpireValidation(unittest.TestCase):
    """
    Expoire data validation after click edit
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
        
    def test_SslCertsTabEditExpireValidation(self):
        self.step.genStep("click edit icon")
        self.report.tb.select(row=1,column=self.report.el['table edit'],click=20)
        self.edit_sec = self.report.be.icon(attr=self.common_el['icon edit_dialog'], attr_partial=False)
        self.edit_section = self.edit_sec.xpath
        self.report.vtb = self.report.tb(table=self.edit_section)

        path_expire = self.drive_data['ex_files'][0]
        ex_key = self.drive_data['ex_files'][1]
        passphrase = self.drive_data['passphrase'][0]
        self.step.genStep("click add button then add related infor")
        self.report.be.button(ui_name=self.report.vel['button def_add'],section=self.edit_section).click(1)
        self.report.be.uploadfile(ui_name=self.report.vel['uploadfile cert'], section=self.report.vel['section add_cert']).set(path_expire + ex_key + '.pem')
        self.report.be.uploadfile(ui_name=self.report.vel['uploadfile key'], section=self.report.vel['section add_cert']).set(path_expire + ex_key + '.key')
        time.sleep(2)
        self.report.be.inputbox(ui_name=self.report.vel['inputbox passphrase'], section=self.report.vel['section add_cert']).set(passphrase)
        self.report.be.button(ui_name=self.report.vel['button dialog_add'], section=self.report.vel['section add_cert']).click(1)
        self.report.waitWaitingDialogInvisiable()
        self.step.genStep("verify the expiration Date from black to red")
        colur = "color:red"
        assert_true(colur in self.report.vtb.select(row=1, column=self.report.vel['table hdr_date'])['loc'].get_attribute('innerHTML'))

    def tearDown(self):
        try:
            self.report.vtb.delete()
            self.report.be.button(ui_name=self.report.vel['button def_apply'],section=self.edit_section).click(3)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()     
