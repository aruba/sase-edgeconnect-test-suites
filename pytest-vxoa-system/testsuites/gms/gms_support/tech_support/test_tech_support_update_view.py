import pytest
from api.common.gms_dependency import *
import session

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_support,
    pytest.mark.tech_support,
    pytest.mark.test_tech_support_update_view
]
class TestTechSupportUpdateView(unittest.TestCase):
    """
    Verify the update button and switch view buttons in Tech Support tab
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        sp = ApMgmGlobals.getAppliance()
        self.spsession = ApplianceSession(sp)
        tree = DynaTree()
        ipname = "%s (%s)" % (sp["mgmt_addr"], sp["name"].upper())
        tree.select(ipname)
        
    def __verifyFilesTable(self, view_text, dump_type):
        ui_entries = self.ts.tb.data(columns=[self.el['table hdr_type'],self.el['table hdr_file']])
        cli_files = showDumpFile(self.spsession, dump_type)
        self.step.genInfo("WebUI Table: %s. CLI Files: %s" % (ui_entries, cli_files))
        for entry in ui_entries:
            assert_equal(view_text, entry[0])
            assert_true(entry[1] in cli_files)
    
    def __verifyViewSwitch(self, view_text):
        self.ts.be.text(ui_name=view_text, section=self.el['section view_file']).click(1)
        active_view = self.ts.be.icon(attr=self.el['icon active_view'], section=self.el['section view_file'], ignore_hidden=True).text
        self.step.genInfo("Active view: %s" % active_view)
        assert_equal(view_text, active_view)

    def test_TechSupportUpdateView(self):
        self.ts = TechSupport()
        self.el = self.ts.be.el['gms_tech_support']
        menu = Menu()
        menu.open(self.ts.menu_nav[0],self.ts.menu_nav[1])
        self.step.genStep("Switch to 'Log' view and verify data")
        self.__verifyViewSwitch(self.el['text view_log'])
        self.__verifyFilesTable(self.el['text view_log'], 'log')
        
        dumps = {'showtech': {'text': self.el['text view_techsupport'], 'name': 'showtech_%s.txt' % genRandomChar('alphabet', 8)},
                 'snapshot': {'text': self.el['text view_snapshot'], 'name': 'snmpd'},
                 'sysdump': {'text': self.el['text view_debug'], 'name': 'sysdump'},
                 'tcpdump': {'text': self.el['text view_tcpdump'], 'name': 'bvi0_%s.pcap' % genRandomChar('alphabet', 8)},}
        
        for dump in list(dumps.keys()):
            self.step.genStep("Switch to '%s' view and verify data" % dumps[dump]['text'])
            self.__verifyViewSwitch(dumps[dump]['text'])
            self.__verifyFilesTable(dumps[dump]['text'], dump)
            self.step.genStep("Remove all files in this view and generate a dump file")
            self.ts.tb.delete(interval=1)
            generateDumpFile(self.spsession, dump, dumps[dump]['name'])
            self.step.genStep("Click 'Update' button, and verify")
            self.ts.be.button(ui_name=self.el['button update']).click(3)
            view_table = self.ts.tb.data(columns=[self.el['table hdr_type'],self.el['table hdr_file']])
            self.step.genInfo("View Table: %s" % view_table)
            assert_true(len(view_table) >= 1)
            assert_equal(view_table[-1][0], dumps[dump]['text'])
            assert_true([x for x in view_table if dumps[dump]['name'] in x[1]])
            self.step.genStep("Remove the generated file and verify it is removed")
            self.ts.tb.delete(interval=1)
            self.ts.be.button(ui_name=self.el['button update']).click(1)
            web_tb = self.ts.tb.data(columns=[self.el['table hdr_type'],self.el['table hdr_file']])
            cli_tb = showDumpFile(self.spsession, dump)
            self.step.genInfo("File lists after deletion. Web: %s. CLI: %s." % (web_tb, cli_tb))
            assert_equal(web_tb, [])
            if dump == 'snapshot':
                assert_equal(cli_tb, ['ifmgr'])
            else:
                assert_equal(cli_tb, [])
        
    def tearDown(self):
        try:
            self.spsession.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
