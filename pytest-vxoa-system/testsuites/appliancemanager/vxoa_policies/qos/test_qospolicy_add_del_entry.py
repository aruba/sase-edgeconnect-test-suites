import pytest
from api.common.apmgm_dependency import *
import random

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.qospolicy,
    pytest.mark.test_qospolicy_add_del_entry
]
class TestQosPolicyAddDelEntry(unittest.TestCase):
    """
    Verify that user is able to add an entry in 'Configuration Qos Policy' by selecting the Traffic class from the drop down list, and user is able to select and remove the entry from the table.
    author:wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.qos = QoS()
        self.map_name = genRandomChar("alphabet", 8)
        self.qos.addMap(self.map_name)
        
    def test_qosPolicyAddDelEntry(self):
        self.step.genStep("add a new entry and select a Traffic class from the drop down list.")
        self.qos.be.button(ui_name=self.qos.ens['button add_rule']).click()
        self.qos.be.button(ui_name=self.qos.ens['button apply']).click(2)
        self.qos.be.wait(10).until(self.qos.be.ec.invisibility_of_element_located(self.qos.be.icon(attr=self.qos.ens['icon wait_dialog'],comment='Waiting Dialog').xpath))
        assert_true(self.qos.be.text(ui_name=self.qos.ens['text apply_success_msg']).is_displayed())
        
        self.step.genStep("Verify that the new entry is added.")
        Sel().refresh()
        self.qos.be.select(comment='Map List').set(self.map_name)
        table_entries = self.qos.tb.data(columns=self.qos.el['table hdr_prio'])
        assert_true(["10"] in table_entries)
        
        self.step.genStep("Change the value of new entry.")
        new_entry = self.qos.tb.set(row=1,value={self.qos.el['table hdr_prio']:str(random.randint(1, 9999)), self.qos.el['table hdr_tc']:''})
        self.step.genInfo("The new entry value is set: %s" % new_entry)
        self.qos.be.button(ui_name=self.qos.ens['button apply']).click(2)
        self.qos.be.wait(10).until(self.qos.be.ec.invisibility_of_element_located(self.qos.be.icon(attr=self.qos.ens['icon wait_dialog'],comment='Waiting Dialog').xpath))
        assert_true(self.qos.be.text(ui_name=self.qos.ens['text apply_success_msg']).is_displayed())
        
        self.step.genStep("Verify that the new entry is changed.")
        Sel().refresh()
        self.qos.be.select(comment='Map List').set(self.map_name)
        expected_entry = [new_entry[self.qos.el['table hdr_prio']],new_entry[self.qos.el['table hdr_tc']]]
        table_entries = self.qos.tb.data(columns=[self.qos.el['table hdr_prio'],self.qos.el['table hdr_tc']])
        self.step.genInfo("Expected entry '%s' is in the table. Table Data: %s" % (expected_entry, table_entries))
        assert_true(expected_entry in table_entries)
        
        self.step.genStep("Remove the new entry.")
        self.qos.tb.delete(row=new_entry[self.qos.el['table hdr_prio']])
        self.qos.be.button(ui_name=self.qos.ens['button apply']).click(2)
        self.qos.be.wait(10).until(self.qos.be.ec.invisibility_of_element_located(self.qos.be.icon(attr=self.qos.ens['icon wait_dialog'],comment='Waiting Dialog').xpath))
        assert_true(self.qos.be.text(ui_name=self.qos.ens['text apply_success_msg']).is_displayed())
        
        self.step.genStep("Verify that the new entry is deleted.")
        Sel().refresh()
        self.qos.be.select(comment='Map List').set(self.map_name)
        table_entries = self.qos.tb.data(columns=self.qos.el['table hdr_prio'])
        assert_true([new_entry[self.qos.el['table hdr_prio']]] not in table_entries)
        
    def tearDown(self):
        try:
            self.qos.be.select(comment='Map List').set(self.map_name)
            self.qos.delMap()
            self.qos.be.button(ui_name=self.qos.ens['button apply']).click(2)
            self.qos.be.wait(10).until(self.qos.be.ec.invisibility_of_element_located(self.qos.be.icon(attr=self.qos.ens['icon wait_dialog'],comment='Waiting Dialog').xpath))
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit() 
