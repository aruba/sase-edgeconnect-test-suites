import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.optpolicy,
    pytest.mark.TestOptPolicyOprMap
]
class TestOptPolicyOprMap(unittest.TestCase):
    """
    Verify new map can be added, renamed, activated, and deleted.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.opt = Optimization()
        self.optel = dict(list(self.opt.el.items())+list(self.opt.ens.items()))
    
    def __verifyBtnStat(self, status):
        self.step.genStep("Verify the buttons Apply and Cancel status: %s." % status)
        assert_equal(self.opt.be.button(ui_name=self.optel['button apply']).is_enabled(), status[0])
        assert_equal(self.opt.be.icon(attr=self.optel['icon cancel']).is_enabled(), status[1])
    
    def __applyAndVerifyMsg(self):
        self.__verifyBtnStat([True, True])
        self.step.genStep('Click Apply button.')
        self.opt.be.button(ui_name=self.optel['button apply']).click(0.5)
        self.opt.waitWaitingDialogInvisiable()
        self.step.genStep('Verify message "%s" is displayed.' % self.optel['text apply_success_msg'])
        msg_bar = self.opt.be.icon(attr=self.opt.be.el['common_element']['icon global_msg'], comment="Global Message")
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.optel['text apply_success_msg'])
        self.__verifyBtnStat([False, False])
        
    def test_optPolicyOprMap(self):
        self.step.genStep('Click "Add Map" button.')
        name = genRandomChar('alphabet', 8)
        self.opt.addMap(name)
        
        self.step.genStep('Verify the new map is added and has default rule(s).')
        selector_map = self.opt.be.select(ui_name=self.optel['select select_map'])
        assert_true(name, selector_map.value)
        
        self.__applyAndVerifyMsg()
        
        self.step.genStep('Verify the rules value showed in web page are correct.')
        org_def = self.opt.getDefRulesByRest()
        ui_data = self.opt.tb.data([''], False)
        self.step.genStep('%s,  %s' % (ui_data, org_def))
        assert_true(assertRecordsEqual(ui_data, org_def))
        
        self.step.genStep('Verify the map has been added by REST URL.')
        rest_data_rules = self.opt.getMapsDataByRest()[name]
        assert_true(len(rest_data_rules), 8)
        for values in org_def:
            assert_true(values in rest_data_rules)
        
        self.step.genStep('Click checkbox "Active Map".')
        self.opt.be.checkbox(ui_name=self.optel['checkbox active_map']).set(True)
        
        self.step.genStep('Verify "Current Active Map:" is updated.')
        assert_equal(self.opt.be.icon(attr=self.optel['icon active_map']).text, name)
        
        self.__applyAndVerifyMsg()
        
        self.step.genStep('Verify the map become the active one by REST URL.')
        assert_equal(name, self.opt.getActiveMapNameByRest())
        
        self.step.genStep('Rename the new map by clicking "Rename Map" button.')
        new_name = genRandomChar('alphabet', 7)
        self.opt.renameMap(new_name)
        
        self.step.genStep('Verify the map with new name is displayed, old name is removed. "Current Active Map:" is updated.')
        assert_true(new_name in selector_map.options)
        assert_true(name not in selector_map.options)
        assert_equal(self.opt.be.icon(attr=self.optel['icon active_map']).text, new_name)
        
        self.__applyAndVerifyMsg()
        
        self.step.genStep('Verify the map is renamed by Rest URL.')
        rest_data = self.opt.getMapsDataByRest()
        assert_true(new_name in list(rest_data.keys()))
        assert_true(name not in list(rest_data.keys()))
        assert_equal(self.opt.getActiveMapNameByRest(), new_name)
        
        self.step.genStep('Click "Delete Map" to delete the active map.')
        time.sleep(5)
        self.opt.delMap()
        
        self.step.genStep('Verify msg "Warning: No active map selected now." is displayed.')
        msg_bar = self.opt.be.icon(attr=self.opt.be.el['common_element']['icon global_msg'], comment="Global Message")
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.optel['text no_acive_map_selected'])
        
        self.step.genStep('Click Apply button.')
        self.opt.be.button(ui_name=self.optel['button apply']).click()
        self.step.genStep('Verify alert "%s" is poped.' % self.optel['text active_map_first'])
        assert_true(self.opt.be.text(ui_name=self.optel['text active_map_first']).is_displayed())
        
        self.step.genStep('Verify the active map is not deleted.')
        assert_equal(self.opt.getActiveMapNameByRest(), new_name)
        
        self.step.genStep('Click Cancel button to restore the change.')
        self.opt.be.icon(attr=self.optel['icon cancel']).click(2)
        
        self.step.genStep('Change the active map to default map "map1".')
        selector_map.set(self.optel['text def_map_name'])
        self.opt.be.checkbox(ui_name=self.optel['checkbox active_map']).set(True)
        
        self.step.genStep('Verify "Current Active Map:" is updated.')
        assert_equal(self.opt.be.icon(attr=self.optel['icon active_map']).text, self.optel['text def_map_name'])
        
        self.step.genStep('Click "Delete Map" button to delete the map created in step #1.')
        selector_map.set(new_name)
        self.opt.delMap()
        
        self.__applyAndVerifyMsg()
        
        self.step.genStep('Verify the active map is changed and the new map is removed via Rest URL.')
        rest_data = self.opt.getMapsDataByRest()
        assert_equal(self.opt.getActiveMapNameByRest(), self.optel['text def_map_name'])
        assert_true(new_name not in list(rest_data.keys()))
        
    def tearDown(self):
        try:
            self.opt.restoreMap()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
