import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.support,
    pytest.mark.debugfiles,
    pytest.mark.test_support_debug_delete_files
]
class TestDebugFilesDeleteFiles(unittest.TestCase):
    """
    sel-637: Verify user can delete snapshot and tcpdump files
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        self.spsession.execute('snmp-server enable')
        
    def test_DebugFilesDeleteFiles(self):
        self.page = SupportDebug()
        file_type = {'snapshot':'button def_view_snapshot','tcpdump':'button def_view_tcpdump'}
        for ftype,btn in file_type.items():
            self.step.genStep("Switch file type view to %s" % self.page.el[btn])
            self.page.be.button(ui_name=self.page.el[btn]).click()
            self.step.genStep("Select Show 'All' option")
            self.page.be.select(ui_name=self.page.el['select show']).set(self.page.el['text option_all'])
            self.step.genStep("Generate a debug file from CLI")
            name = "tcpdump_%s.pcap" % genRandomChar('alphabet', 8) if ftype=='tcpdump' else 'snmpd'
            generateDumpFile(self.spsession, ftype, name)
            self.step.genStep("Click refresh button")
            self.page.be.button(ui_name=self.page.el['button def_refresh']).click()
            self.page.waitWaitingDialogInvisiable()
            self.step.genStep("Click 'x' to delete the debug file")
            orig_table = self.page.tb.data(columns=[self.page.el['table file_type'],self.page.el['table file_name']])
            file_entry = orig_table[0]
            self.page.tb.delete(row=file_entry[1])
            self.step.genStep("Verify the confirm dialog is displayed")
            assert_true(self.page.be.text(ui_name=self.page.el['text confirm_delete'], section=self.page.el['section confirm_dialog']).is_displayed())
            assert_true(self.page.be.button(ui_name=self.page.el['button delete'], section=self.page.el['section confirm_dialog']).is_displayed())
            assert_true(self.page.be.button(ui_name=self.page.el['button cancel'], section=self.page.el['section confirm_dialog']).is_displayed())
            self.step.genStep("Click %s button" % self.page.el['button delete'])
            self.page.be.button(ui_name=self.page.el['button delete'], section=self.page.el['section confirm_dialog']).click(1)
            self.page.waitWaitingDialogInvisiable()
            self.step.genStep("Verify Successful message is displayed")
            assert_true(self.page.be.text(ui_name=self.page.el['text successful_delete']).is_displayed())
            self.step.genStep("Verify the file is deleted")
            table_webui = self.page.tb.data(columns=[self.page.el['table file_type'],self.page.el['table file_name']])
            table_rest = self.page.parseRest(applianceGet(RestURL.DEBUG_FILES))
            assert_false(file_entry in table_webui)
            assert_false(file_entry in table_rest)
        
    def tearDown(self):
        try:
            removeDumpFile(self.spsession, 'snapshot', '*')
            removeDumpFile(self.spsession, 'tcpdump', '*')
            self.spsession.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
