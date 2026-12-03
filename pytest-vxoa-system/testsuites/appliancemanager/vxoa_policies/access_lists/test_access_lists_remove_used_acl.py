import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.accesslists,
    pytest.mark.test_access_lists_remove_used_acl
]
class TestAccessListsRemoveUsedAcl(unittest.TestCase):
    """
    Verify user can delete the ACL used by policy
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.acl = Acl()
        self.acl_name = genRandomChar("alphabet", 8)
    
    def __addACL(self):
        self.step.genStep("Add a new acl")
        self.acl.menu.select()
        self.acl.waitWaitingDialogInvisiable()
        self.acl.be.button(ui_name=self.acl.el["button def_add_acl"]).click(1)
        self.acl.be.inputbox(ui_name=self.acl.el["inputbox acl_name"], ignore_hidden=True).set(self.acl_name)
        self.acl.be.button(ui_name=self.acl.el["button add"]).click(1)
        self.acl.be.button(ui_name=self.acl.el["button def_add_entry"]).click()
        self.acl.be.button(ui_name=self.acl.el["button def_apply"]).click(1)
        self.acl.waitWaitingDialogInvisiable()
        assert_true(self.acl.be.text(ui_name=self.acl.el["text successful_msg"]).is_displayed())
    
    def __setAndVerifyACL(self, policy, nat=False):
        if nat:
            policy.be.icon(attr=policy.el['icon adv_btn'], section=policy.be.icon(attr=policy.el['icon ctn_sec']).xpath).click(1)
        policy.be.button(ui_name=policy.el["button def_add_entry"]).click(1)
        policy.tb.set(value={policy.el['table hdr_match_criteria']: 'ACL %s' % self.acl_name})
        policy.be.button(ui_name=policy.el["button def_apply"]).click(1)
        policy.waitWaitingDialogInvisiable()
        assert_true(policy.be.text(ui_name=policy.el["text successful_msg"]).is_displayed())
        self.__removeACL()
        self.step.genStep("Verify the policy with acl is removed")
        policy.menu.select()
        policy.waitWaitingDialogInvisiable()
        if nat:
            policy.be.icon(attr=policy.el['icon adv_btn'], section=policy.be.icon(attr=policy.el['icon ctn_sec']).xpath).click(1)
        policy_data = policy.tb.data()
        policy_acl = list(map(list, list(zip(*policy_data))))[1]
        assert_false(self.acl_name in policy_acl)
    
    def __removeACL(self):
        self.acl.menu.select()
        self.acl.waitWaitingDialogInvisiable()
        assert_true(self.acl_name in self.acl.be.select(comment="ACL Name").options)
        self.step.genStep("Remove the ACL")
        self.acl.be.select(comment="ACL Name").set(self.acl_name)
        self.acl.be.button(ui_name=self.acl.el["button def_del_acl"]).click(1)
        self.acl.be.button(ui_name=self.acl.el["button del"], section=self.acl.be.icon(attr=self.acl.el["icon del_dialog"], ignore_hidden=True).loc).click(1)
        self.acl.be.button(ui_name=self.acl.el["button def_apply"]).click(1)
        self.acl.waitWaitingDialogInvisiable()
        assert_true(self.acl.be.text(ui_name=self.acl.el["text successful_msg"]).is_displayed())
        assert_false(self.acl_name in self.acl.be.select(comment="ACL Name").options)
    
    def test_AccessListsRemoveUsedAcl(self):
        self.__addACL()
        self.step.genStep("Add a route policy with the new acl")
        self.__setAndVerifyACL(Route())
        
        self.__addACL()
        self.step.genStep("Add a QoS policy with the new acl")
        self.__setAndVerifyACL(QoS())
        
        self.__addACL()
        self.step.genStep("Add a Optimization policy with the new acl")
        self.__setAndVerifyACL(Optimization())
        
        self.__addACL()
        self.step.genStep("Add a NAT policy with the new acl")
        nat = Nat()
        self.__setAndVerifyACL(nat, True)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
