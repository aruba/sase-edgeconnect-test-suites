from api.common.apmgm_dependency import *

class VxoaPolicyCancelTemp(object):
    """
    Steps of this template:
    1. Click "Add Map" button to create a new map. Verify Cancel button is enabled.
    2. Verify button cancel is enabled.
    3. Verify a new map is created.
    4. Click cancel, verify the map is removed from web and button cancel is disabled.
    5. Click "Add Map" button to create a new map, click Apply, then create another map.
    6. Verify two maps are added in web.
    7. Click cancel.
    8. Verify only map "CPEWxHgQ" is added.
    9. Uncheck "Active Map" for original map.
    10. Click cancel and verify the active map is restored.
    11. Rename the new map.
    12. Verify the new map is renamed.
    13. Click Cancel button and verify the map is restored.
    14. Click "Delete Map" button to delete the new map.
    15. Verify the new map is deleted.
    16. Click cancel button.
    17. Verify the new map is restored.
    18. Click "Add Rule" button and verify a new rule is added.
    19. Click cancel button and verify the new rule is removed.
    20. Click "Add Rule" button to create a new rule, click Apply, then click "Add Rule" again.
    21. Verify two rules are created.
    22. Click cancel button and verify only one rule is added and another is removed.
    23. Change priority to "4159", and apply.
    24. Change protocol to any others and verify it is changed.
    25. Click cancel button, verify priority is not restored and protocol is restored.
    26. Click "X" to delete the new rule, and verify the rule is removed.
    27. Click cancel button and verify the rule is showed again.
    author: bdong
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        #Define the page api instance
        self.page = None
        #The index column must be in the 'self.entry_val_orig'
        #e.g: self.entry_val_orig = [{'row1_col1':'val1','row1_col2':'val2'},{'row2_col1':'val1','row2_col2':'val2'}]
        self.map_btn_attr = None
        self.add_rule_attr = None
        self.apply_btn_attr = None
        #Add map dialog section.
        self.add_map_attr = None
        #rename map dialog section.
        self.rnm_map_attr = None
        #Delete map dialog section.
        self.del_map_attr = None
        
        
    def before(self):
        #Hook the 'before' method for adding additional operations before testing.
        pass
    
    def after(self):
        #Hook the 'after' method for adding additional operations after testing.
        pass

    def restore(self):
        #Hook the 'restore' method for restoring custom settings in tearDown.
        pass
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.init()
        self.els = dict(list(self.page.el.items()) + list(self.page.ens.items()))
        self.table = self.page.tb
        
    def vxoaPolicyCancelTemp(self):
        self.before()
        
        apply_sec = self.page.be.icon(attr=self.apply_btn_attr).xpath
        add_sec = self.page.be.icon(attr=self.add_rule_attr).xpath
        map_btn_sec = self.page.be.icon(attr=self.map_btn_attr).xpath
        self.map_slt = map_slt = self.page.be.select(comment='Map Selector.', section=map_btn_sec)
        org_map = map_slt.value
        
        self.step.genStep('Click "Add Map" button to create a new map. Verify Cancel button is enabled.')
        self.mapx = mapx = genRandomChar('alphabet', 8)
        self.btn_del_map = btn_del_map = self.page.be.button(ui_name=self.els['button del_map'], section=map_btn_sec)
        btn_add_map = self.page.be.button(ui_name=self.els['button add_map'], section=map_btn_sec)
        btn_add_map.click(1)
        create_sec = self.page.be.icon(attr=self.add_map_attr).xpath
        self.page.be.inputbox(ui_name=self.els['inputbox map_name'], section=create_sec).set(mapx)
        self.page.be.button(ui_name=self.els['button add'], section=create_sec).click(0.5)
        
        self.step.genStep('Verify button cancel is enabled.')
        btn_def_cancel = self.page.be.button(ui_name=self.els['button def_cancel'], section=apply_sec)
        assert_true(btn_def_cancel.is_enabled())
        
        self.step.genStep('Verify a new map is created.')
        assert_equal(mapx, map_slt.value)
        
        self.step.genStep('Click cancel, verify the map is removed from web and button cancel is disabled.')
        btn_def_cancel.click(0.5)
        assert_false(mapx in map_slt.options)
        assert_false(btn_def_cancel.is_enabled())
        
        self.step.genStep('Click "Add Map" button to create a new map, click Apply, then create another map.')
        btn_add_map.click(1)
        self.page.be.inputbox(ui_name=self.els['inputbox map_name'], section=create_sec).set(mapx)
        self.page.be.button(ui_name=self.els['button add'], section=create_sec).click(0.5)
        self.btn_def_apply = btn_def_apply = self.page.be.button(ui_name=self.els['button def_apply'], section=apply_sec)
        btn_def_apply.click(0.5)
        self.page.waitWaitingDialogInvisiable()
        mapy = genRandomChar('alphabet', 8)
        btn_add_map.click(1)
        self.page.be.inputbox(ui_name=self.els['inputbox map_name'], section=create_sec).set(mapy)
        self.page.be.button(ui_name=self.els['button add'], section=create_sec).click(0.5)
        
        self.step.genStep('Verify two maps are added in web.')
        assert_true(mapx in map_slt.options)
        assert_true(mapy in map_slt.options)
        
        self.step.genStep('Click cancel.')
        btn_def_cancel.click(0.5)
        
        self.step.genStep('Verify only map "%s" is added.' % mapx)
        assert_true(mapx in map_slt.options)
        assert_false(mapy in map_slt.options)
        
        self.step.genStep('Uncheck "Active Map" for original map.')
        cbx_act = self.page.be.checkbox(ui_name=self.els['checkbox active_map'], section=map_btn_sec, axes='preceding-sibling')
        cbx_act.set(False)
        
        self.step.genStep('Click cancel and verify the active map is restored.')
        btn_def_cancel.click(0.5)
        assert_true(cbx_act.value)
        
        self.step.genStep('Rename the new map.')
        btn_rnm_map = self.page.be.button(ui_name=self.els['button rename_map'], section=map_btn_sec)
        btn_rnm_map.click(0.5)
        rnm_sec=self.page.be.icon(attr=self.rnm_map_attr).xpath
        mapz = genRandomChar('alphabet', 8)
        self.page.be.inputbox(ui_name=self.els['inputbox map_name'], section=rnm_sec).set(mapz)
        self.page.be.button(ui_name=self.els['button rename_apply'], section=rnm_sec).click(0.5)
        
        self.step.genStep('Verify the new map is renamed.')
        assert_equal(map_slt.value, mapz)
        
        self.step.genStep('Click Cancel button and verify the map is restored.')
        btn_def_cancel.click(0.5)
        assert_equal(map_slt.value, org_map)
        assert_false(mapz in map_slt.options)
        
        self.step.genStep('Click "Delete Map" button to delete the new map.')
        btn_del_map.click(0.5)
        del_sec = self.page.be.icon(attr=self.del_map_attr).xpath
        self.page.be.button(ui_name=self.els['button delete'], section=del_sec).click(0.5)
        
        self.step.genStep('Verify the new map is deleted.')
        assert_false(org_map in map_slt.options)
        
        self.step.genStep('Click cancel button.')
        btn_def_cancel.click(0.5)
        
        self.step.genStep('Verify the new map is restored.')
        assert_equal(org_map, map_slt.value)
        
        self.step.genStep('Click "Add Rule" button and verify a new rule is added.')
        btn_add_rule = self.page.be.button(ui_name=self.els['button add_rule'], section=add_sec)
        btn_add_rule.click(0.5)
        assert_equal(2, len(self.table.data(self.els['table priority'])))
        
        self.step.genStep('Click cancel button and verify the new rule is removed.')
        btn_def_cancel.click(0.5)
        assert_equal(1, len(self.table.data(self.els['table priority'])))
        
        self.step.genStep('Click "Add Rule" button to create a new rule, click Apply, then click "Add Rule" again.')
        btn_add_rule.click(0.5)
        btn_def_apply.click()
        self.page.waitWaitingDialogInvisiable()
        btn_add_rule.click(0.5)
        
        self.step.genStep('Verify two rules are created.')
        assert_equal(3, len(self.table.data(self.els['table priority'])))
        
        self.step.genStep('Click cancel button and verify only one rule is added and another is removed.')
        btn_def_cancel.click(0.5)
        assert_equal(2, len(self.table.data(self.els['table priority'])))
        
        test_pri = str(random.randint(1, 39999))
        self.step.genStep('Change priority to "%s", and apply.' % test_pri)
        self.table.set(row=1, value={self.els['table cmn_pri']: test_pri})
        btn_def_apply.click()
        self.page.waitWaitingDialogInvisiable()
        
        self.step.genStep('Change protocol to any others and verify it is changed.')
        #pro_slt = self.page.be.select(comment='Protocol', section=self.table.select(test_pri, self.els['table cmn_protocol'])['loc'])
        cur_pro = self.table.data()[0][1]
        #opts = pro_slt.options
        #opts.remove(cur_pro)
        self.table.set(row=test_pri, value={self.els['table cmn_match_criteria']: 'Protocol egp'})
        assert_false(cur_pro == self.table.data()[0][1])
        
        self.step.genStep('Click cancel button, verify priority is not restored and protocol is restored.')
        btn_def_cancel.click(0.5)
        assert_true([test_pri, cur_pro] in self.table.data([self.els['table cmn_pri'], self.els['table cmn_match_criteria']]))
        
        self.step.genStep('Click "X" to delete the new rule, and verify the rule is removed.')
        self.table.delete()
        assert_equal(['65535'], self.table.data(self.els['table cmn_pri'])[0])
        
        self.step.genStep('Click cancel button and verify the rule is showed again.')
        btn_def_cancel.click(0.5)
        assert_true(assertRecordsEqual([['65535'], [test_pri]], self.table.data(self.els['table cmn_pri'])))
        
        self.after()
        
    def tearDown(self):
        try:
            self.restore()
            self.table.delete()
            self.btn_del_map.click(0.5)
            self.map_slt.set(self.mapx)
            del_sec = self.page.be.icon(attr=self.del_map_attr).xpath
            self.page.be.button(ui_name=self.els['button delete'], section=del_sec).click(0.5)
            self.btn_def_apply.click()
            self.page.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
