import pytest
from api.common.apmgm_dependency import *
import datetime

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.license,
    pytest.mark.test_license_add_del_license_key
]
class TestLicenseAddDelLicenseKey(unittest.TestCase):
    """
    Verify the license can be added/deleted.
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.spsession = ApplianceSession(ApMgmGlobals().getAppliance())
        self.spshell = session.Appliance_Shell(ApMgmGlobals.getAppliance())
    
    def test_licenseAddDelLicenseKey(self):
        al = AdminLicense()
        self.rest = al.parseLicenseRest()
        self.step.genStep("{}".format(self.rest))
        self.step.genInfo("The license key is: '{}'".format(self.rest[0]))
        #Delete License
        self.step.genStep("Verify license key can be deleted.")
        self.step.genInfo("Clear the {} value.".format(al.el['inputbox license_key']))
        al.be.inputbox(ui_name=al.el['inputbox license_key']).set('')
        
        self.step.genInfo("Verify license key can be deleted.")
        assert_true(al.be.button(ui_name=al.el['button def_apply']).is_enabled())
        
        self.step.genInfo("Click {} button, verify the confirmation message is displayed.".format(al.el['button def_apply']))
        al.be.button(ui_name=al.el['button def_apply']).click(1)
        assert_true(al.be.text(ui_name=al.el['text confirm_del_license_msg']).is_displayed())
        al.be.button(ui_name=al.el['button delete']).click(1)
        al.waitWaitingDialogInvisiable()
        for i in al.parseLicenseRest()[:2]:
            assert_equal(i, '')
        Sel().refresh()
        time.sleep(10)
        no_lic_msg = al.be.icon(attr=al.el['icon license_hdr_msg']).text
        assert_equal(al.el['text license_hdr_msg'], no_lic_msg)
        #Add License
        self.step.genStep("Verify license key can be added.")
        lic_loc = al.be.inputbox(ui_name=al.el['inputbox license_key']).loc
        for i in self.rest[0]:
            lic_loc.send_keys(i)
            time.sleep(1)
        time.sleep(30)
        assert_true(al.be.text(ui_name=al.el['text new_license']).is_displayed())
        assert_true(al.be.button(ui_name=al.el['button def_apply']).is_enabled())
        al.be.button(ui_name=al.el['button def_apply']).click(10)
        al.waitWaitingDialogInvisiable()
        sel = Sel()
        sel.refresh()
        time.sleep(10)
        self.step.genStep("Verify the start date is correct")
        start_date_str = custom_strftime(datetime.datetime.utcfromtimestamp(self.rest[1]),"%a %b DAYSUFFIX %Y")
        assert_true(al.be.text(ui_name=start_date_str,section=al.be.icon(attr=al.el['section container']).xpath).is_displayed())

        self.step.genStep("Verify the end date is correct")
        if self.rest[2] != "None":
            end_date_str = custom_strftime(datetime.datetime.utcfromtimestamp(self.rest[2]),"%a %b DAYSUFFIX %Y")
            assert_true(al.be.text(ui_name=end_date_str,section=al.be.icon(attr=al.el['section container']).xpath).is_displayed())
        else:
            assert_true(al.be.text(ui_name=self.rest[2], section=al.be.icon(attr=al.el['section container']).xpath).is_displayed())
        self.step.genStep("Verify the all info are correct.")
        for i in self.rest[3:]:
            self.step.genInfo("Verify the info '{}' is displayed.".format(i))
            assert_true(al.be.text(ui_name=i, section=al.be.icon(attr=al.el['section container']).xpath).is_displayed())
        assert_equal(self.rest, al.parseLicenseRest())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
            installLicense(self.spsession, self.rest[0])
            self.spsession.close()
            self.spshell.close()
