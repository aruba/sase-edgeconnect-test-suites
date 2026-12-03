import pytest
from api.common.gms_dependency import *
import session
import copy

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_support,
    pytest.mark.tech_support,
    pytest.mark.test_tech_support_select_appliance
]
class TestTechSupportSelectAppliance(unittest.TestCase):
    """
    Verify the view and data when selecting different appliances
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.sps = GmsTestGlobals.getTestbed().SPs()
        self.spsessions = [ApplianceSession(x) for x in self.sps]

    def test_TechSupportSelectAppliance(self):
        ts = TechSupport()
        el = ts.be.el['gms_tech_support']
        menu = Menu()
        menu.open(ts.menu_nav[0],ts.menu_nav[1])
        tree = DynaTree()
        self.step.genStep("Generate dump files for all appliance")
        dumpfiles = []
        for spsession in self.spsessions:
            filename = "showtech_%s.txt" % genRandomChar('alphabet', 8)
            dumpfiles.append(filename)
            removeDumpFile(spsession, 'showtech', '*')
            generateDumpFile(spsession, 'showtech', filename)
        self.step.genStep("Switch to show tech view")
        ts.be.text(ui_name=el['text view_techsupport'], section=el['section view_file']).click()
        expect_table = []
        for i, sp in enumerate(self.sps):
            ipname = "%s (%s)" % (sp["mgmt_addr"], sp["name"].upper())
            self.step.genStep("Select %s in tree and verify table data" % ipname)
            tree.select(ipname)
            expect_table.append([sp["name"].upper(), dumpfiles[i]])
            actual_table = ts.tb.data(columns=[el['table hdr_host'],el['table hdr_file']])
            self.step.genInfo("Expected: %s. Actual: %s." % (expect_table, actual_table))
            assert_true(assertRecordsEqual(expect_table, actual_table))
        all_table = copy.deepcopy(expect_table)
        for i, sp in enumerate(self.sps):
            ipname = "%s (%s)" % (sp["mgmt_addr"], sp["name"].upper())
            self.step.genStep("Disselect %s in tree and verify table data" % ipname)
            tree.disselect(ipname)
            expect_table.remove([sp["name"].upper(), dumpfiles[i]])
            actual_table = ts.tb.data(columns=[el['table hdr_host'],el['table hdr_file']])
            if expect_table:
                self.step.genInfo("Expected: %s. Actual: %s." % (expect_table, actual_table))
                assert_true(assertRecordsEqual(expect_table, actual_table))
            else:
                self.step.genInfo("Expected: %s. Actual: %s." % (all_table, actual_table))
                assert_true(assertRecordsEqual(all_table, actual_table))
    
    def tearDown(self):
        try:
            for spsession in self.spsessions:
                removeDumpFile(spsession, 'showtech', '*')
                spsession.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
