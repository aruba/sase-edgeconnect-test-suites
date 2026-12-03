import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.sync,
    pytest.mark.TestSyncDialogDefaultView,
    pytest.mark.sanity_test
]
class TestSyncDialogDefaultView(unittest.TestCase):
    """
    Verify the default view of Sync Appliances dialog.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_syncDialogDefaultView(self):
        self.step.genStep("Open the Sync Dialog with appliances selected")
        sync = Sync()
        cel = sync.be.el['common_element']
        tree = DynaTree()
        tree.select(tree.el['link tree_root'])
        time.sleep(5)
        menu = Menu()
        menu.open(menu.el['link administration'], menu.el['link mtn_sync'])
        
        self.step.genStep("Verify sync dialog is displayed.")
        dlg = sync.be.icon(attr=sync.be.el['common_element']['icon main_dlg'])
        assert_true(dlg.is_displayed())
        
        self.step.genStep("Verify the title of the dialog")
        title = sync.be.icon(attr=cel['icon dialog_title'], ignore_hidden=True, attr_partial=False).text
        self.step.genInfo("Dialog title: %s" % title)
        assert_equal(title, sync.el['text title'])
        
        self.step.genStep("Verify table headers are correct.")
        act_hdr = sorted(sync.tb.header)
        exp_hdr = sorted(sync.be.dict_filter(sync.el, ['table hdr_']).values())
        self.step.genInfo("Act hdr: %s, exp hdr: %s." % (act_hdr, exp_hdr))
        assert_equal(act_hdr, exp_hdr)
        
        self.step.genStep("Verify the buttons 'Synchronize', 'Close' are enabled")
        assert_true(sync.be.button(ui_name=sync.el['button sync']).is_enabled())
        assert_true(sync.be.button(ui_name=sync.el['button close']).is_enabled())
        
        self.step.genStep("Close the Sync dialog and verify sync dialog is concealed.")
        sync.be.button(ui_name=sync.el['button close']).click()
        assert_false(dlg.is_displayed())

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
