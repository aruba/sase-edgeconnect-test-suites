import pytest
from api.common.apmgm_dependency import *
import datetime

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.license,
    pytest.mark.test_license_info
]
class TestLicenseInfo(unittest.TestCase):
    """
    Verify the license key and infomations are correct.
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def test_licenseInfo(self):
        al = AdminLicense()
        rest = al.parseLicenseRest()
        rest_license_key = rest.pop(0)

        start_date_str = custom_strftime(datetime.datetime.utcfromtimestamp(rest.pop(0)),"%a %b DAYSUFFIX %Y")
        rest_end_date = rest.pop(0)

        if rest_license_key:
            self.step.genStep("Verify license key is correct.")
            assert_true(al.be.inputbox(ui_name=al.el['inputbox license_key']).value == rest_license_key )

            self.step.genStep("Verify Start Date is correct.")
            assert_true(al.be.text(ui_name=start_date_str).is_displayed())

            self.step.genStep("Verify End date is correct.")
            if rest_end_date == "Perpetual" or rest_end_date=="None":
                end_date_str = "None"
            else:
                end_date_str = custom_strftime(datetime.datetime.utcfromtimestamp(rest_end_date),"%a %b DAYSUFFIX %Y")
            assert_true(al.be.text(ui_name = end_date_str).is_displayed())
        else:
            assert_true(al.be.text(ui_name = "Perpetual").is_displayed())

        self.step.genStep("Verify the all info are correct.")
        for i in rest:
            self.step.genInfo("Verify the info '{}' is displayed.".format(i))
            assert_true(al.be.text(ui_name=i).is_displayed())
            
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
