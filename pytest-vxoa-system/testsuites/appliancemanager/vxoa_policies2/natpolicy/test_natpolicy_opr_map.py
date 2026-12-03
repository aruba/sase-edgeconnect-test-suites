import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.natpolicy,
    pytest.mark.test_natpolicy_opr_map
]
class TestNATPolicyOprMap(unittest.TestCase):
    """
    Verify new map can be added, renamed, activated, and deleted.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.nat = Nat()
        self.natel = dict(list(self.nat.el.items())+list(self.nat.ens.items()))
        self.apply_sec = self.nat.be.icon(attr=self.natel['icon ctn_apply']).xpath
        self.ctn_sec = self.nat.be.icon(attr=self.natel['icon ctn_sec']).xpath
        self.map_btns_sec = self.nat.be.icon(attr=self.natel['icon map_btns']).xpath
    
    def __verifyBtnStat(self, status):
        self.step.genStep("Verify the buttons Apply and Cancel status: %s." % status)
        assert_equal(self.nat.be.button(ui_name=self.natel['button def_apply'], section=self.apply_sec).is_enabled(), status[0])
        assert_equal(self.nat.be.button(ui_name=self.natel['button def_cancel'], section=self.apply_sec).is_enabled(), status[1])
    
    def __applyAndVerifyMsg(self):
        self.__verifyBtnStat([True, True])
        self.step.genStep('Click Apply button.')
        self.nat.be.button(ui_name=self.natel['button def_apply'], section=self.apply_sec).click()
        self.nat.waitWaitingDialogInvisiable()
        self.step.genStep('Verify message "%s" is displayed.' % self.natel['text apply_success_msg'])
        msg_bar = self.nat.be.icon(attr=self.nat.be.el['common_element']['icon global_msg'], comment="Global Message")
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.natel['text apply_success_msg'])
        self.__verifyBtnStat([False, False])
        
    def test_natpolicy_opr_map(self):
        self.step.genStep('Click icon of "Advanced Setings".')
        self.nat.be.icon(attr=self.natel['icon adv_btn'], section=self.ctn_sec).click(1)
        
        self.step.genStep('Verify text "Advanced Setings" is still showed.')
        adv_set = self.nat.be.text(ui_name=self.natel['text def_adv_set'], section=self.ctn_sec)
        assert_true(adv_set.is_displayed() and adv_set.is_enabled())
        
        self.step.genStep('Verify selecter of map is showed and enabled.')
        map_slt = self.nat.be.select(comment='Map Selector.', section=self.map_btns_sec)
        assert_true(map_slt.is_displayed() and map_slt.is_enabled())
        org_map = map_slt.value
        
        self.step.genStep('Verify checkbox of "active" is enabled.')
        cbx_act = self.nat.be.checkbox(ui_name=self.natel['checkbox active_map'], section=self.map_btns_sec, axes='preceding-sibling')
        assert_true(cbx_act.is_displayed() and cbx_act.is_enabled())
        
        self.step.genStep('Verify acitve map text like "map1 is active" is showed.')
        map_btns_div = self.nat.be.icon(attr=self.natel['icon map_btns'])
        assert_true(map_btns_div.is_displayed() and map_btns_div.is_enabled())
        act_map_name = self.nat.getActiveMapNameFromRest()
        act_info = act_map_name + ' ' + self.natel['text is_act']
        assert_true(act_info in map_btns_div.text)
        
        self.step.genStep('Verify buttons status for adding map, adding rule, renaming map and deleting map are right.')
        btn_add_map = self.nat.be.button(ui_name=self.natel['button add_map'], section=self.map_btns_sec)
        btn_del_map = self.nat.be.button(ui_name=self.natel['button del_map'], section=self.map_btns_sec)
        btn_rnm_map = self.nat.be.button(ui_name=self.natel['button rename_map'], section=self.map_btns_sec)
        btn_add_rule = self.nat.be.button(ui_name=self.natel['button add_rule'], section=self.ctn_sec)
        for btn in [btn_add_map, btn_rnm_map, btn_add_rule]:
            assert_true(btn.is_enabled() and btn.is_displayed())
        assert_true(btn_del_map.is_displayed())
        
        self.step.genStep('Verify checkbox "Show Dynamic Policies" is displayed and enabled.')
        cbx_sdp = self.nat.be.checkbox(ui_name=self.natel['checkbox show_dyn_nat'], section=self.map_btns_sec, ui_name_partial=True, axes='preceding-sibling')
        assert_true(cbx_sdp.is_displayed() and cbx_sdp.is_enabled())
        
        self.step.genStep('Verfiy rules summary info like "0/300 rules used" is displayed.')
        info_div = self.nat.ui.getLocator("nat_rule_sum")
        assert_true(info_div.is_enabled() and info_div.is_displayed())
        assert_true(str(self.nat.getCurTotalRulesFromRest())+'/'+str(self.nat.getMaxNatRulesFromRest())+' '+self.natel['text tail_rule_info']
                     in info_div.text)
        
        self.step.genStep('Verify nat table is showed.')
        tb_el = self.nat.be.icon(attr=self.nat.be.el['common_element']['icon grid_container'])
        assert_true(tb_el.is_displayed() and tb_el.is_enabled())
        
        self.step.genStep('Verify table headers are correct.')
        exp_hdrs = list(self.nat.be.dict_filter(self.nat.el, ['table ']).values())
        act_hdrs = [x for x in self.nat.tb.header if x]
        assert_equal(sorted(exp_hdrs), sorted(act_hdrs))
        
        self.step.genStep('Verify buttons "Apply" and "Cancel" are displayed and disabled.')
        btn_apply = self.nat.be.button(ui_name=self.natel['button def_apply'], section=self.apply_sec)
        btn_cancel = self.nat.be.button(ui_name=self.natel['button def_cancel'], section=self.apply_sec)
        for btn in [btn_apply, btn_cancel]:
            assert_true(btn.is_displayed() and (not btn.is_enabled()))
        
        self.step.genStep('Click button to add map.')
        btn_add_map.click(1)
        
        self.step.genStep('Verify a window of "Creat NAT Map" is popped out.')
        assert_true(self.nat.be.text(ui_name=self.natel['text create_nat_map']).is_displayed())
        
        self.step.genStep('Verify input box of "Map Name" is showed.')
        pop_win = self.nat.be.icon(attr=self.natel['icon create_map_sec'])
        create_sec = pop_win.xpath
        ipb_name = self.nat.be.inputbox(ui_name=self.natel['inputbox map_name'], section=create_sec)
        assert_true(ipb_name.is_displayed() and ipb_name.is_enabled())
        
        self.step.genStep('Verify buttons "Add" and "Cancel" is showed, and "Add" is disabled, "Cancel" is enabled.')
        btn_add = self.nat.be.button(ui_name=self.natel['button add'], section=create_sec)
        btn_cancel = self.nat.be.button(ui_name=self.natel['button cancel'], section=create_sec)
        assert_true(btn_add.is_displayed() and (not btn_add.is_enabled()))
        assert_true(btn_cancel.is_displayed() and btn_cancel.is_enabled())
        
        self.step.genStep('Input a random string for the name.')
        name1 = genRandomChar('alphabet', 7)
        ipb_name.set(name1)
        
        self.step.genStep('Verify buttons "Add"  and "Cancel" are all enabled.')
        assert_true(btn_add.is_displayed() and btn_add.is_enabled())
        assert_true(btn_cancel.is_displayed() and btn_cancel.is_enabled())
        
        self.step.genStep('Click "Cancel" button.')
        btn_cancel.click(1)
        
        self.step.genStep('Verify the window for creating map is concealed.')
        assert_false(pop_win.is_displayed())
        
        self.step.genStep('Verify the new map is not added.')
        assert_false(map_slt.value == name1)
        assert_false(name1 in map_slt.options)
        
        self.step.genStep('Click "Add Map" button again.')
        btn_add_map.click(1)
        
        self.step.genStep('Input a name and click add.')
        ipb_name.set(name1)
        btn_add.click(1)
        
        self.step.genStep('Verify new map is added into web page.')
        assert_equal(map_slt.value, name1)
        
        self.step.genStep('Verify the default rule is added into the new map.')
        exp_def = self.nat.getDefRulesFromRest()
        if exp_def[0][1] == 'Protocol ip':
            exp_def[0][1] = 'Match Everything'
        act_def = self.nat.tb.data('', False)
        assert_equal(exp_def, act_def)
        
        self.__applyAndVerifyMsg()
        
        self.step.genStep('Verify the map is added through check rest url.')
        new_map_rules = self.nat.getMapsDataFromRest()[name1]
        assert_equal(exp_def, new_map_rules)
        
        self.step.genStep('Set current map as active.')
        cbx_act.set(True)
        
        self.__applyAndVerifyMsg()
        
        self.step.genStep('Verify the active map is updatd through checking rest.')
        assert_equal(name1, self.nat.getActiveMapNameFromRest())
        
        self.step.genStep('Click button to rename map.')
        btn_rnm_map.click(1)
        
        self.step.genStep('Verify a window of "Rename NAT Map" is popped out.')
        assert_true(self.nat.be.text(ui_name=self.natel['text rename_nat_map']).is_displayed())
        
        self.step.genStep('Verify input box of "Map Name" is showed.')
        pop_win = self.nat.be.icon(attr=self.natel['icon rnm_map_sec'])
        rnm_sec = pop_win.xpath
        ipb_name = self.nat.be.inputbox(ui_name=self.natel['inputbox map_name'], section=rnm_sec)
        assert_true(ipb_name.is_displayed() and ipb_name.is_enabled())
        
        self.step.genStep('Verify buttons "Rename" and "Cancel" is showed, and "Rename" is disabled, "Cancel" is enabled.')
        btn_rnm = self.nat.be.button(ui_name=self.natel['button rename_apply'], section=rnm_sec)
        btn_cancel = self.nat.be.button(ui_name=self.natel['button cancel'], section=rnm_sec)
        assert_true(btn_rnm.is_displayed() and (not btn_rnm.is_enabled()))
        assert_true(btn_cancel.is_displayed() and btn_cancel.is_enabled())
        
        self.step.genStep('Input a random string for the name.')
        name2 = genRandomChar('alphabet', 7)
        ipb_name.set(name2)
        
        self.step.genStep('Verify buttons "Rename"  and "Cancel" are all enabled.')
        assert_true(btn_rnm.is_displayed() and btn_rnm.is_enabled())
        assert_true(btn_cancel.is_displayed() and btn_cancel.is_enabled())
        
        self.step.genStep('Click "Cancel" button.')
        btn_cancel.click(1)
        
        self.step.genStep('Verify the window for creating map is concealed.')
        assert_false(pop_win.is_displayed())
        
        self.step.genStep('Verify the map name is not update.')
        assert_equal(map_slt.value, name1)
        assert_false(name2 in map_slt.options)
        
        self.step.genStep('Click "Rename Map" button again.')
        btn_rnm_map.click(1)
        
        self.step.genStep('Input a name and click add.')
        ipb_name.set(name2)
        btn_rnm.click(1)
        
        self.step.genStep('Verify new map is updated into web page.')
        assert_equal(map_slt.value, name2)
        assert_false(name1 in map_slt.options)
        
        self.__applyAndVerifyMsg()
        
        self.step.genStep('Verify the map is updated through check rest url.')
        map_names = list(self.nat.getMapsDataFromRest().keys())
        assert_true(name2 in map_names)
        assert_false(name1 in map_names)
        
        self.step.genStep('Click button to delete map.')
        btn_del_map.click(1)
        
        self.step.genStep('Verify a window of "Delete NAT Map" is popped out.')
        assert_true(self.nat.be.text(ui_name=self.natel['text del_nat_map']).is_displayed())
        
        self.step.genStep('Verify text to confirm deleting map is showed.')
        pop_win = self.nat.be.icon(attr=self.natel['icon del_map_sec'])
        del_sec = pop_win.xpath
        del_cfm_div = self.nat.be.icon(attr=self.nat.be.el['common_element']['icon dialog_content'], section=del_sec)
        assert_true(del_cfm_div.is_displayed())
        assert_equal(self.natel['text cfm_del_map1']+name2+self.natel['text cfm_del_map2'], del_cfm_div.text)
        
        self.step.genStep('Verify buttons "Delete" and "Cancel" are showed and enabled.')
        btn_del = self.nat.be.button(ui_name=self.natel['button delete'], section=del_sec)
        btn_cancel = self.nat.be.button(ui_name=self.natel['button cancel'], section=del_sec)
        assert_true(btn_del.is_displayed() and btn_del.is_enabled())
        assert_true(btn_cancel.is_displayed() and btn_cancel.is_enabled())
        
        self.step.genStep('Click "Cancel" button.')
        btn_cancel.click(1)
        
        self.step.genStep('Verify the window for creating map is concealed.')
        assert_false(pop_win.is_displayed())
        
        self.step.genStep('Verify the map name is not deleted.')
        assert_equal(map_slt.value, name2)
        
        self.step.genStep('Click "Delete Map" button and confirm it.')
        time.sleep(3)
        btn_del_map.click(1)
        btn_del.click(0.5)
        
        self.step.genStep('Verify msg "Warning: No active map selected now." is displayed.')
        assert_true(self.nat.be.text(ui_name=self.natel['text no_act_alert']).is_displayed())
        
        self.step.genStep('Verify new map is deleted from web page.')
        assert_false(name2 in map_slt.options)
        
        self.step.genStep('Click apply and verify error message for no active map is showed.')
        btn_apply.click(0.5)
        assert_true(self.nat.be.text(ui_name=self.natel['text no_act_err']).is_displayed())
        
        self.step.genStep('Click cancel to restore the setting and change the active map to original one.')
        self.nat.be.button(ui_name=self.natel['button def_cancel'], section=self.apply_sec).click(0.5)
        map_slt.set(org_map)
        cbx_act.set(True)
        map_slt.set(name2)
        
        self.step.genStep('Delete the new map.')
        btn_del_map.click(1)
        self.nat.be.button(ui_name=self.natel['button delete'], section=del_sec).click(0.5)
        
        self.__applyAndVerifyMsg()
        
        self.step.genStep('Verify the map is deleted through check rest url.')
        map_names = list(self.nat.getMapsDataFromRest().keys())
        assert_false(name2 in map_names)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.step.genStep('Disable NAT policy.')
            spsession = ApplianceSession(ApMgmGlobals.getAppliance())
            disableNATPolicy(spsession, '10')
            spsession.close()
            Sel().quit()
