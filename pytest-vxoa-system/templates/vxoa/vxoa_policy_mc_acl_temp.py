from api.common.apmgm_dependency import *
from selenium.webdriver.common.keys import Keys

class VxoaPolicyMcAclTemp(object):
    """
        Steps of this template:
        Step 1: Click button "Add Rule" to add a new rule.
        Step 2: Click field "Match Criteria" to open MC window.
        Step 3: Set checkbox for "ACL" as true.
        Step 4: Verify text "No ACLs configured on this appliance" is showed.
        Step 5: Add three acl maps for test.
        Step 6: switch to route policy page.
        Step 7: Click button "Add Rule" to add a new rule.
        Step 8: Click field "Match Criteria" to open MC window.
        Step 9: Set all checkboxes above ACL option as True.
        Step 10: Set check box ACL as True and verify all check boxes set in last step are reset to false.
        Step 11: Set every check box above option ACL as true one by one and verify check box acl will be reset to false.
        Step 12: Verify drop down list for "ACL" is enabled.
        Step 13: Click drop down list for this mc and verify all avialable values are showed.
        Step 14: Select any one of them.
        Step 15: Verify summary text is right.
        Step 16: Click save button.
        Step 17: Verify field of "Match Criteria" for this rule is right.
        Step 18: Click apply button and verify successful message is showed.
        Step 19: Reopen MC window and verify all MC setting is right through checking web UI.
        Step 20: Verify all MC setting is right through checking Rest URL.
        Step 21: Click button "Add Rule" to add another new rule.
        Step 22: Set "ACL" as "CYajEgZi".
        Step 23: Verify summary text is right.
        Step 24: Click save button.
        Step 25: Verify field of "Match Criteria" for this rule is right.
        Step 26: Click apply button and verify successful message is showed.
        Step 27: Reopen MC window and verify all MC setting is right through checking web UI.
        Step 28: Verify all MC setting is right through checking Rest URL.
        Step 29: Click button "Add Rule" to add the third one.
        Step 30: Set "ACL" as "kOsKJpav".
        Step 31: Verify summary text is right.
        Step 32: Click save button.
        Step 33: Verify field of "Match Criteria" for this rule is right.
        Step 34: Click apply button and verify successful message is showed.
        Step 35: Reopen MC window and verify all MC setting is right through checking web UI.
        Step 36: Verify all MC setting is right through checking Rest URL.
        Step 37: Verify all values of "Match Criteria" for the three rule are showed correctly in rule table.
        Step 38: Set checkbox "ACL" as False.
        Step 39: Verify drop down list for "ACL" is disabled.
        Step 40: Verify summary text is right.
        Step 41: Click save button.
        Step 42: Verify field of "Match Criteria" for this rule is right.
        Step 43: Click apply button and verify successful message is showed.
        Step 44: Reopen MC window and verify all MC setting is right through checking web UI.
        Step 45: Verify all MC setting is right through checking Rest URL.
        Step 46: Delete all policies.
        Step 47: Delete test ACLs.
    author: bdong
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        #Define the page api instance
        self.page = None
        self.mc_name = None
        self.rest_all_values = None
        self.rest_mc = None
        self.org_vals = None
        
    def before(self):
        self.step.genStep('Click button "Add Rule" to add a new rule.')
        self.page.be.button(ui_name=self.els['button add_rule']).click()
    
    def after(self):
        #Hook the 'after' method for adding additional operations after testing.
        pass

    def restore(self):
        self.step.genStep('Delete test ACLs.')
        self.acl.menu.select()
        self.acl.delAllACLs()
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.init()
        
    def openMcWin(self):
        self.page.tb.select(column=self.els['table cmn_match_criteria'], click=1)
        self.page.be.wait(60).until(self.page.be.ec.visibility_of_element_located(('id',self.els['icon match_editor'])))
        div_section = self.page.be.icon(attr=self.els['icon match_editor'], comment='Match Criteria Dialog').loc
        expand_link = div_section.find_element_by_xpath('.//a[@class="widget_link"]')
        if expand_link.text == self.els['text others']: expand_link.click()
        self.set_ctn = self.page.be.text(ui_name=self.mc_name, section='Select Match Criteria').loc.find_element_by_xpath("..")
        self.input_ctn = self.set_ctn.find_element_by_xpath('./parent::div').find_element_by_class_name('inputsContainer')
        
    def getRestMc(self, pri):
        rest_data = self.page.parseRest(applianceGet(self.page.rest))['map1']
        chk_dt = [x for x in rest_data if x[0] == pri]
        self.rest_mc = chk_dt[0][1]
        
    def verifyForSave(self, pri, sum_str):
        self.step.genStep('Verify summary text is right.')
        assert_equal(sum_str, self.page.be.icon(attr=self.els['icon summary_text'],num=2).text)
        
        self.step.genStep('Click save button.')
        self.page.be.button(ui_name=self.els['button save']).click()
        
        self.step.genStep('Verify field of "{}" for this rule is right.'.format(self.els['table cmn_match_criteria']))
        tb_dt = self.page.tb.data([self.els['table cmn_pri'], self.els['table cmn_match_criteria']])
        chk_dt = [x for x in tb_dt if x[0] == pri]
        assert_equal(sum_str, chk_dt[0][1])
        
        self.step.genStep('Click apply button and verify successful message is showed.')
        self.page.be.button(ui_name=self.els['button apply']).click()
        self.page.waitWaitingDialogInvisiable()
        apply_msg = self.page.be.icon(attr=self.els['icon apply_msg'])
        assert_true(apply_msg.is_displayed())
        assert_equal(self.els['text apply_success_msg'], apply_msg.text)
        
        self.step.genStep('Reopen MC window and verify all MC setting is right through checking web UI.')
        self.openMcWin()
        assert_equal(sum_str, self.page.be.icon(attr=self.els['icon summary_text'],num=2).text)
        
        self.step.genStep('Verify all MC setting is right through checking Rest URL.')
        self.getRestMc(pri)
        assert_equal(sum_str, self.rest_mc)
    
    def vxoaPolicyMcAclTemp(self):
        self.before()
        
        self.step.genStep('Click field "Match Criteria" to open MC window.')
        self.openMcWin()
        
        self.step.genStep('Set checkbox for "{}" as true.'.format(self.mc_name))
        self.page.be.checkbox(section=self.set_ctn).set(True)
        
        self.step.genStep('Verify text "{}" is showed.'.format(self.val_msg))
        assert_equal(self.val_msg, self.input_ctn.text)
        self.page.be.button(ui_name=self.els['button save']).click()
        
        self.step.genStep('Click on button Cancel.')
        self.page.be.button(ui_name=self.page.be.el['common_element']['button cancel'], section=self.page.be.icon(attr=self.page.be.el['common_element']['icon apply_ctn']).xpath).click(1)
        
        self.step.genStep('Add three acl maps for test.')
        self.acl = acl = Acl()
        btn_add_acl = acl.be.button(ui_name=acl.el['button def_add_acl'])
        btn_add_acl.click()
        self.acl_name1 = genRandomChar('alphabet', 8)
        acl.be.inputbox(ui_name=acl.el['inputbox acl_name'], section=acl.el['text create_acl']).set(self.acl_name1)
        acl.be.button(ui_name=acl.el['button add'], section=acl.el['text create_acl']).click()
        btn_add_rule = acl.be.button(ui_name=acl.el['button def_add_entry'])
        btn_add_rule.click()
        self.acl_name2 = genRandomChar('alphabet', 8)
        btn_add_acl.click()
        acl.be.inputbox(ui_name=acl.el['inputbox acl_name'], section=acl.el['text create_acl']).set(self.acl_name2)
        acl.be.button(ui_name=acl.el['button add'], section=acl.el['text create_acl']).click()
        btn_add_rule.click()
        self.acl_name3 = genRandomChar('alphabet', 8)
        btn_add_acl.click()
        acl.be.inputbox(ui_name=acl.el['inputbox acl_name'], section=acl.el['text create_acl']).set(self.acl_name3)
        acl.be.button(ui_name=acl.el['button add'], section=acl.el['text create_acl']).click()
        btn_add_rule.click()
        acl.be.button(ui_name=acl.el['button def_apply']).click()
        acl.waitWaitingDialogInvisiable()
        acl_names = [self.acl_name1, self.acl_name2, self.acl_name3]
        self.rest_all_values = acl_names
        
        self.step.genStep('switch to %s page.' % self.els['text title'])
        self.page.menu.select()
        if self.els['text title'] == 'NAT Policies':
            self.page.waitWaitingDialogInvisiable()
            ctn_sec = self.page.be.icon(attr=self.els['icon ctn_sec']).xpath
            self.page.be.icon(attr=self.els['icon adv_btn'], section=ctn_sec).click(1)
        
        self.step.genStep('Click button "Add Rule" to add a new rule.')
        self.page.be.button(ui_name=self.els['button add_rule']).click()
        
        self.step.genStep('Click field "Match Criteria" to open MC window.')
        self.openMcWin()
        
        self.step.genStep('Set all checkboxes above ACL option as True.')
        mcs = [self.els['checkbox ip_itl'], self.els['checkbox domain'], self.els['checkbox geo_loc'], self.els['checkbox app'], self.els['checkbox intf'], self.els['checkbox protocol'], self.els['checkbox dscp'], self.els['checkbox ip_sub'], self.els['checkbox port'], self.els['checkbox traffic_behavior']]
        chk_boxes = []
        for mc in mcs:
            set_ctn = self.page.be.text(ui_name=mc, section='Select Match Criteria').loc.find_element_by_xpath("..")
            chk_box = self.page.be.checkbox(section=set_ctn)
            chk_box.set(True)
            chk_boxes.append(chk_box)
        
        self.step.genStep('Set check box ACL as True and verify all check boxes set in last step are reset to false.')
        chk_box_acl = self.page.be.checkbox(section=self.page.be.text(ui_name=self.els['checkbox acl'], section='Select Match Criteria').loc.find_element_by_xpath(".."))
        chk_box_acl.set(True)
        for cb in chk_boxes:
            assert_false(cb.value)
            
        self.step.genStep('Set every check box above option ACL as true one by one and verify check box acl will be reset to false.')
        for cb in chk_boxes:
            cb.set(True)
            assert_false(chk_box_acl.value)
            chk_box_acl.set(True)
        
        self.step.genStep('Verify drop down list for "{}" is enabled.'.format(self.mc_name))
        sel_mc = self.page.be.select(section=self.input_ctn, ignore_hidden=True)
        assert_true(sel_mc.is_enabled())
        
        self.step.genStep('Click drop down list for this mc and verify all avialable values are showed.')
        web_all_values = sel_mc.options
        self.rest_all_values.sort()
        web_all_values.sort()
        assert_equal(self.rest_all_values, web_all_values)

        self.step.genStep('Select any one of them.')
        sel_mc.set(acl_names[0])
        self.sum_str1 = self.mc_name + ' ' + acl_names[0]
        
        self.verifyForSave('10', self.sum_str1)
        self.page.be.button(ui_name=self.els['button save']).click()
        
        self.step.genStep('Click button "Add Rule" to add another new rule.')
        self.page.be.button(ui_name=self.els['button add_rule']).click()
        
        self.step.genStep('Set "{}" as "{}".'.format(self.mc_name, acl_names[1]))
        self.openMcWin()
        self.page.be.checkbox(section=self.set_ctn).set(True)
        self.page.be.select(section=self.input_ctn, ignore_hidden=True).set(acl_names[1])
        self.sum_str2 = self.mc_name + ' ' + acl_names[1]
        
        self.verifyForSave('20', self.sum_str2)
        self.page.be.button(ui_name=self.els['button save']).click()
        
        self.step.genStep('Click button "Add Rule" to add the third one.')
        self.page.be.button(ui_name=self.els['button add_rule']).click()
        
        self.step.genStep('Set "{}" as "{}".'.format(self.mc_name, acl_names[2]))
        self.openMcWin()
        org_summary = self.page.be.icon(attr=self.els['icon summary_text'],num=2).text if self.els['text title'] != 'NAT Policies' else self.els['text def_mc_val1']
        self.page.be.checkbox(section=self.set_ctn).set(True)
        self.page.be.select(section=self.input_ctn, ignore_hidden=True).set(acl_names[2])
        self.sum_str3 = self.mc_name + ' ' + acl_names[2]
        
        self.verifyForSave('30', self.sum_str3)
        self.page.be.button(ui_name=self.els['button save']).click()
        
        self.step.genStep('Verify all values of "Match Criteria" for the three rule are showed correctly in rule table.')
        exp_vals = [self.sum_str1, self.sum_str2, self.sum_str3] + self.org_vals
        assert_true(assertRecordsEqual(exp_vals, [x[0] for x in self.page.tb.data(self.els['table cmn_match_criteria'])]))
        
        self.step.genStep('Click field "Match Criteria" to open MC window.')
        self.openMcWin()
        
        self.step.genStep('Set checkbox "{}" as False.'.format(self.mc_name))
        self.page.be.checkbox(section=self.set_ctn).set(False)
        
        self.step.genStep('Verify drop down list for "{}" is disabled.'.format(self.mc_name))
        select_mc = self.page.be.select(section=self.input_ctn, ignore_hidden=True)
        assert_false(select_mc.is_enabled())
        
        self.verifyForSave('30', org_summary)
        
        self.after()
        
    def tearDown(self):
        try:
            self.step.genStep('Delete all policies.')
            Sel().refresh()
            if self.els['text title'] == 'NAT Policies':
                self.page.waitWaitingDialogInvisiable()
                ctn_sec = self.page.be.icon(attr=self.els['icon ctn_sec']).xpath
                self.page.be.icon(attr=self.els['icon adv_btn'], section=ctn_sec).click(1)
            self.page.tb.delete()
            self.page.be.button(ui_name=self.els['button def_apply']).click(0.5)
            self.page.waitWaitingDialogInvisiable()
            self.restore()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
