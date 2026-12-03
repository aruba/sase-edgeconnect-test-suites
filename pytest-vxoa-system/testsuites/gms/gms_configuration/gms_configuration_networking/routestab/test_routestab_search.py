import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.routestab,
    pytest.mark.test_routestab_search
]
class TestRoutesTabSearch(unittest.TestCase):
    """
    sel-1339:Verify the function of "Search" fields works well
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.report = RoutesTab()
        self.tree = DynaTree()
        self.menu = Menu()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        sp = ApMgmGlobals.getAppliance()
        self.tree.select("%s (%s)" % (sp['mgmt_addr'], sp['name'].upper()))
        self.report.waitWaitingDialogInvisiable()
        
    def test_RoutesTabSearch(self):
        self.step.genStep("Add two routes in Management table.")
        for i in range(2):
            self.report.be.button(ui_name=self.report.el['button def_add'], section=self.report.el['text mgmt']).click()
            self.report.tb_mgmt.set(value={self.report.el['table mgmt_subnet']:"%s/32" % genIpAddr()[0], 
                                    self.report.el['table mgmt_nexthop_ip']:genIpAddr()[0]})
        self.step.genStep("Add two routes in LAN table.")
        wan_data = self.report.tb_wan.data()[0]
        for i in range(2):
            self.report.be.button(ui_name=self.report.el['button def_add'], section=self.report.el['text lan']).click()
            self.report.tb_lan.set(value={self.report.el['table lan_subnet']:"%s/32" % genIpAddr()[0], 
            self.report.el['table lan_nexthop_ip']:wan_data[0], self.report.el['table lan_interface']:wan_data[1]})
        
        self.__searchAndVerify(self.report.tb_mgmt, self.report.el['table mgmt_subnet'], self.report.el['text mgmt'])
        self.__searchAndVerify(self.report.tb_wan, self.report.el['table wan_nexthop_ip'], self.report.el['text wan'])
        self.__searchAndVerify(self.report.tb_lan, self.report.el['table lan_subnet'], self.report.el['text lan'])
    
    def __searchAndVerify(self, tb, search_column, search_area):
        self.step.genStep("Test Search function for '%s' table." % search_area)
        org_ent = tb.data()
        search_keys = list(set(map(list,list(zip(*tb.data(search_column))))[0]))
        search_keys.append(genRandomChar('alphabet', 12))
        search_keys.append('\ue007')
        for key in search_keys:
            self.step.genStep('Input key "%s" in "%s" field.' % (key, self.report.el['inputbox search']))
            self.report.be.inputbox(ui_name=self.report.el['inputbox search'],section =search_area).set(key)
            self.step.genStep('Verify entries containing this key will be displayed.')
            exp_ent = org_ent if key == '\ue007' else [x for x in org_ent if key in x]
            cur_ent = tb.data()
            self.step.genInfo('Cur data: %s, exp data: %s.' % (cur_ent, exp_ent))
            assert_true(assertRecordsEqual(cur_ent, exp_ent))
    
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
            
