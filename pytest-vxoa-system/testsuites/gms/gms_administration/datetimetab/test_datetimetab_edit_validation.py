import lab_credentials
import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.datetimetab,
    pytest.mark.test_datetimetab_edit_validation
]
class TestDateTimeTabEditValidation(unittest.TestCase):
    """
    Validations for DateTime tab Edit dialog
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
        self.report = DateTimeTab()
        self.report.vel = self.report.be.el['vxoa_admin_datetime']
        self.common_el = self.report.be.el['common_element']
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
    def test_DateTimeTabEditValidation(self):
        self.step.genStep("click edit icon")
        self.report.tb.select(row=1,column=self.report.el['table edit'],click=10)
        self.edit_sec = self.report.be.icon(attr=self.common_el['icon edit_dialog'], attr_partial=False)
        self.edit_section = self.edit_sec.xpath
        self.report.vtb = self.report.tb(table=self.edit_section)

        msg_bar = self.report.be.icon(attr=self.common_el['icon global_msg'])
        
        self.step.genStep("Select the Manual mode.")
        self.report.be.radiobutton(ui_name=self.report.vel['radiobutton def_manual'], ignore_hidden=True).set(True)
        
        neg_vals = negValue(valid_type="number", valid_range=[0,0])
        neg_vals.extend(self.drive_data['invalid_date'])
        for neg in neg_vals:
            self.step.genStep("Testing invalid value: %s" % neg)
            self.report.be.inputbox(ui_name=self.report.vel['inputbox def_date'], ignore_hidden=True).set(neg)
            time.sleep(2)
            self.step.genStep("Verify validation message")
            assert_true(msg_bar.is_displayed())
            assert_equal(msg_bar.text, self.report.vel['text invalid_date'])
        self.report.be.button(ui_name=self.common_el['button cancel'], section=self.edit_section).click()
        
        self.step.genStep("Select the Manual mode.")
        self.report.be.radiobutton(ui_name=self.report.vel['radiobutton def_manual'], ignore_hidden=True).set(True)
        
        neg_vals = negValue(valid_type="number", valid_range=[0,0])
        neg_vals.extend(self.drive_data['invalid_time'])
        for neg in neg_vals:
            self.step.genStep("Testing invalid value: %s" % neg)
            self.report.be.inputbox(ui_name=self.report.vel['inputbox def_time'], ignore_hidden=True, axes='following-sibling', section=self.report.vel['section date_time']).set(neg)
            self.step.genStep("Verify validation message")
            assert_true(msg_bar.is_displayed())
            assert_equal(msg_bar.text, self.report.vel['text invalid_time'])
        self.report.be.button(ui_name=self.common_el['button cancel'], section=self.edit_section).click()
        
        self.step.genStep("Select the NTP mode.")
        self.report.be.radiobutton(ui_name=self.report.vel['radiobutton def_ntp'], ignore_hidden=True).set(True)
        
        self.step.genStep("Remove All NTP server, and verify message")
        self.report.vtb.delete()
        self.report.be.button(ui_name=self.report.vel['button apply'], section=self.edit_section).click()
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.report.vel['text no_ntp_message'])
        
        self.report.be.button(ui_name=self.report.vel['button def_add']).click()
        
        neg_vals = negValue(valid_type="number", valid_range=[0,0])
        for neg in neg_vals:
            self.step.genStep("Testing invalid value: %s" % neg)
            self.report.vtb.set(row=1, value={self.report.vel['table hdr_server']: neg})
            assert_true(msg_bar.is_displayed())
            assert_equal(msg_bar.text, self.report.vel['text invalid_ip'])
        
        invalid_ip = (lab_credentials.get('ip_2727'))
        self.step.genStep("Testing invalid value: %s" % invalid_ip)
        self.report.vtb.set(row=1, value={self.report.vel['table hdr_server']: invalid_ip})
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.report.vel['text invalid_ip_loopback'])
        
        invalid_ip = (lab_credentials.get('ip_3140'))
        self.step.genStep("Testing invalid value: %s" % invalid_ip)
        self.report.vtb.set(row=1, value={self.report.vel['table hdr_server']: invalid_ip})
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.report.vel['text invalid_ip_multicast'])
    
    def tearDown(self):
        try:
            self.report.be.button(ui_name=self.common_el['button close_dialog'], section=self.edit_section).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
