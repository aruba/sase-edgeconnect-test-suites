import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.qospolicy,
    pytest.mark.TestQosPolicyOprMap
]
class TestQosPolicyOprMap(unittest.TestCase):
    """
    Verify new map can be added, renamed, activated, and deleted.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.qos = QoS()
        self.qosel = dict(list(self.qos.el.items())+list(self.qos.ens.items()))
    
    def __verifyBtnStat(self, status):
        self.step.genStep("Verify the buttons Apply and Cancel status: %s." % status)
        for i, btn in enumerate([self.qos.be.button(ui_name=self.qosel['button apply']), self.qos.be.icon(attr=self.qosel['icon cancel'])]):
            if status[i]:
                self.qos.be.wait(5).until(self.qos.be.ec.element_to_be_clickable(btn.xpath))
            else:
                self.qos.be.wait(5).until_not(self.qos.be.ec.element_to_be_clickable(btn.xpath))
            assert_equal(btn.is_enabled(), status[i])
    
    def __applyAndVerifyMsg(self):
        self.__verifyBtnStat([True, True])
        self.step.genStep('Click Apply button.')
        self.qos.be.button(ui_name=self.qosel['button apply']).click()
        self.qos.waitWaitingDialogInvisiable()
        self.step.genStep('Verify message "%s" is displayed.' % self.qosel['text apply_success_msg'])
        msg_bar = self.qos.be.icon(attr=self.qos.be.el['common_element']['icon global_msg'], comment="Global Message")
        self.qos.be.wait(10).until(self.qos.be.ec.visibility_of_element_located(msg_bar.xpath))
        assert_equal(msg_bar.text, self.qosel['text apply_success_msg'])
        self.__verifyBtnStat([False, False])
        
    def test_qosPolicyOprMap(self):
        self.step.genStep('Click "Add Map" button.')
        name = genRandomChar('alphabet', 8)
        self.qos.addMap(name)
        
        self.step.genStep('Verify the new map is added and has default rule(s).')
        assert_true(name in self.qos.be.select(ui_name=self.qosel['select select_map']).options)
        self.qos.be.select(ui_name=self.qosel['select select_map']).set(name)
        self.step.genStep('ui:%s re:%s' % (self.qos.tb.data([''], False), self.qos.parseInitQoSRulesRest()))
        assert_true(assertRecordsEqual(self.qos.tb.data([''], False), self.qos.parseInitQoSRulesRest()))
        
        self.__applyAndVerifyMsg()
        
        self.step.genStep('Verify the map has been added by REST URL.')
        assert_true(assertRecordsEqual(self.qos.tb.data([''], False), self.qos.parseQoSRest()[name]))
        
        self.step.genStep('Click checkbox "Active Map".')
        self.qos.be.checkbox(ui_name=self.qosel['checkbox active_map']).set(True)
        
        self.step.genStep('Verify "Current Active Map:" is updated.')
        assert_equal(self.qos.be.icon(attr=self.qosel['icon active_map']).text, name)
        
        self.__applyAndVerifyMsg()
        
        self.step.genStep('Verify the map become the active one by REST URL.')
        assert_equal(name, self.qos.parseQoSRest()['Active Map'])
        
        self.step.genStep('Rename the new map by clicking "Rename Map" button.')
        new_name = genRandomChar('alphabet', 7)
        self.qos.renameMap(new_name)
        
        self.step.genStep('Verify the map with new name is displayed, old name is removed. "Current Active Map:" is updated.')
        assert_true(new_name in self.qos.be.select(ui_name=self.qosel['select select_map']).options)
        assert_true(name not in self.qos.be.select(ui_name=self.qosel['select select_map']).options)
        assert_equal(self.qos.be.icon(attr=self.qosel['icon active_map']).text, new_name)
        
        self.__applyAndVerifyMsg()
        
        self.step.genStep('Verify the map is renamed by Rest URL.')
        rest_data = self.qos.parseQoSRest()
        assert_true(new_name in list(rest_data.keys()))
        assert_true(name not in list(rest_data.keys()))
        assert_equal(self.qos.parseQoSRest()['Active Map'], new_name)
        
        self.step.genStep('Click "Delete Map" to delete the active map.')
        self.qos.delMap()
        
        self.step.genStep('Verify msg "Warning: No active map selected now." is displayed.')
        msg_bar = self.qos.be.icon(attr=self.qos.be.el['common_element']['icon global_msg'], comment="Global Message")
        self.qos.be.wait(10).until(self.qos.be.ec.visibility_of_element_located(msg_bar.xpath))
        assert_equal(msg_bar.text, self.qosel['text no_acive_map_selected'])
        
        self.step.genStep('Click Apply button.')
        self.qos.be.button(ui_name=self.qosel['button apply']).click()
        self.qos.waitWaitingDialogInvisiable()
        self.step.genStep('Verify msg "%s" is displayed.' % self.qosel['text active_map_first'])
        self.qos.be.wait(10).until(self.qos.be.ec.visibility_of_element_located(msg_bar.xpath))
        assert_equal(msg_bar.text, self.qosel['text active_map_first'])
        
        self.step.genStep('Verify the active map is not deleted.')
        assert_equal(self.qos.parseQoSRest()['Active Map'], new_name)
        
        self.step.genStep('Click Cancel button to restore the change.')
        self.qos.be.icon(attr=self.qosel['icon cancel']).click(2)
        
        self.step.genStep('Change the active map to default map "map1".')
        self.qos.be.select(ui_name=self.qosel['select select_map']).set(self.qosel['text def_map_name'])
        self.qos.be.checkbox(ui_name=self.qosel['checkbox active_map']).set(True)
        
        self.step.genStep('Verify "Current Active Map:" is updated.')
        assert_equal(self.qos.be.icon(attr=self.qosel['icon active_map']).text, self.qosel['text def_map_name'])
        
        self.step.genStep('Click "Delete Map" button to delete the map created in step #1.')
        self.qos.be.select(ui_name=self.qosel['select select_map']).set(new_name)
        self.qos.delMap()
        
        self.__applyAndVerifyMsg()
        
        self.step.genStep('Verify the active map is changed and the new map is removed via Rest URL.')
        rest_data = self.qos.parseQoSRest()
        assert_equal(self.qos.parseQoSRest()['Active Map'], self.qosel['text def_map_name'])
        assert_true(new_name not in list(rest_data.keys()))
        
    def tearDown(self):
        try:
            self.qos.restoreMap()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
