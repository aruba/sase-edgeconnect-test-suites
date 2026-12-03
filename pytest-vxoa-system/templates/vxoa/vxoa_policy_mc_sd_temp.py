from api.common.apmgm_dependency import *
from selenium.webdriver.common.keys import Keys

class VxoaPolicyMcSdTemp(object):
    """
    Steps of this template(Use Domain as example):
    Step 1: Click button "Add Rule" to add a new rule.
    Step 2: Click field "Match Criteria" to open MC window.
    Step 3: Set checkbox for "Domain" as true.
    Step 4: Verify input box for "Domain" is enabled.
    Step 5: Verify default text in this input box is "DNS to match. Use '*' in the beginning or end to match anything".
    Step 6: Verify check box of "Source:Dest" for "Domain" is enabled.
    Step 7: Click input box for this mc and verify all avialable values are showed and every one can be selected.
    Step 8: Set checkbox "Source:Dest" as true.
    Step 9: Verify two inputboxes for "Source" and "Dest" are showed.
    Step 10: Click input box for source and verify all avialable values are showed and every one can be selected.
    Step 11: Click input box for dest and verify all avialable values are showed and every one can be selected.
    Step 12: Input some string for source and dest.
    Step 13: Verify summary text is right.
    Step 14: Click save button.
    Step 15: Verify field of "Match Criteria" for this rule is right.
    Step 16: Click apply button and verify successful message is showed.
    Step 17: Reopen MC window and verify all MC setting is right through checking web UI.
    Step 18: Verify all MC setting is right through checking Rest URL.
    Step 19: Set checkbox "Source:Dest" as False.
    Step 20: Verify input boxes for source and destination are concealed, for either is showed.
    Step 21: Input some string for this input box.
    Step 22: Verify summary text is right.
    Step 23: Click save button.
    Step 24: Verify field of "Match Criteria" for this rule is right.
    Step 25: Click apply button and verify successful message is showed.
    Step 26: Reopen MC window and verify all MC setting is right through checking web UI.
    Step 27: Verify all MC setting is right through checking Rest URL.
    Step 28: Set checkbox "Domain" as False.
    Step 29: Verify input box for "Domain" is disabled.
    Step 30: Verify check box of "Source:Dest" for "Domain" is disabled.
    Step 31: Verify summary text is right.
    Step 32: Click save button.
    Step 33: Verify field of "Match Criteria" for this rule is right.
    Step 34: Click apply button and verify successful message is showed.
    Step 35: Reopen MC window and verify all MC setting is right through checking web UI.
    Step 36: Verify all MC setting is right through checking Rest URL.
    Step 37: Retore every thing.
    author: bdong
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        #Define the page api instance
        self.page = None
        self.mc_name = None
        self.filter_str = None
        self.random_value = None
        self.rest_mc = None
        self.val_msg  = None
        
    def before(self):
        self.step.genStep('Click button "Add Rule" to add a new rule.')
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
        self.set_ctn = self.page.be.text(ui_name=self.mc_name).loc.find_element_by_xpath("..")
        self.input_ctn = self.set_ctn.find_element_by_xpath('./parent::div').find_element_by_class_name('inputsContainer')
        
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
            if i == 12:
                break
        ddl.send_keys(Keys.ENTER)
        return values[:-1]
        
    def getRestMc(self):
        rest_data = self.page.parseRest(applianceGet(self.page.rest))['map1']
        self.rest_mc = rest_data[0][1]
        
    def verifyForSave(self):
        self.step.genStep('Verify summary text is right.')
        assert_equal(self.sum_str, self.page.be.icon(attr=self.els['icon summary_text'],num=2).text)
        
        self.step.genStep('Click save button.')
        self.page.be.button(ui_name=self.els['button save']).click()
        
        if self.els['text title'] != 'NAT Policies':
            self.step.genStep('Verify field of "{}" for this rule is right.'.format(self.els['table cmn_match_criteria']))
            assert_equal(self.sum_str, self.page.tb.data(self.els['table cmn_match_criteria'])[0][0])
        
        self.step.genStep('Click apply button and verify successful message is showed.')
        self.page.be.button(ui_name=self.els['button apply']).click()
        self.page.waitWaitingDialogInvisiable()
        apply_msg = self.page.be.icon(attr=self.els['icon apply_msg'])
        assert_true(apply_msg.is_displayed())
        assert_equal(self.els['text apply_success_msg'], apply_msg.text)
        
        self.step.genStep('Reopen MC window and verify all MC setting is right through checking web UI.')
        self.openMcWin()
        assert_equal(self.sum_str, self.page.be.icon(attr=self.els['icon summary_text'],num=2).text)
        
        self.step.genStep('Verify all MC setting is right through checking Rest URL.')
        self.getRestMc()
        assert_equal(self.sum_str, self.rest_mc)
    
    def verifyDropDownValues(self, web_all_values, key_str):
        for str_shown in web_all_values:
            assert_true(key_str.lower() in str_shown.lower())
    
    def vxoaPolicyMcSdTemp(self):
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
        
        self.step.genStep('Verify check box of "Source:Dest" for "{}" is enabled.'.format(self.mc_name))
        ckb_sd = self.page.be.checkbox(section=self.input_ctn)
        assert_true(ckb_sd.is_enabled())
        
        if self.filter_str != None:
            for key_str in self.filter_str:
                self.step.genStep('Input string "{}" and verify relevant options are shown.'.format(key_str))
                ipb_mc.set(key_str)
                time.sleep(3)
                rele_values = self.getAvailableDropDownValues(ipb_mc)
                self.verifyDropDownValues(rele_values, key_str)
        
        self.step.genStep('Set checkbox "Source:Dest" as true.')
        ckb_sd.set(True)
        
        self.step.genStep('Verify two inputboxes for "Source" and "Dest" are showed.')
        ipb_src = self.page.be.inputbox(ui_name=self.els['inputbox cmn_source'], section=self.input_ctn)
        ipb_dst = self.page.be.inputbox(ui_name=self.els['inputbox cmn_dst'], section=self.input_ctn)
        assert_true(ipb_src.is_enabled())
        assert_true(ipb_dst.is_enabled())
        
        if self.filter_str != None:
            for key_str in self.filter_str:
                self.step.genStep('Input string "{}" to source and verify relevant options are shown.'.format(key_str))
                ipb_src.set(key_str)
                rele_values = self.getAvailableDropDownValues(ipb_src)
                self.verifyDropDownValues(rele_values, key_str)
        
        if self.filter_str != None:
            for key_str in self.filter_str:
                self.step.genStep('Input string "{}" to dest and verify relevant options are shown.'.format(key_str))
                ipb_dst.set(key_str)
                rele_values = self.getAvailableDropDownValues(ipb_dst)
                self.verifyDropDownValues(rele_values, key_str)
        
        self.step.genStep('Input some string for source and dest.')
        self.genRandomInputValue()
        ipb_src.set(self.random_value)
        src_svr = self.random_value
        if self.mc_name == self.els['checkbox geo_loc']:
            self.sum_str = self.els['inputbox cmn_source'] + ' Location ' + self.random_value
        elif self.mc_name == self.els['checkbox port']:
            self.sum_str = self.els['inputbox cmn_source'] + ' ' + self.mc_name + ' ' + str(self.random_value)
        else:
            self.sum_str = self.els['inputbox cmn_source'] + ' ' + self.mc_name + ' ' + self.random_value
        self.genRandomInputValue()
        ipb_dst.set(self.random_value)
        ipb_dst.loc.send_keys(Keys.ENTER)
        if self.mc_name == self.els['checkbox geo_loc']:
            self.sum_str +=  ',  ' + self.els['inputbox cmn_dst'] + ' Location ' + self.random_value
        elif self.mc_name == self.els['checkbox port']:
            self.sum_str +=  ',  Destination ' + self.mc_name + ' ' + str(self.random_value)
        else:
            self.sum_str +=  ',  ' + self.els['inputbox cmn_dst'] + ' ' + self.mc_name + ' ' + str(self.random_value)
        
        self.verifyForSave()
        
        self.step.genStep('Set checkbox "Source:Dest" as False.')
        ckb_sd = self.page.be.checkbox(section=self.input_ctn)
        ipb_src = self.page.be.inputbox(ui_name=self.els['inputbox cmn_source'], section=self.input_ctn)
        ipb_dst = self.page.be.inputbox(ui_name=self.els['inputbox cmn_dst'], section=self.input_ctn)
        ckb_sd.set(False)
        
        self.step.genStep('Verify input boxes for source and destination are concealed, for either is showed.')
        assert_false(ipb_src.is_displayed())
        assert_false(ipb_dst.is_displayed())
        ipb_mc = self.page.be.inputbox(section=self.input_ctn, ignore_hidden=True)
        assert_true(ipb_mc.is_enabled())
        
        self.step.genStep('Input some string for this input box.')
        self.genRandomInputValue()
        ipb_mc.set(self.random_value)
        ipb_mc.loc.send_keys(Keys.ENTER)
        if self.mc_name == self.els['checkbox geo_loc']:
            self.sum_str = 'Location ' + self.random_value
        elif self.mc_name == self.els['checkbox port']:
            self.sum_str = self.mc_name + ' ' + str(self.random_value)
        else:
            self.sum_str = self.mc_name + ' ' + self.random_value
        
        self.verifyForSave()
        
        self.step.genStep('Set checkbox "{}" as False.'.format(self.mc_name))
        self.page.be.checkbox(section=self.set_ctn).set(False)
        
        self.step.genStep('Verify input box for "{}" is disabled.'.format(self.mc_name))
        ipb_mc = self.page.be.inputbox(section=self.input_ctn, ignore_hidden=True)
        assert_false(ipb_mc.is_enabled())
        
        self.step.genStep('Verify check box of "Source:Dest" for "{}" is disabled.'.format(self.mc_name))
        ckb_sd = self.page.be.checkbox(section=self.input_ctn)
        assert_false(ckb_sd.is_enabled())
        
        self.sum_str = org_summary
        self.verifyForSave()
        self.page.be.button(ui_name=self.els['button save']).click()
        
        self.after()
        
    def tearDown(self):
        try:
            self.step.genStep('Restore everything.')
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
