import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.bypass,
    pytest.mark.TestBypassDialogDefaultView,
    pytest.mark.sanity_test
]
class TestBypassDialogDefaultView(unittest.TestCase):
    """
    Verify the default view of Bypass dialog
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_bypassDialogDefaultView(self):
        self.step.genStep("Open Bypass Dialog without selecting any appliances")
        bypass = Bypass()
        menu = Menu()
        menu.open(bypass.menu_nav[0], bypass.menu_nav[1])
        cel = bypass.be.el['common_element']
        
        self.step.genStep("Verify the title of the dialog")
        title = bypass.be.icon(attr=cel['icon dialog_title'], ignore_hidden=True, attr_partial=False).text
        self.step.genInfo("Dialog title: %s" % title)
        assert_equal(title, bypass.el['text title'])
        
        self.step.genStep("Close the Bypass dialog")
        bypass.be.button(ui_name=bypass.el['button close']).click()
        
        self.step.genStep("Open the Bypass Dialog with appliances selected")
        tree = DynaTree()
        tree.select(tree.el['link tree_root'])
        menu.open(bypass.menu_nav[0], bypass.menu_nav[1])
        
        self.step.genStep("Verify the title of the dialog")
        self.step.genInfo("Dialog title: %s" % title)
        assert_equal(title, bypass.el['text title'])
        
        self.step.genStep("Verify the table headers, radio buttons enable and disable are dispalyed")
        act_hdr = sorted(bypass.tb.header)
        exp_hdr = sorted(bypass.be.dict_filter(bypass.el, ['table ']).values())
        self.step.genInfo("Act hdr: %s, exp hdr: %s." % (act_hdr, exp_hdr))
        assert_equal(act_hdr, exp_hdr)
        assert_true(bypass.be.radiobutton(ui_name=bypass.el['radiobutton enable'], num=1).is_displayed())
        assert_true(bypass.be.radiobutton(ui_name=bypass.el['radiobutton disable'], num=2).is_displayed())
        
        self.step.genStep("Verify the buttons 'Start', 'Close' are enabled")
        assert_true(bypass.be.button(ui_name=bypass.el['button bypass']).is_enabled())
        assert_true(bypass.be.button(ui_name=bypass.el['button close']).is_enabled())
        
        self.step.genStep("Close the Bypass dialog")
        bypass.be.button(ui_name=bypass.el['button close']).click()

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
