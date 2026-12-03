import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.accesslists,
    pytest.mark.test_access_lists_rename_used_acl
]
class TestAccessListsRenameUsedAcl(unittest.TestCase):
    """
    Verify user can not rename an ACL used by policy
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.acl = Acl()
        self.acl_name = genRandomChar("alphabet", 8)
    
    def __addACL(self):
        self.step.genStep("Add a new acl")
        self.acl.be.button(ui_name=self.acl.el["button def_add_acl"]).click(1)
        self.acl.be.inputbox(ui_name=self.acl.el["inputbox acl_name"], ignore_hidden=True).set(self.acl_name)
        self.acl.be.button(ui_name=self.acl.el["button add"]).click(1)
        self.acl.be.button(ui_name=self.acl.el["button def_add_entry"]).click()
        self.acl.be.button(ui_name=self.acl.el["button def_apply"]).click(0.5)
        self.acl.waitWaitingDialogInvisiable()
        assert_true(self.acl.be.text(ui_name=self.acl.el["text successful_msg"]).is_displayed())
    
    def __setACL(self, policy):
        policy.be.button(ui_name=policy.el["button def_add_entry"]).click(1)
        policy.tb.set(value={policy.el['table hdr_match_criteria']: 'ACL %s' % self.acl_name})
        policy.be.button(ui_name=policy.el["button def_apply"]).click()
        policy.waitWaitingDialogInvisiable()
        assert_true(policy.be.text(ui_name=policy.el["text successful_msg"]).is_displayed())
    
    def __verifyRename(self):
        self.step.genStep("Verify user can not rename an ACL used by policy")
        self.acl.menu.select()
        self.acl.waitWaitingDialogInvisiable()
        self.acl.be.select(comment="ACL Name").set(self.acl_name)
        self.acl.be.button(ui_name=self.acl.el["button def_rename_acl"]).click(3)
        msg = Sel().alert("text")
        Sel().alert("ok")
        assert_equal(msg, self.acl.el["text rename_depend"])
    
    def __removeACL(self):
        if self.acl_name in self.acl.be.select(comment="ACL Name").options:
            self.step.genStep("Remove the ACL")
            self.acl.be.select(comment="ACL Name").set(self.acl_name)
            self.acl.be.button(ui_name=self.acl.el["button def_del_acl"]).click(1)
            self.acl.be.button(ui_name=self.acl.el["button del"], section=self.acl.be.icon(attr=self.acl.el["icon del_dialog"], ignore_hidden=True).loc).click(1)
            self.acl.be.button(ui_name=self.acl.el["button def_apply"]).click()
            self.acl.waitWaitingDialogInvisiable()
            assert_true(self.acl.be.text(ui_name=self.acl.el["text successful_msg"]).is_displayed())
    
    def test_AccessListsRenameUsedAcl(self):
        self.__addACL()
        self.step.genStep("Add a route policy with the new acl")
        self.__setACL(Route())
        self.__verifyRename()
        self.__removeACL()
        self.__addACL()
        self.step.genStep("Add a QoS policy with the new acl")
        self.__setACL(QoS())
        self.__verifyRename()
        self.__removeACL()
        self.__addACL()
        self.step.genStep("Add a Optimization policy with the new acl")
        self.__setACL(Optimization())
        self.__verifyRename()
        
    def tearDown(self):
        try:
            self.acl.menu.select()
            self.acl.waitWaitingDialogInvisiable()
            self.__removeACL()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
