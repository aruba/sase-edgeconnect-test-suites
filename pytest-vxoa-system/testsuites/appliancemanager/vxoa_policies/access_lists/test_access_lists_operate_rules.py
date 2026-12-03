import pytest
from api.common.apmgm_dependency import *
import re

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.accesslists,
    pytest.mark.TestAccessListsOperateRules
]
class TestAccessListsOperateRules(unittest.TestCase):
    """
    Verify user can add/delete/modify rules in ACL
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.acl = Acl()
    
    def __btnStatWithChange(self):
        self.step.genStep('Apply and Cancel buttons are enabled')
        assert_true(self.acl.be.button(ui_name=self.acl.el['button def_apply']).is_enabled())
        assert_true(self.acl.be.icon(attr=self.acl.el['icon cancel']).is_enabled())
        
    def __btnStatWithoutChange(self):
        self.step.genStep('Apply and Cancel buttons are disabled')
        assert_false(self.acl.be.button(ui_name=self.acl.el['button def_apply']).is_enabled())
        assert_false(self.acl.be.icon(attr=self.acl.el['icon cancel']).is_enabled())
        self.step.genStep('Message "%s" is displayed' % self.acl.el['text successful_msg'])
        assert_true(self.acl.be.text(ui_name=self.acl.el['text successful_msg']).is_displayed())
    
    def __setAndVerifyEditStat(self, pro, not_edit):
        self.acl.tb.set(value={self.acl.el['table hdr_match_criteria']:"Protocol %s" % pro})
        columns = [_f for _f in self.acl.tb.header if _f]
        for col in columns:
            assert_equal(col in not_edit, not self.acl.tb.select(column=col)['editable'])
        
    def test_AccessListsOperateRules(self):
        name = genRandomChar('alphabet', 8)
        self.step.genStep('Add a new ACL and click Apply')
        self.acl.be.button(ui_name=self.acl.el['button def_add_acl']).click(1)
        self.acl.be.inputbox(ui_name=self.acl.el['inputbox acl_name'], ignore_hidden=True).set(name)
        self.acl.be.button(ui_name=self.acl.el['button add']).click(1)
        self.acl.be.button(ui_name=self.acl.el['button def_apply']).click()
        self.acl.waitWaitingDialogInvisiable()
        self.acl.be.button(ui_name=self.acl.el['button def_add_entry']).click()
        
        self.step.genStep('Add one rule in the ACL')
        orig_rules = self.acl.tb.data([''], False)
        self.acl.be.button(ui_name=self.acl.el['button def_add_entry']).click()
        self.__btnStatWithChange()
        
        self.step.genStep('Click Apply')
        self.acl.be.button(ui_name=self.acl.el['button def_apply']).click()
        self.acl.waitWaitingDialogInvisiable()
        self.__btnStatWithoutChange()
        
        self.step.genStep('The rule is added successfully. And the entry is displayed in the table.')
        added_rules = self.acl.tb.data([''], False)
        assert_equal(len(added_rules)-len(orig_rules), 1)
        self.step.genInfo('Rules: %s, Rest data: %s' % (added_rules, self.acl.parseACLRest()[name]))
        assert_true(assertRecordsEqual(added_rules, self.acl.parseACLRest()[name]))
        
        self.step.genStep('Generate some values to update the rule')
        priority = str(random.randint(1,65534))
        protocol = "tcp"
        src = "%s.%s.0.0/%s" % (random.randint(1,126), random.randint(1,255), '16')
        dst = "%s.0.0.0/%s" % (random.randint(1,126), '8')
        dscp = "32"
        vlan = "any.%s" % random.randint(1,4094)
        m_criteria = "Interface %s, Protocol %s, DSCP %s, Source IP/Subnet %s, Dest IP/Subnet %s" % (vlan, protocol, dscp, src, dst)
        sorted_m_criteria = ', '.join(sorted(re.compile(',\s+').split(m_criteria)))
        permit = random.choice(self.acl.getColumnSelectOptions(self.acl.el['table hdr_permit']))
        values = [priority, sorted_m_criteria, permit]
        
        self.step.genInfo("Set values: %s" % values)
        
        self.step.genStep("Modify the rule's Priority, Protocol, Source IP/Subnet, Dest IP/Subnet, DSCP, VLAN, and Permit field.")
        update_cols = [self.acl.el['table hdr_prio'], self.acl.el['table hdr_match_criteria'], self.acl.el['table hdr_permit']]
        self.acl.tb.set(value=dict(list(zip(update_cols, values))))
        self.__btnStatWithChange()
        
        self.step.genStep('Click Apply')
        self.acl.be.button(ui_name=self.acl.el['button def_apply']).click()
        self.acl.waitWaitingDialogInvisiable()
        self.__btnStatWithoutChange()
        
        self.step.genStep('The entry is modified successfully and the modified entry is displayed in table.')
        updated_rules = self.acl.tb.data(update_cols)
        for rule in updated_rules:
            rule[1] = ', '.join(sorted(re.compile(',\s+').split(rule[1])))
        assert_true(values in updated_rules)
        current_rules = self.acl.tb.data([''], False)
        self.step.genInfo('Rules: %s, Rest data: %s' % (current_rules, self.acl.parseACLRest()[name]))
        assert_true(assertRecordsEqual(current_rules, self.acl.parseACLRest()[name]))
        
        self.step.genStep('Delete the rule')
        self.acl.be.icon(attr=self.acl.be.el['common_element']['icon delete_icon'], section=priority).click()
        self.__btnStatWithChange()
        
        self.step.genStep('Click Apply')
        self.acl.be.button(ui_name=self.acl.el['button def_apply']).click(1)
        self.acl.waitWaitingDialogInvisiable()
        self.__btnStatWithoutChange()
        
        self.step.genStep("The entry is deleted. The ACL is remained there.")
        assert_equal(self.acl.tb.data([''], False), orig_rules)
        assert_true(name in self.acl.be.select(comment="Access Lists").options)
        assert_true(name in list(self.acl.parseACLRest().keys()))
        
    def tearDown(self):
        try:
            self.acl.delAllACLs()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
