import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.support,
    pytest.mark.debugfiles,
    pytest.mark.test_support_debug_gen_sysdump
]
class TestDebugFilesGenSysDump(unittest.TestCase):
    """
    sel-630: Verify user can generate and delete sys dump
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_DebugFilesGenSysDump(self):
        self.page = SupportDebug()
        self.step.genStep("Get Debug files before generating")
        orig_files = self.page.parseRest(applianceGet(RestURL.DEBUG_FILES))
        self.step.genStep("Click '%s' button" % self.page.el['button def_gen_sysdump'])
        self.page.be.button(ui_name=self.page.el['button def_gen_sysdump']).click()
        self.step.genStep("Verify the confirm dialog is displayed")
        assert_true(self.page.be.text(ui_name=self.page.el['text confirm_sysdump'], section=self.page.el['section confirm_dialog']).is_displayed())
        assert_true(self.page.be.button(ui_name=self.page.el['button ok'], section=self.page.el['section confirm_dialog']).is_displayed())
        assert_true(self.page.be.button(ui_name=self.page.el['button cancel'], section=self.page.el['section confirm_dialog']).is_displayed())
        self.step.genStep("Click '%s' button" % self.page.el['button cancel'])
        self.page.be.button(ui_name=self.page.el['button cancel'], section=self.page.el['section confirm_dialog']).click()
        self.step.genStep("Verify the confirm dialog is concealed")
        assert_false(self.page.be.text(ui_name=self.page.el['text confirm_sysdump'], section=self.page.el['section confirm_dialog']).is_existed())
        self.step.genStep("Verify the active view is '%s'" % self.page.el['button def_view_all'])
        button_attr = self.page.be.button(ui_name=self.page.el['button def_view_all']).attr_class
        assert_true(self.page.be.el['common_element']['icon active_status'] in button_attr)
        self.step.genStep("Verify the global message is not displayed")
        msg_bar = self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg'])
        assert_false(msg_bar.is_displayed())
        self.step.genStep("Verify file is not generated")
        cancel_files = self.page.parseRest(applianceGet(RestURL.DEBUG_FILES))
        assert_true(assertRecordsEqual(orig_files, cancel_files))
        self.step.genStep("Click '%s' button and '%s' button" % (self.page.el['button def_gen_sysdump'], self.page.el['button ok']))
        self.page.be.button(ui_name=self.page.el['button def_gen_sysdump']).click()
        self.page.be.button(ui_name=self.page.el['button ok'], section=self.page.el['section confirm_dialog'], ignore_hidden=True).click()
        self.step.genStep("Verify the global message is displayed")
        assert_true(msg_bar.is_displayed())
        assert_equal(self.page.el['text generating_sysdump'], msg_bar.text)
        self.step.genStep("Verify '%s' button is disabled" % self.page.el['button def_gen_sysdump'])
        assert_false(self.page.be.button(ui_name=self.page.el['button def_gen_sysdump']).is_enabled())
        self.step.genStep("Wait until the file is generated")
        self.page.be.wait(900).until(self.page.be.ec.text_to_be_present_in_element(msg_bar.xpath, self.page.el['text generated_sysdump']))
        time.sleep(2)
        self.step.genStep("Verify '%s' button is enabled" % self.page.el['button def_gen_sysdump'])
        assert_true(self.page.be.button(ui_name=self.page.el['button def_gen_sysdump']).is_enabled())
        self.step.genStep("Verify the active view is '%s'" % self.page.el['button def_view_sysdump'])
        button_attr = self.page.be.button(ui_name=self.page.el['button def_view_sysdump']).attr_class
        assert_true(self.page.be.el['common_element']['icon active_status'] in button_attr)
        self.step.genStep("Verify file is generated and selected")
        gen_files = self.page.parseRest(applianceGet(RestURL.DEBUG_FILES))
        new_file_set = set(tuple(x) for x in gen_files) - set(tuple(x) for x in orig_files)
        new_file_entry = [x for x in list(list(x) for x in new_file_set) if 'tgz' in x[1]]
        assert_true(new_file_entry)
        assert_true('selected' in self.page.be.text(ui_name=new_file_entry[0][1]).attr_class)
        self.step.genStep("Click x to delete the file")
        self.page.tb.delete(row=new_file_entry[0][1])
        self.step.genStep("Verify the confirm dialog is displayed")
        assert_true(self.page.be.text(ui_name=self.page.el['text confirm_delete'], section=self.page.el['section confirm_dialog']).is_displayed())
        assert_true(self.page.be.button(ui_name=self.page.el['button delete'], section=self.page.el['section confirm_dialog']).is_displayed())
        assert_true(self.page.be.button(ui_name=self.page.el['button cancel'], section=self.page.el['section confirm_dialog']).is_displayed())
        self.step.genStep("Click %s button and verify" % self.page.el['button cancel'])
        self.page.be.button(ui_name=self.page.el['button cancel'], section=self.page.el['section confirm_dialog']).click()
        del_cancel_files = self.page.parseRest(applianceGet(RestURL.DEBUG_FILES))
        assert_false(self.page.be.text(ui_name=self.page.el['text confirm_delete'], section=self.page.el['section confirm_dialog']).is_existed())
        assert_true(assertRecordsEqual(gen_files, del_cancel_files))
        self.step.genStep("Click x to delete the file again")
        self.page.tb.delete(row=new_file_entry[0][1])
        self.step.genStep("Click %s button" % self.page.el['button delete'])
        self.page.be.button(ui_name=self.page.el['button delete'], section=self.page.el['section confirm_dialog'], ignore_hidden=True).click(1)
        self.page.waitWaitingDialogInvisiable()
        self.step.genStep("Verify Successful message is displayed")
        assert_true(self.page.be.text(ui_name=self.page.el['text successful_delete']).is_displayed())
        self.step.genStep("Verify the file is deleted")
        del_files = self.page.parseRest(applianceGet(RestURL.DEBUG_FILES))
        assert_false(new_file_entry[0] in del_files)
        
    def tearDown(self):
        try:
            spsession = ApplianceSession(ApMgmGlobals.getAppliance())
            removeDumpFile(spsession, 'sysdump', '*')
            spsession.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
