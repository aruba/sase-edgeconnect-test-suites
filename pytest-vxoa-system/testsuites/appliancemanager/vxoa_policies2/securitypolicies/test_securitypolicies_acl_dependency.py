import pytest
from api.common.apmgm_dependency import *
import random

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.securitypolicies,
    pytest.mark.test_securitypolicies_acl_dependency
]
class TestSecuritypoliciesAclDependency(unittest.TestCase):
    """
    VXOA-45442: [VXOA-Configuration-Security Policies] Verify the security policies are removed after the ACLs are deleted
    author: jlin
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        self.step.genStep("Add a ACL.")
        self.acl_name = genRandomChar("alphabet", 8)
        self.spsession.execute('no access-list %s 10' % self.acl_name)
        self.spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)
        time.sleep(30)
        self.page = ConfSecurityPolicies()
        self.common_el = self.page.be.el['common_element']

    def test_securitypolicies_acl_dependency(self):
        self.step.genStep("Delete all security policies.")
        self.page.be.button(ui_name=self.page.el["button def_table_view"]).click()
        self.page.tb.delete()
        self.grid_sec = self.page.be.icon(attr=self.page.el['icon grid_view_container']).xpath
        self.page.be.button(ui_name=self.page.el["button def_apply"], section=self.grid_sec).click(2)

        self.step.genStep("Verify the table data is empty.")
        assert_true(len(self.page.tb.data()) == 0)

        self.step.genStep("Add two security polices which use the new ACL")
        self.page.be.button(ui_name=self.page.el["button def_add_rule"]).click()
        self.page.tb.set(row=1, value={self.page.el['table def_match_criteria']: "ACL %s" % self.acl_name})
        self.grid_sec = self.page.be.icon(attr=self.page.el['icon grid_view_container']).xpath
        self.page.be.button(ui_name=self.page.el["button def_apply"], section=self.grid_sec).click(2)

        self.step.genStep("Verify the table data is not empty.")
        assert_true(len(self.page.tb.data()) == 2)

        self.step.genStep("Delete the ACL.")
        self.acl = Acl()
        self.acl.delAllACLs()

        self.page = ConfSecurityPolicies()
        self.page.be.button(ui_name=self.page.el["button def_table_view"]).click()
        assert_true(len(self.page.tb.data()) == 1)

    def tearDown(self):
        try:
            self.step.genStep("Delete the ACL")
            response = self.spsession.execute("show access-list")
            acl = re.findall(r'ACL (.*) configuration', response)
            list(map(lambda x: self.spsession.execute("no access-list %s" % x), acl))
            self.spsession.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
