import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.support,
    pytest.mark.debugfiles,
    pytest.mark.test_support_debug_view_data
]
class TestDebugFilesViewData(unittest.TestCase):
    """
    sel-628: Verify user can switch file type view for the table
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        removeDumpFile(spsession, 'log', '*.gz')
        removeDumpFile(spsession, 'log', 'node[1-9]*')
        spsession.close()
    
    def test_DebugFilesViewData(self):
        self.page = SupportDebug()
        self.step.genStep('Get debug files from rest api')
        files_rest = self.page.parseRest(applianceGet(RestURL.DEBUG_FILES))
        self.step.genInfo("Rest data: %s" % files_rest)
        for key,val in self.page.be.dict_filter(self.page.el,['button def_view_']).items():
            self.step.genStep("Switch file type view to %s" % val)
            self.page.be.button(ui_name=val).click()
            self.step.genStep("Select Show 'All' option")
            self.page.be.select(ui_name=self.page.el['select show']).set(self.page.el['text option_all'])
            self.step.genStep("Verify %s view is active" % val)
            button_attr = self.page.be.button(ui_name=val).attr_class
            assert_true(self.page.be.el['common_element']['icon active_status'] in button_attr)
            self.step.genStep("Verify the table data is correct")
            act_table = self.page.tb.data(columns=[self.page.el['table file_type'],self.page.el['table file_name']])
            if val == self.page.el['button def_view_all']:
                exp_table = files_rest
            else:
                exp_table = [x for x in files_rest if val==x[0]]
            self.step.genInfo("Actual: %s. Expected: %s." % (act_table, exp_table))
            assert_true(assertRecordsEqual(act_table, exp_table))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
