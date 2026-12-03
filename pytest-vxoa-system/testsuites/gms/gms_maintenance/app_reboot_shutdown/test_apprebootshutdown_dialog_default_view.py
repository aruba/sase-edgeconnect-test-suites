import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.apprebootshutdown,
    pytest.mark.TestAppRebootShudownDialogDefaultView,
    pytest.mark.sanity_test
]
class TestAppRebootShudownDialogDefaultView(unittest.TestCase):
    """
    Verify the default view of Reboot/Shutdown dialog
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_ApprebootShutdownDialogDefaultView(self):
        tree = DynaTree()
        tree.disselect(tree.el['link tree_root'])

        self.step.genStep("Open Reboot/Shutdown Dialog without selecting any appliances")
        rs = RebootShutdown()
        menu = Menu()
        els = rs.be.el['gms_reboot_shutdown_dialog']
        cel = rs.be.el['common_element']
        menu.open(rs.menu_nav[0], rs.menu_nav[1])
        
        self.step.genStep("Verify the Reboot/Shutdown dialog title")
        title = rs.be.icon(attr=cel['icon dialog_title'], ignore_hidden=True, attr_partial=False).text
        self.step.genInfo("Dialog title: %s" % title)
        assert_equal(title, els['section reboot_shutdown_dialog'])

        self.step.genStep("Close the dialog")
        rs.be.button(ui_name=els['button def_cancel'], section=els['section reboot_shutdown_dialog']).click()
        
        self.step.genStep("Open the Reboot/Shutdown Dialog with appliances selected")
        tree.select(tree.el['link tree_root'])
        menu.open(menu.el['link administration'], menu.el['link mtn_reboot_shutdown'])
        time.sleep(5)
        
        self.step.genStep("Verify the Reboot/Shutdown dialog title")
        title = rs.be.icon(attr=cel['icon dialog_title'], ignore_hidden=True, attr_partial=False).text
        self.step.genInfo("Dialog title: %s" % title)
        assert_equal(title, els['section reboot_shutdown_dialog'])
        
        self.step.genStep("Verify the following elements are displayed")
        for key,val in list(rs.be.dict_filter(els, ['def_']).items()):
            self.step.genInfo("Verify the element '%s' is displayed" % val)
            assert_true(rs.be.auto_detect(element_type=key, ui_name=val,section=els['section alert_dialog']).is_displayed())

        self.step.genStep("Verify the table header are displayed correctly")
        assert_equal(sorted(rs.tb.header), sorted(rs.be.dict_filter(els, ['table ']).values()))
            
        self.step.genStep("Verify if radio button is selected: 'Reboot' - True, 'Shut Down' - False")
        assert_true(rs.be.radiobutton(ui_name=els['radiobutton def_reboot']).value)
        assert_false(rs.be.radiobutton(ui_name=els['radiobutton def_shutdown'], num=2).value)
        
        self.step.genStep("Verify checkboxes are not checked: 'Switch partition before reboot', 'Reboot Clean'")
        assert_false(rs.be.checkbox(ui_name=els['checkbox def_switch_partition']).value)
        assert_false(rs.be.checkbox(ui_name=els['checkbox def_reboot_clean']).value)
        
        self.step.genStep("Verify the buttons are enabled: 'Reboot Now', 'Cancel'")
        assert_true(rs.be.button(ui_name=els['button def_reboot_now']).is_enabled())
        assert_true(rs.be.button(ui_name=els['button def_cancel']).is_enabled())
        
        self.step.genStep("Verify the default view is correct when Shutdown Radiobutton is selected")
        rs.be.radiobutton(ui_name=els['radiobutton def_shutdown'], num=2).set(True)
        assert_false(rs.be.checkbox(ui_name=els['checkbox def_switch_partition']).is_enabled())
        assert_false(rs.be.checkbox(ui_name=els['checkbox def_reboot_clean']).is_enabled())
        assert_true(rs.be.button(ui_name=els['button shutdown_now']).is_displayed())
        assert_true(rs.be.button(ui_name=els['button shutdown_now']).is_enabled())

        self.step.genStep("Close the Reboot/Shutdown dialog")
        rs.be.button(ui_name=els['button def_cancel'], section=els['section reboot_shutdown_dialog']).click()
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
