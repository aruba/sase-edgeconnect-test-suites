import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.accesslists,
    pytest.mark.test_access_lists_search
]
class TestAccessListsSearch(unittest.TestCase):
    """
    Verify the function of 'Search' works well.
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.acl = Acl()
        self.acl_name = genRandomChar("alphabet", 8)
        self.ips = genIpAddr(qty=2)
        
    def test_AccessListsSearch(self):
        self.step.genStep("Add a new acl")
        self.acl.be.button(ui_name=self.acl.el["button def_add_acl"]).click(1)
        self.acl.be.inputbox(ui_name=self.acl.el["inputbox acl_name"], ignore_hidden=True).set(self.acl_name)
        self.acl.be.button(ui_name=self.acl.el["button add"]).click(1)
        self.step.genStep("Add 2 acl rules")
        self.acl.be.button(ui_name=self.acl.el["button def_add_entry"]).click(1)
        self.acl.tb.set(value={self.acl.el['table hdr_match_criteria']:"Source IP/Subnet %s/32" % self.ips[0]})
        self.acl.be.button(ui_name=self.acl.el["button def_add_entry"]).click(1)
        self.acl.tb.set(value={self.acl.el['table hdr_match_criteria']:"Dest IP/Subnet %s/32" % self.ips[1]})
        table_orig = self.acl.tb.data()
        self.step.genStep("Search source ip")
        self.acl.be.inputbox(ui_name=self.acl.el["inputbox def_search"]).set(self.ips[0])
        table1 = self.acl.tb.data()
        assert_equal(len(table1), 1)
        assert_true(table1[0] in table_orig)
        self.step.genStep("Search dest ip")
        self.acl.be.inputbox(ui_name=self.acl.el["inputbox def_search"]).set(self.ips[1])
        table2 = self.acl.tb.data()
        assert_equal(len(table2), 1)
        assert_true(table2[0] in table_orig)
        self.step.genStep("Clear search field")
        self.acl.be.inputbox(ui_name=self.acl.el["inputbox def_search"]).set('\ue007')
        table3 = self.acl.tb.data()
        assert_true(assertRecordsEqual(table3, table_orig))
    
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
