import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.erasenetworkmemory,
    pytest.mark.TestEraseDialogDefaultView,
    pytest.mark.sanity_test
]
class TestEraseDialogDefaultView(unittest.TestCase):
    """
    Verify the default view of Erase Network Memory dialog
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_eraseDialogDefaultView(self):
        self.step.genStep("Open Erase Network Memory Dialog without selecting any appliances")
        erase = EraseNetworkMemory()
        menu = Menu()
        menu.open(erase.menu_nav[0], erase.menu_nav[1])
        
        self.step.genStep("Verify the title of the dialog")
        cel = erase.be.el['common_element']
        title = erase.be.icon(attr=cel['icon dialog_title'], ignore_hidden=True, attr_partial=False).text
        self.step.genInfo("Dialog title: %s" % title)
        assert_equal(title, erase.el['text title'])
        
        self.step.genStep("Close the Erase Network Memory dialog.")
        erase.be.button(ui_name=erase.el['button close']).click()
        
        self.step.genStep("Open the Erase Network Memory Dialog with appliances selected")
        tree = DynaTree()
        tree.select(tree.el['link tree_root'])
        menu.open(erase.menu_nav[0], erase.menu_nav[1])
        
        self.step.genStep("Verify the title of the dialog")
        self.step.genInfo("Dialog title: %s" % title)
        assert_equal(title, erase.el['text title'])
        
        self.step.genStep("Verify the table is dispalyed")
        act_hdr = sorted(erase.tb.header)
        exp_hdr = sorted(erase.be.dict_filter(erase.el, ['table ']).values())
        self.step.genInfo("Act hdr: %s, exp hdr: %s." % (act_hdr, exp_hdr))
        assert_equal(act_hdr, exp_hdr)
        
        self.step.genStep("Verify the buttons 'Erase Network Memory', 'Close' are enabled")
        assert_true(erase.be.button(ui_name=erase.el['button erase']).is_enabled())
        assert_true(erase.be.button(ui_name=erase.el['button close']).is_enabled())
        
        self.step.genStep("Close the Erase Network Memory dialog")
        erase.be.button(ui_name=erase.el['button close']).click()

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
