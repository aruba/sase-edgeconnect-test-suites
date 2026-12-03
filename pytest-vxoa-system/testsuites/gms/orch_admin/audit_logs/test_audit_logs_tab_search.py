import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.auditlogs,
    pytest.mark.test_auditlogs_tab_search
]

class TestAuditlogstabSearch(unittest.TestCase):
    """
    Verify the function of button 'Search' in Audit logs tab.
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.report = AuditlogsTab()
        self.search_column = self.report.el['table action']
        self.menu = Menu()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
    
    def test_AuditlogstabSearch(self):
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_rec_count']).set(20)
        time.sleep(5)
        self.report.be.button(ui_name=self.report.el['button def_pause']).click(2)
        
        org_ent = self.report.tb.data()
        next_search = []
        
        search_keys = list(set(map(list,list(zip(*self.report.tb.data(self.search_column))))[0]))
       
        self.step.genStep('Input key "%s" in "%s" field.' % (search_keys[0], self.report.el['inputbox search']))
        self.report.be.inputbox(ui_name=self.report.el['inputbox search']).set(search_keys[0])
        self.step.genStep('Verify entries containing this key will be displayed.')
        exp_data = self.report.tb.data(columns = self.report.el['table action'])
        for data in exp_data:
            assert_true(assertRecordsEqual(data,[search_keys[0]]))
          
        next_search.append(genRandomChar('alphabet', 12))
        self.step.genStep('Input search_key "%s" in "%s" field.' % (next_search, self.report.el['inputbox search']))
        self.report.be.inputbox(ui_name=self.report.el['inputbox search']).set(next_search)
        self.step.genStep('Verify entries containing this key will be displayed.')
        exp_ent = [x for x in org_ent if next_search in x]
        cur_ent = self.report.tb.data()
        self.step.genInfo('Cur data: %s, exp data: %s.' % (cur_ent, exp_ent))
        assert_true(assertRecordsEqual(cur_ent, exp_ent))

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
