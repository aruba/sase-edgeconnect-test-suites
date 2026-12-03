import pytest
from api.common.gms_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.upgradeappliances,
    pytest.mark.test_upgrade_app_dialog_default_view,
    pytest.mark.sanity_test
]
class TestUpgradeAppliancesDefultView(unittest.TestCase):
    """
    Verify the default view of Upgrade Appliances
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        tree = DynaTree()
        self.appname = tree.getAppIPName()
        tree.select(self.drive_data["root_node"][0])

    def test_upgradeAppliancesDefultView(self):
        self.step.genStep("Click 'Upgrade Appliances' link in Maintenance menu.")
        menu = Menu()
        menu.open(menu.el['link administration'],menu.el['link mtn_upgrade_app'])
        time.sleep(15)
        
        self.step.genStep("Verify the dialog is displayed.")
        upgrade_app = UpgradeAppliances()
        assert_true(upgrade_app.be.icon(attr=upgrade_app.el['icon upgrade_app_dialog'],attr_partial=False).is_displayed())
        
        self.step.genStep("Verify the title of 'Upgrade Appliances' dialog is correct.")
        assert_equal(upgrade_app.el['text title'], upgrade_app.be.icon(attr=upgrade_app.be.el['common_element']['icon dialog_title'],attr_partial=False,ignore_hidden=True,comment='Title').text)

        self.step.genStep("Verify the {0} table header is correct.".format(upgrade_app.el['section vxoa_image_table']))
        exp_hdr = list(upgrade_app.be.dict_filter(upgrade_app.el, ['table img_']).values())
        act_hdr = [x for x in upgrade_app.tb.header if x]
        self.step.genInfo("Expected: %s, actual: %s" % (exp_hdr,act_hdr))
        assert_equal(sorted(exp_hdr),sorted(act_hdr))

        self.step.genStep("Verify the {0} table header is correct.".format(upgrade_app.el['section target_app_table']))
        exp_hdr = list(upgrade_app.be.dict_filter(upgrade_app.el, ['table app_']).values())
        act_hdr = [x for x in upgrade_app.app_tb.header if x]
        self.step.genInfo("Expected: %s, actual: %s" % (exp_hdr,act_hdr))
        assert_equal(sorted(exp_hdr),sorted(act_hdr))
        
        self.step.genStep("Verify 'Upload VXOA Image', '%s' and '%s' buttons are enabled." % (self.drive_data["upgrade_buttons"][0],self.drive_data["upgrade_buttons"][1]))
        assert_true(upgrade_app.be.uploadfile(ui_name=upgrade_app.el['uploadfile upload_image']).is_enabled())
        assert_false(upgrade_app.be.button(ui_name=upgrade_app.el['button upgrade'],section=upgrade_app.be.icon(attr=upgrade_app.el['icon upgrade_app_dialog'])).is_enabled())  #'Upgrade' button status
        assert_true(upgrade_app.be.button(ui_name=upgrade_app.el['button close'],section=upgrade_app.be.icon(attr=upgrade_app.el['icon upgrade_app_dialog'])).is_enabled())  #'Close' button status
        
        self.step.genStep("Verify the 'Upgrade Options' is displayed and correct.")
        assert_true(upgrade_app.be.radiobutton(ui_name=upgrade_app.el['radiobutton install_only'],
                                               axes='preceding-sibling', section = 'Upgrade Options').is_displayed())
        assert_true(upgrade_app.be.radiobutton(ui_name=upgrade_app.el['radiobutton install_reboot'],
                                               axes='preceding-sibling', section = 'Upgrade Options').is_displayed())
        assert_true(upgrade_app.be.radiobutton(ui_name=upgrade_app.el['radiobutton install_switch_partition'],
                                               axes='preceding-sibling', section = 'Upgrade Options').is_displayed())
        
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
