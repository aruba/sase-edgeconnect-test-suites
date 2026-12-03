import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.interfacetab,
    pytest.mark.test_interfacetab_edit_search
]
class TestInterfaceTabEditSearch(ReportEditSearchTemp, unittest.TestCase):
    """
    Verify "Search" field can filter correctly for clicking edit.
    author: zzhou
    """
    def init(self):
        self.report = InterfaceTab()
        self.report.vel=self.report.be.el['vxoa_conf_interfaces']
        self.search_column = self.report.el['table name']
        
    def after(self):
        self.section = self.report.be.icon(attr=self.report.vel['icon dynamic'], attr_partial=False).xpath
        self.report.dtb = self.report.tb(table=self.section)

        org_ent = self.report.dtb.data()
        search_keys = list(set(map(list,list(zip(*self.report.dtb.data(self.search_column))))[0]))
        search_keys.append(genRandomChar('alphabet', 12))
        search_keys.append('\ue007')
        for key in search_keys:
            self.step.genStep('Input key "%s" in "%s" field.' % (key, self.report.vel['inputbox def_search']))
            self.report.be.inputbox(ui_name=self.report.vel['inputbox def_search'],ignore_hidden=True,section =self.section).set(key)
            self.step.genStep('Verify entries containing this key will be displayed.')
            exp_ent = org_ent if key == '\ue007' else [x for x in org_ent if any(isinstance(y, str) and key in y for y in x)]
            cur_ent = self.report.dtb.data()
            self.step.genInfo('Cur data: %s, exp data: %s.' % (cur_ent, exp_ent))
            assert_true(assertRecordsEqual(cur_ent, exp_ent))  
    
    def test_infterfacetabEditSearch(self):
        self.reportEditSearchTemp()
