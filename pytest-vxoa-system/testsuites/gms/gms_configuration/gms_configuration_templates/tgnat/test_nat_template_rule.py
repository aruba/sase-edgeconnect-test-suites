import pytest
from api.common.gms_apmgm_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgnat,
    pytest.mark.test_TgNatEditRule
]
class TestTgNatEditRule(unittest.TestCase):
    """
    Sel-825:Verify new rule can be added, updated, and deleted.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(LoginGms().login())
        self.tg =  TemplateGroupsGms()
        self.els = dict(list(self.tg.be.el["gms_templates"].items()) + list(self.tg.be.el["gms_templates_nat"].items()) + list(self.tg.be.el["gms_main_menu"].items()))
        self.tg.tb(index=self.els['table hdr_pri'])
       
    def test_TgNatEditRule(self):
        self.step.genStep('Open page templates and create a test group.')
        MenuGms().open(self.tg.menu_nav[0], self.tg.menu_nav[1])
        self.temp = genRandomChar("alphabet", 8)
        self.tg.addTempGroup(self.temp)
        self.tg.switchTempGroup(self.temp)
        
        ########### Add rules #############
        self.step.genStep('Select template NAT and click advanced-button.')
        self.tg.switchTemplate(self.els["link tn_nat"])
        time.sleep(3)
        ctn_sec = self.tg.be.icon(attr=self.els['icon ctn_sec']).xpath
        adv_sec = self.tg.be.icon(attr=self.els['icon ad_content'], section=ctn_sec)
        map_btns_sec = self.tg.be.icon(attr=self.els['icon map_btns']).xpath
        self.tg.be.icon(attr=self.els['icon adv_btn'], section=ctn_sec).click()
        
        self.step.genStep('Click button "%s".' % self.els['button add_rule'])
        org_rules = self.tg.tb.data('', False)
        def_rule_val = ['Match Everything'] + org_rules[0][2:]
        btn_add_rule = self.tg.be.button(ui_name=self.els['button add_rule'], section=ctn_sec)
        btn_add_rule.click(0.5)
        
        self.step.genStep('Verify a new rule is added into the map.')
        org_rules.append([str(int(org_rules[0][0])+10)] + ['Match Everything'] + org_rules[0][2:])
        now_rules = self.tg.tb.data('', False)
        assert_true(assertRecordsEqual(org_rules, now_rules))
        map_slt = self.tg.be.select(comment='Map Selector.', section=map_btns_sec)
        map1 = map_slt.value
        map1_data = now_rules
        
        map2 = genRandomChar('alphabet', 7)
        self.step.genStep('Add a new map "%s".' % map2)
        btn_add_map = self.tg.be.button(ui_name=self.els['button add_map'], section=map_btns_sec)
        btn_add_map.click(0.5)
        self.tg.be.inputbox(ui_name=self.els['inputbox map_name'], section=self.els['text create_nat_map']).set(map2)
        self.tg.be.button(ui_name=self.els['button add'], section=self.els['text create_nat_map']).click(0.5)
        
        self.step.genStep('Click button "%s".' % self.els['button add_rule'])
        org_rules = self.tg.tb.data('', False)
        btn_add_rule.click(0.5)
        
        self.step.genStep('Verify a new rule is added into the map.')
        rule2_pri = str(random.randint(1100, 9999))
        self.tg.tb.set(value={self.els['table hdr_pri']:rule2_pri})
        rule2 = [rule2_pri] + def_rule_val
        org_rules.append(rule2)
        now_rules = self.tg.tb.data('', False)
        assert_true(assertRecordsEqual(org_rules, now_rules))
        
        ########### Edit rules #############
        self.step.genStep('Edit rule "%s" randomly.' % rule2_pri)
        test_data = {self.els['table hdr_match_criteria']: self.tg.be.el['common_element']['checkbox mc_protocol'] + " tcp"}
        test_data.update({self.els['table hdr_nat_type']:self.drive_data['nat_type'][1]})
        test_data.update({self.els['table hdr_nat_direction']:random.choice(self.drive_data['nat_direction'][0:2])})
        test_data.update({self.els['table hdr_nat_ip']:random.choice(self.tg.be.select(comment='NAT IP', section=self.tg.tb.select(rule2_pri, self.els['table hdr_nat_ip'])['loc']).options)})
        test_data.update({self.els['table hdr_fallback']:random.choice([True, False])})
        test_data.update({self.els['table hdr_comment']:genRandomChar('alphabet')})
        self.tg.tb.set(value=test_data)
        
        self.step.genStep('Save the change.')
        ctrl_pane_sec = self.tg.be.icon(attr=self.els['icon temp_control_panel'],comment='Template control panel').xpath
        btn_save = self.tg.be.button(ui_name=self.els['button save'], section=ctrl_pane_sec)
        btn_save.click()
        self.tg.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify the rule "%s" is updated through checking web UI.' % rule2_pri)
        exp_rules = org_rules
        exp_rules[-1][1] = self.tg.be.el['common_element']['checkbox mc_protocol'] + ' tcp'
        exp_rules[-1][2] = test_data[self.els['table hdr_nat_type']]
        exp_rules[-1][3] = test_data[self.els['table hdr_nat_direction']]
        exp_rules[-1][4] = test_data[self.els['table hdr_nat_ip']]
        exp_rules[-1][5] = test_data[self.els['table hdr_fallback']]
        exp_rules[-1][6] = test_data[self.els['table hdr_comment']]
        time.sleep(10)
        now_rules = self.tg.tb.data('', False)
        assert_true(assertRecordsEqual(exp_rules, now_rules))
        map2_data = self.tg.tb.data('', False)
        
        self.step.genStep('Apply all above setting to all appliances.')
        DynaTreeGms().select(self.tg.be.el['gms_tree']['link tree_root'])
        self.tg.applyTemp(self.els['link tn_nat'])
        
        self.step.genStep('Verify all the setting is applied to appliance throught checking rest URL.')
        self.gms_window = Sel().getCurrentWindow()
        self.app_window = Sel().openNewWindow()
        Sel().switchWindow(self.app_window)
        assert_true(LoginAp().login())
        natap = NatAp()
        app1_cfg = natap.getMapsDataFromRest()
        app2_cfg = natap.getMapsDataFromRest('yes')
        for app_cfg in [app1_cfg, app2_cfg]:
            for rule in map1_data:
                if rule[1] == 'Protocol ip': rule[1] = 'Protocol ip,  Interface any.any'
                assert_true(rule in app_cfg[map1])
            for rule in map2_data:
                if rule[1] == 'Protocol ip': rule[1] = 'Protocol ip,  Interface any.any'
                assert_true(rule in app_cfg[map2])
        Sel().switchWindow(self.gms_window)
        
        ########### Delete rules #############
        self.tg.be.icon(attr=self.els['icon adv_btn'], section=ctn_sec).click()
        map_slt = self.tg.be.select(comment='Map Selector.', section=map_btns_sec)
        for map_name in [map1, map2]:
            self.step.genStep('Switch to map "%s".' % map_name)
            map_slt.set(map_name)
            self.step.genStep('Delete the rule added in map %s.' % map_name)
            self.tg.tb.delete()
            self.step.genStep('Verify no rule is in current map.')
            assert_equal([], self.tg.tb.data())
        
        self.step.genStep('Apply to all appliances and verify all rules are deleted through checking rest URL.')
        self.tg.be.radiobutton(ui_name=self.els['radiobutton replace'], axes="preceding-sibling").set(True)
        self.tg.applyTemp(self.els['link tn_nat'])
        app1_cfg = natap.getMapsDataFromRest()
        app2_cfg = natap.getMapsDataFromRest('yes')
        for app_cfg in [app1_cfg, app2_cfg]:
            for rule in map1_data:
                assert_true(rule not in app_cfg[map1])
            for rule in map2_data:
                assert_true(rule not in app_cfg[map2])
        
    def tearDown(self):
        try:
            Sel().switchWindow(self.gms_window)
            self.step.genStep('Delete the test template group and apply default nat template to all appliances.')
            self.tg.switchTempGroup(self.els["default_temp_group"])
            self.tg.applyTemp(self.els['link tn_nat'])
            self.tg.delTempGroup(self.temp)
            LogoutGms().logout()
            Sel().switchWindow(self.app_window)
            LogoutAp().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
