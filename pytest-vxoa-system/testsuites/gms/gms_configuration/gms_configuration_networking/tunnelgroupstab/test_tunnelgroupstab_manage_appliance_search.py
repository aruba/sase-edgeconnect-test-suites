import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelgroupstab,
    pytest.mark.test_tunnelgroupstab_manage_appliance_search
]
class TestTunnelGroupstabManageApplianceSearch(unittest.TestCase):
    """
    Verify tunnel group tab-->turn to manage appliance and tunnel group page search function
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.menu = Menu()   
        self.page = TunnelgroupsTab()
        self.report = TunnelgroupsTab(False)
        self.menu.open(self.page.menu_nav[0],self.page.menu_nav[1])
        
    def test_TunnelGroupstab_Manage_Appliance_Search(self):
        tree = DynaTree()
        tree.select(self.page.be.el['gms_tree']['link tree_root'])
        self.el_section = self.page.be.icon(attr=self.page.el['icon whole_page'],ignore_hidden = True).xpath

        self.page.be.link(ui_name=self.page.el['link def_manage_app'],section=self.el_section).click(1)

        self.search_column = self.report.el['table def_app_host']
        self.search_area = self.report.be.icon(attr=self.report.el['icon whole_manage'],ignore_hidden=True).xpath
        
        org_ent = self.report.tb.data()
        search_keys = list(set(map(list,list(zip(*self.report.tb.data(self.search_column))))[0]))
        search_keys.append(genRandomChar('alphabet', 12))
        search_keys.append('\ue007')
        for key in search_keys:
            self.step.genStep('Input key "%s" in "%s" field.' % (key, self.report.el['inputbox search']))
            self.report.be.inputbox(ui_name=self.report.el['inputbox search'],section =self.search_area).set(key)
            self.step.genStep('Verify entries containing this key will be displayed.')
            exp_ent = org_ent if key == '\ue007' else [x for x in org_ent if key in x]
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
