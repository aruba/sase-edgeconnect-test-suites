import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsaasoptmization,
    pytest.mark.test_template_groups_saasopt_validation_search
]
class TestTemplateGroupssaasoptValidationsearch(unittest.TestCase):
    """
    Verify inputbox search can search right information
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login()) 
        
    def test_TemplateGroupsaasoptvalidationsearch(self):
        self.tg = TemplateGroups()
        Menu().open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        tg = self.tg
        self.els = els = dict(list(tg.be.el["gms_templates"].items()) + list(tg.be.el["gms_templates_saasoptimation"].items()))
        self.tgname = genRandomChar('alphabet', 8)
        
        self.step.genStep("Create a new template group and switch to template %s" % els["link tn_saas_optimization"])
        tg.addTempGroup(self.tgname)
        tg.switchTemplate(els["link tn_saas_optimization"])
        
        self.step.genStep("check the search can work well")
        self.search_columns = self.els['table hdr_appname']
        
        orig_table = self.tg.tb.data()
        columns = list(map(list, list(zip(*orig_table))))[self.tg.tb.header.index(self.search_columns)]
        self.step.genInfo(columns)
        search_keys = [random.choice([x for x in columns if x])]
        search_keys.extend([genRandomChar('alphabet', 10),'\ue007'])
        for key in search_keys:
            self.step.genStep('Input key "%s".' % key)
            self.tg.be.inputbox(ui_name=self.els['inputbox def_search'], section=self.tg.tb.table, ignore_hidden=True).set(key)
            self.step.genStep('Verify entries can be filterd correctly.')
            exp_table = orig_table if key == '\ue007' else [x for x in orig_table if any(isinstance(y, str) and key in y for y in x)]
            cur_table = self.tg.tb.data()
            self.step.genInfo('Cur data: %s, exp data: %s.' % (cur_table, exp_table))
            assert_true(assertRecordsEqual(cur_table, exp_table))
                
    def tearDown(self):
        try:
            self.step.genStep("Delete the new template group")
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
