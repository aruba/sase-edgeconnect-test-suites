import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.saasoptimizationtab,
    pytest.mark.test_saasoptimizationtab_search
]

class TestSaasoptimizationtabSearch(unittest.TestCase):
    """
    Verify the function of button 'Search' in saas-optimization tab.
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.search_area = None
        self.report = SaasoptimizationTab()
        self.search_column = self.report.el['table application_name']
        tree = DynaTree()
        tree.select(self.report.be.el['gms_tree']['link tree_root'])
        self.menu = Menu()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])

    def before(self):
        self.spa = ApplianceSession(ApMgmGlobals.getAppliance())
        self.spa.execute("saas enable")
        self.spb =ApplianceSession(ApMgmGlobals().getOtherAppliance())
        self.spb.execute("saas enable")
        time.sleep(10)
        self.report.be.button(ui_name=self.report.el['button def_select_an_action']).click()
        self.report.be.link(ui_name=self.report.el['link refresh_from_app']).click()
        self.report.waitProgressBarInvisiable()
        
    def test_saasoptimizationtab_search(self):
        self.before()
        orig_table = self.report.tb.data()
        columns = list(map(list, list(zip(*orig_table))))[self.report.tb.header.index(self.search_column)]
        self.step.genInfo(columns)
        search_keys = [random.choice([x for x in columns if x])]
        search_keys.extend([genRandomChar('alphabet', 10),'\ue007'])
        for key in search_keys:
            self.step.genStep('Input key "%s".' % key)
            self.report.be.inputbox(ui_name=self.report.el['inputbox search'], section=self.search_area, ignore_hidden=True).set(key)
            self.step.genStep('Verify entries can be filterd correctly.')
            exp_table = orig_table if key == '\ue007' else [x for x in orig_table if any(isinstance(y, str) and key in y for y in x)]
            cur_table = self.report.tb.data()
            self.step.genInfo('Cur data: %s, exp data: %s.' % (cur_table, exp_table))
            assert_true(assertRecordsEqual(cur_table, exp_table))

    def tearDown(self):
        try:
            self.spa.execute("saas disable")
            self.spa.close()
            self.spb.execute("saas disable")
            self.spb.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
    

