from api.common.apmgm_dependency import *
from selenium.webdriver.common.keys import Keys

class VxoaPolicyMcIpbTemp(object):
    """
    Steps of this template:
        Step 1: Click button "Add Rule" to add a new rule.
        Step 2: Click field "Match Criteria" to open MC window.
        Step 3: Set checkbox for "Interface" as true.
        Step 4: Verify input box for "Interface" is enabled.
        Step 5: Verify default text in this input box is "Type to select".
        Step 6: Click input box for this mc and verify all avialable values are showed and every one can be selected.
        Step 7: Input some string for this input box.
        Step 8: Verify summary text is right.
        Step 9: Click save button.
        Step 10: Verify field of "Match Criteria" for this rule is right.
        Step 11: Click apply button and verify successful message is showed.
        Step 12: Reopen MC window and verify all MC setting is right through checking web UI.
        Step 13: Verify all MC setting is right through checking Rest URL.
        Step 14: Click button "Add Rule" to add another new rule.
        Step 15: Set "Interface" as "lan2.native".
        Step 16: Verify summary text is right.
        Step 17: Click save button.
        Step 18: Verify field of "Match Criteria" for this rule is right.
        Step 19: Click apply button and verify successful message is showed.
        Step 20: Reopen MC window and verify all MC setting is right through checking web UI.
        Step 21: Verify all MC setting is right through checking Rest URL.
        Step 22: Click button "Add Rule" to add the third one.
        Step 23: Set "Interface" as "lan0.any".
        Step 24: Verify summary text is right.
        Step 25: Click save button.
        Step 26: Verify field of "Match Criteria" for this rule is right.
        Step 27: Click apply button and verify successful message is showed.
        Step 28: Reopen MC window and verify all MC setting is right through checking web UI.
        Step 29: Verify all MC setting is right through checking Rest URL.
        Step 30: Set checkbox "Interface" as False.
        Step 31: Verify input box for "Interface" is disabled.
        Step 32: Verify summary text is right.
        Step 33: Click save button.
        Step 34: Verify field of "Match Criteria" for this rule is right.
        Step 35: Click apply button and verify successful message is showed.
        Step 36: Reopen MC window and verify all MC setting is right through checking web UI.
        Step 37: Verify all MC setting is right through checking Rest URL.
        Step 38: Verify all Match Criteria for the three rule are showed correctly.
        Step 39: Delete all policies.
    author: bdong
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        #Define the page api instance
        self.page = None
        self.mc_name = None
        self.filter_str = None
        self.rest_mc = None
        self.org_vals = None
        self.val_msg  = None
        self.random_values = None
        
    def before(self):
        self.step.genStep('Click button "Add Rule" to add a new rule.')
        self.page.tb.delete()
        self.page.be.button(ui_name=self.els['button add_rule']).click()
    
    def after(self):
        #Hook the 'after' method for adding additional operations after testing.
        pass

    def restore(self):
        #Hook the 'restore' method for restoring custom settings in tearDown.
        pass
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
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
        if self.rest_mc == 'Interface 5':
            self.rest_mc = 'Interface Data'
        elif self.rest_mc == 'Interface 4':
            self.rest_mc = 'Interface Voice'
        
    def getAvailableDropDownValues(self, drop_down_list):
        ddl = drop_down_list.loc
        values = []
        i = 0
        while True:
            ddl.send_keys(Keys.ARROW_DOWN)
            values.append(drop_down_list.value)
            if len(values) != 1 and values[0] == values[-1]:
                break
            i += 1
            if i > 20:
                break
        ddl.send_keys(Keys.ENTER)
        return values[:-1]
    
    def verifyDropDownValues(self, web_all_values, key_str):
        for str_shown in web_all_values:
            assert_true(key_str.lower() in str_shown.lower())
        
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
    
    def vxoaPolicyMcIpbTemp(self):
        self.before()
        
        self.step.genStep('Click field "Match Criteria" to open MC window.')
        self.openMcWin()
        org_summary = self.page.be.icon(attr=self.els['icon summary_text'],num=2).text
        
        self.step.genStep('Set checkbox for "{}" as true.'.format(self.mc_name))
        self.page.be.checkbox(section=self.set_ctn).set(True)
        
        self.step.genStep('Verify input box for "{}" is enabled.'.format(self.mc_name))
        ipb_mc = self.page.be.inputbox(section=self.input_ctn, ignore_hidden=True)
        assert_true(ipb_mc.is_enabled())
        
        self.step.genStep('Verify default text in this input box is "{}".'.format(self.val_msg))
        assert_equal(self.val_msg, ipb_mc.loc.get_attribute('placeholder'))
        
        if self.filter_str != None:
            for key_str in self.filter_str:
                self.step.genStep('Input string "{}" and verify relevant options are shown.'.format(key_str))
                ipb_mc.set(key_str)
                time.sleep(2)
                rele_values = self.getAvailableDropDownValues(ipb_mc)
                self.verifyDropDownValues(rele_values, key_str)

        self.step.genStep('Input some string for this input box.')
        ipb_mc.set(self.random_values[0])
        ipb_mc.loc.send_keys(Keys.ENTER)
        if self.random_values[0] == 'any' or self.random_values[0] == 'any.any':
            self.sum_str1 = org_summary
        else:
            self.sum_str1 = self.mc_name + ' ' + self.random_values[0]

        self.verifyForSave('10', self.sum_str1)
        self.page.be.button(ui_name=self.els['button save']).click()
        
        self.step.genStep('Click button "Add Rule" to add another new rule.')
        self.page.be.button(ui_name=self.els['button add_rule']).click()
        
        self.step.genStep('Set "{}" as "{}".'.format(self.mc_name, self.random_values[1]))
        self.openMcWin()
        self.page.be.checkbox(section=self.set_ctn).set(True)
        ipb_mc = self.page.be.inputbox(section=self.input_ctn, ignore_hidden=True)
        ipb_mc.set(self.random_values[1])
        ipb_mc.loc.send_keys(Keys.ENTER)
        if self.random_values[1] == 'any' or self.random_values[1] == 'any.any':
            self.sum_str2 = org_summary
        else:
            self.sum_str2 = self.mc_name + ' ' + self.random_values[1]
        
        self.verifyForSave('20', self.sum_str2)
        self.page.be.button(ui_name=self.els['button save']).click()
        
        self.step.genStep('Click button "Add Rule" to add the third one.')
        self.page.be.button(ui_name=self.els['button add_rule']).click()
        
        self.step.genStep('Set "{}" as "{}".'.format(self.mc_name, self.random_values[2]))
        self.openMcWin()
        self.page.be.checkbox(section=self.set_ctn).set(True)
        ipb_mc = self.page.be.inputbox(section=self.input_ctn, ignore_hidden=True)
        ipb_mc.set(self.random_values[2])
        ipb_mc.loc.send_keys(Keys.ENTER)
        if self.random_values[2] == 'any' or self.random_values[2] == 'any.any':
            self.sum_str3 = org_summary
        else:
            self.sum_str3 = self.mc_name + ' ' + self.random_values[2]
        
        self.verifyForSave('30', self.sum_str3)
        
        self.step.genStep('Set checkbox "{}" as False.'.format(self.mc_name))
        self.page.be.checkbox(section=self.set_ctn).set(False)
        
        self.step.genStep('Verify input box for "{}" is disabled.'.format(self.mc_name))
        ipb_mc = self.page.be.inputbox(section=self.input_ctn, ignore_hidden=True)
        assert_false(ipb_mc.is_enabled())
        
        self.verifyForSave('30', org_summary)
        self.page.be.button(ui_name=self.els['button save']).click()
        
        self.step.genStep('Verify all Match Criteria for the three rule are showed correctly.')
        exp_vals = [self.sum_str1, self.sum_str2, org_summary] + self.org_vals
        assert_true(assertRecordsEqual(exp_vals, [x[0] for x in self.page.tb.data(self.els['table cmn_match_criteria'])]))
        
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
