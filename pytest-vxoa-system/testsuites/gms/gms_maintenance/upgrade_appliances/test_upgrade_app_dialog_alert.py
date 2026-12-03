import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.upgradeappliances,
    pytest.mark.test_upgrade_app_dialog_alert
]
class TestUpgradeAppliancesAlert(unittest.TestCase):
    """
    Verify the popup message displayed when we do not select any appliance.
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())

    def test_upgradeAppliancesAlert(self):
        self.step.genStep("Click 'Upgrade Appliances' link in Maintenance menu.")
        menu = Menu()
        menu.open(menu.el['link administration'],menu.el['link mtn_upgrade_app'])
        
        self.step.genStep("Verify the dialog is displayed.")
        upgrade_app = UpgradeAppliances()
        assert_true(upgrade_app.be.icon(attr=upgrade_app.el['icon upgrade_app_dialog'],attr_partial=False).is_displayed())
        
        self.step.genStep("Verify the title of 'Upgrade Appliances' dialog is correct.")
        assert_equal(upgrade_app.el['text title'], upgrade_app.be.icon(attr=upgrade_app.be.el['common_element']['icon dialog_title'],attr_partial=False,ignore_hidden=True,comment='Title').text)
        
        self.step.genStep("Close the 'Upgrade Appliances' dialog.")
        upgrade_app.be.button(ui_name=upgrade_app.el['button close']).click(1)
        
        self.step.genStep("Verify the dialog is closed.")
        assert_false(upgrade_app.be.icon(attr=upgrade_app.el['icon upgrade_app_dialog'],attr_partial=False).is_displayed())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
