import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.accesslists,
    pytest.mark.TestAccessListsDependencyLabel
]
class TestAccessListsDependencyLabel(unittest.TestCase):
    """
    Verify the dependency label is displayed correctly
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def __setAndVerifyDepLabel(self, policy, dep_part):
        new_map = genRandomChar('alphabet', 8)
        policy.addMap(new_map)
        policy.be.button(ui_name=policy.ens['button add_rule']).click()
        policy.tb.set(value={policy.el['table hdr_match_criteria']: 'ACL %s' % self.acl_name})
        policy.be.button(ui_name=policy.ens['button apply']).click()
        policy.waitWaitingDialogInvisiable()
        self.acl.menu.select()
        self.acl.be.select(comment='Current ACL').set(self.acl_name)
        label = self.acl.el['text in_used'] % (dep_part, new_map)
        self.step.genStep('Verify the dependency label info "%s" is displayed' % label)
        time.sleep(2)
        assert_equal(label, self.acl.be.icon(attr=self.acl.el['icon in_used_info']).text.strip())
        policy.menu.select()
        policy.be.select(comment='Current Map').set(new_map)
        policy.delMap()
        policy.be.button(ui_name=policy.ens['button apply']).click()
        policy.waitWaitingDialogInvisiable()
    
    def test_AccessListsDependencyLabel(self):
        self.acl = Acl()
        
        self.step.genStep('Add a new ACL')
        self.acl_name = genRandomChar('alphabet', 8)
        self.acl.be.button(ui_name=self.acl.el['button def_add_acl']).click(1)
        self.acl.be.inputbox(ui_name=self.acl.el['inputbox acl_name'], ignore_hidden=True).set(self.acl_name)
        self.acl.be.button(ui_name=self.acl.el['button add']).click(2)
        self.acl.be.button(ui_name=self.acl.el['button def_add_entry']).click()
        self.acl.be.button(ui_name=self.acl.el['button def_apply']).click()
        self.acl.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify dependency label info "%s" is displayed' % self.acl.el['text not_in_used'])
        assert_equal(self.acl.el['text not_in_used'], self.acl.be.icon(attr=self.acl.el['icon in_used_info']).text.strip())
        
        dep_info = ['RouteMap', 'QosMap', 'OptMap']
        
        self.step.genStep('Configure Route Policy rule with the ACL set')
        self.__setAndVerifyDepLabel(Route(), dep_info[0])
        
        self.step.genStep('Configure QoS Policy rule with the ACL set')
        self.__setAndVerifyDepLabel(QoS(), dep_info[1])
        
        self.step.genStep('Configure Optimization Policy rule with the ACL set')
        self.__setAndVerifyDepLabel(Optimization(), dep_info[2])
        
        self.acl.menu.select()
        self.acl.be.select(comment='Current ACL').set(self.acl_name)
        time.sleep(2)
        self.step.genStep('Verify dependency label info "%s" is displayed' % self.acl.el['text not_in_used'])
        assert_equal(self.acl.el['text not_in_used'], self.acl.be.icon(attr=self.acl.el['icon in_used_info']).text.strip())
        
    def tearDown(self):
        try:
            self.acl.delAllACLs()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
