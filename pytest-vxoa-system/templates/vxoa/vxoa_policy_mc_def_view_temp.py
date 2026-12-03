from api.common.apmgm_dependency import *

class VxoaPolicyMcDefViewTemp(object):
    """
    Steps of this template:
        Step 1: Verify field 'Match Criteria' of rule 65535 in default map1 is right and can't be edited.
        Step 2: Add a new map and verify field 'Match Criteria' of rule 65535 in this map is right and can't be edited.
        Step 3: Add a new rule to current map and verify default value of field 'Match Criteria' is right and can be edited.
        Step 4: Click this field.
        Step 5: Verify dialog 'Match Criteria' is popped out.
        Step 6: Verify close icon 'x' in left top conner is displayed and enabled.
        Step 7: Verify title 'Match Criteria' of this dialog is displayed.
        Step 8: Verify sub title "Select Match Criteria" of this dialog is displayed.
        Step 9: Verify option text "IP Intelligence" is displayed.
        Step 10: Verify checkbox for the option is enabled and value false.
        Step 11: Verify input box for this option is displayed and disabled.
        Step 12: Verify text "Source:Dest" is displayed.
        Step 13: Verify checkbox for this text is displayed, disabled and value is false.
        Step 14: Verify option text "Domain" is displayed.
        Step 15: Verify checkbox for the option is enabled and value false.
        Step 16: Verify input box for this option is displayed and disabled.
        Step 17: Verify text "Source:Dest" is displayed.
        Step 18: Verify checkbox for this text is displayed, disabled and value is false.
        Step 19: Verify option text "Geo Location" is displayed.
        Step 20: Verify checkbox for the option is enabled and value false.
        Step 21: Verify input box for this option is displayed and disabled.
        Step 22: Verify text "Source:Dest" is displayed.
        Step 23: Verify checkbox for this text is displayed, disabled and value is false.
        Step 24: Verify option text "Port" is displayed.
        Step 25: Verify checkbox for the option is enabled and value false.
        Step 26: Verify input box for this option is displayed and disabled.
        Step 27: Verify text "Source:Dest" is displayed.
        Step 28: Verify checkbox for this text is displayed, disabled and value is false.
        Step 29: Verify text "To filter ports, set Protocol to TCP or UDP" for port is displayed.
        Step 30: Verify option text "Application" is displayed.
        Step 31: Verify checkbox for the option is displayed, enabled and value false.
        Step 32: Verify drop down list for this option is displayed and disabled.
        Step 33: Verify option text "Protocol" is displayed.
        Step 34: Verify checkbox for the option is displayed, enabled and value false.
        Step 35: Verify drop down list for this option is displayed and disabled.
        Step 36: Verify option text "DSCP" is displayed.
        Step 37: Verify checkbox for the option is displayed, enabled and value false.
        Step 38: Verify drop down list for this option is displayed and disabled.
        Step 39: Verify option text "Interface" is displayed.
        Step 40: Verify checkbox for the option is displayed, enabled and value false.
        Step 41: Verify option text "IP/Subnet" is displayed.
        Step 42: Verify checkbox for the option is displayed, enabled and value false.
        Step 43: Verify text "Source" is displayed and input box for it is displayed and disabled.
        Step 44: Verify text "Dest" is displayed and input box for it is displayed and disabled.
        Step 45: Verify option text "ACL" is displayed.
        Step 46: Verify checkbox for the option is displayed, enabled and value false.
        Step 47: Verify text "No ACLs configured on this appliance" for option "ACL" is displayed.
        Step 48: Verify subtitle "Or Match Using ACL" is displayed.
        Step 49: Verify title "Summary" and text for it is right.
        Step 50: Verify buttons save and cancel are displayed and the status is right.
        Step 51: Delete all policies.
    author: bdong
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        #Define the page api instance
        self.page = None
        
    def before(self):
        self.step.genStep("Verify field 'Match Criteria' of rule 65535 in default map1 is right and can't be edited.")
        fd_mc = self.page.be.icon(attr=self.els['icon fd_mc'], section='65535', ignore_hidden=True, axes='following-sibling')
        assert_equal(fd_mc.text, self.els['text def_mc_val1'])
        assert_true('disabled' in fd_mc.attr_class)
        
        self.step.genStep("Add a new map and verify field 'Match Criteria' of rule 65535 in this map is right and can't be edited.")
        self.page.be.button(ui_name=self.els['button add_map']).click(1)
        self.page.be.inputbox(ui_name=self.els['inputbox map_name'], section=self.els['text dlg_title_create_map']).set(genRandomChar('alphabet', 8))
        self.page.be.button(ui_name=self.els['button add'], section=self.els['text dlg_title_create_map']).click()
        fd_mc = self.page.be.icon(attr=self.els['icon fd_mc'], section='65535', ignore_hidden=True, axes='following-sibling')
        assert_equal(fd_mc.text, self.els['text def_mc_val1'])
        assert_true('disabled' in fd_mc.attr_class)
        
        self.step.genStep("Add a new rule to current map and verify default value of field 'Match Criteria' is right and can be edited.")
        self.page.be.button(ui_name=self.els['button add_rule']).click()
        fd_mc = self.page.be.icon(attr=self.els['icon fd_mc'], ignore_hidden=True, axes='following-sibling')
        assert_equal(fd_mc.text, self.els['text def_mc_val1'])
        assert_false('disabled' in fd_mc.attr_class)
        
    
    def after(self):
        #Hook the 'after' method for adding additional operations after testing.
        pass

    def restore(self):
        pass
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.init()
    
    def vxoaPolicyMcDefViewTemp(self):
        self.before()
        
        self.step.genStep("Click this field.")
        self.page.tb.select(column=self.els['table cmn_match_criteria'], click=1)
        self.page.be.wait(60).until(self.page.be.ec.visibility_of_element_located(('id',self.els['icon match_editor'])))
        
        self.step.genStep("Verify dialog 'Match Criteria' is popped out.")
        whl_dlg = self.page.be.icon(attr=self.els['icon whole_mc_dlg'])
        assert_true(whl_dlg.is_displayed())
        
        self.step.genStep("Verify close icon 'x' in left top conner is displayed and enabled.")
        close_x = self.page.be.icon(attr=self.els['icon close_x'], section=whl_dlg.loc)
        assert_true(close_x.is_displayed() and close_x.is_enabled())
        
        self.step.genStep("Verify title 'Match Criteria' of this dialog is displayed.")
        assert_true(self.page.be.text(ui_name=self.els['text dlg_title_mc'], section=whl_dlg.loc).is_displayed())
        
        self.step.genStep('Verify sub title "{}" of this dialog is displayed.'.format(self.els['text smc']))
        assert_true(self.page.be.text(ui_name=self.els['text smc'], section=whl_dlg.loc).is_displayed())
        
        self.step.genStep('Click on "Others..." link to expand the match criterias.')
        div_section = self.page.be.icon(attr=self.els['icon match_editor'], comment='Match Criteria Dialog').loc
        expand_link = div_section.find_element_by_xpath('.//a[@class="widget_link"]')
        if expand_link.text == self.els['text others']: expand_link.click()
        
        sd_slts = [self.els['checkbox ip_itl'], self.els['checkbox domain'], self.els['checkbox geo_loc'], self.els['checkbox port']]
        for slt in sd_slts:
            self.step.genStep('Verify option text "{}" is displayed.'.format(slt))
            set_ctn = self.page.be.text(ui_name=slt, section='Select Match Criteria').loc.find_element_by_xpath("..")
            input_ctn = set_ctn.find_element_by_xpath('./parent::div').find_element_by_class_name('inputsContainer')
            assert_true(self.page.be.text(ui_name=slt, section=set_ctn).is_displayed())
            self.step.genStep('Verify checkbox for the option is enabled and value false.')
            slt_ckb = self.page.be.checkbox(section=set_ctn)
            assert_true(slt_ckb.is_displayed())
            assert_true(slt_ckb.is_enabled())
            assert_false(slt_ckb.value)
            self.step.genStep('Verify input box for this option is displayed and disabled.')
            opt_ipb = self.page.be.inputbox(section=input_ctn, num=3)
            assert_true(opt_ipb.is_displayed())
            assert_false(opt_ipb.is_enabled())
            self.step.genStep('Verify text "{}" is displayed.'.format(self.els['text src_dst']))
            assert_true(self.page.be.text(ui_name=self.els['text src_dst'], section=input_ctn).is_displayed())
            self.step.genStep('Verify checkbox for this text is displayed, disabled and value is false.')
            sd_ckb = self.page.be.checkbox(section=input_ctn)
            assert_true(sd_ckb.is_displayed())
            assert_false(sd_ckb.is_enabled())
            assert_false(sd_ckb.value)
        
        sd_slts2 = [self.els['checkbox ip_sub']]
        for slt in sd_slts2:
            self.step.genStep('Verify option text "{}" is displayed.'.format(slt))
            set_ctn = self.page.be.text(ui_name=slt, section='Select Match Criteria').loc.find_element_by_xpath("..")
            input_ctn = set_ctn.find_element_by_xpath('./parent::div').find_element_by_class_name('inputsContainer')
            assert_true(self.page.be.text(ui_name=slt, section=set_ctn).is_displayed())
            self.step.genStep('Verify checkbox for the option is enabled and value false.')
            slt_ckb = self.page.be.checkbox(section=set_ctn)
            assert_true(slt_ckb.is_displayed())
            assert_true(slt_ckb.is_enabled())
            assert_false(slt_ckb.value)
            self.step.genStep('Verify text "{}" is displayed.'.format(self.els['text src_dst']))
            assert_true(self.page.be.text(ui_name=self.els['text src_dst'], section=input_ctn).is_displayed())
            self.step.genStep('Verify checkbox for this text is displayed, disabled and value is false.')
            sd_ckb = self.page.be.checkbox(section=input_ctn)
            assert_true(sd_ckb.is_displayed())
            assert_false(sd_ckb.is_enabled())
            
        nml_slts = [self.els['checkbox protocol'], self.els['checkbox dscp']]
        for slt in nml_slts:
            self.step.genStep('Verify option text "{}" is displayed.'.format(slt))
            set_ctn = self.page.be.text(ui_name=slt, section='Select Match Criteria').loc.find_element_by_xpath("..")
            input_ctn = set_ctn.find_element_by_xpath('./parent::div').find_element_by_class_name('inputsContainer')
            assert_true(self.page.be.text(ui_name=slt, section=set_ctn).is_displayed())
            value = False
            self.step.genStep('Verify checkbox for the option is displayed, enabled and value %s.' % value)
            slt_ckb = self.page.be.checkbox(section=set_ctn)
            assert_true(slt_ckb.is_displayed())
            assert_true(slt_ckb.is_enabled())
            assert_equal(slt_ckb.value, value)
            self.step.genStep('Verify drop down list for this option is displayed and %s.' % ('enabled' if value else 'disabled'))
            opt_slt = self.page.be.select(section=input_ctn)
            assert_true(opt_slt.is_displayed())
            assert_equal(opt_slt.is_enabled(), value)
        
        other_opts = [self.els['checkbox intf'], self.els['checkbox ip_sub'], self.els['checkbox app_grp'], self.els['checkbox app']] + ([self.els['checkbox acl']] if self.els['text title'] != 'Access Lists' else [])
        for opt in other_opts:
            self.step.genStep('Verify option text "{}" is displayed.'.format(opt))
            set_ctn = self.page.be.text(ui_name=opt, section='Select Match Criteria').loc.find_element_by_xpath("..")
            input_ctn = set_ctn.find_element_by_xpath('./parent::div').find_element_by_class_name('inputsContainer')
            assert_true(self.page.be.text(ui_name=opt, section=set_ctn).is_displayed())
            self.step.genStep('Verify checkbox for the option is displayed, enabled and value false.')
            opt_ckb = self.page.be.checkbox(section=set_ctn)
            assert_true(opt_ckb.is_displayed())
            assert_true(opt_ckb.is_enabled())
            assert_false(opt_ckb.value)
            if opt in [self.els['checkbox intf'], self.els['checkbox app_grp'], self.els['checkbox app']]:
                opt_ipb = self.page.be.inputbox(section=input_ctn)
                assert_true(opt_ipb.is_displayed())
                assert_false(opt_ipb.is_enabled())
            if opt == self.els['checkbox acl']:
                self.step.genStep('Verify text "{}" for option "{}" is displayed.'.format(self.els['text val_msg_acl'], self.els['checkbox acl']))
                assert_true(self.page.be.text(ui_name=self.els['text val_msg_acl'], section=input_ctn).is_displayed())
        
        if self.els['text title'] != 'Access Lists':
            self.step.genStep('Verify subtitle "{}" is displayed.'.format(self.els['text mua'])) 
            assert_true(self.page.be.text(ui_name=self.els['text mua'], section=whl_dlg.loc).is_displayed())
        
        self.step.genStep('Verify title "Summary" and text for it is right.')
        sum_text = self.els['text def_mc_val1']
        assert_true(self.page.be.text(ui_name=self.els['text dlg_title_sum'], section=whl_dlg.loc).is_displayed())
        assert_equal(self.page.be.icon(attr=self.els['icon summary_text'], num=2, section=whl_dlg.loc).text, sum_text)
        
        self.step.genStep('Verify buttons save and cancel are displayed and the status is right.')
        btn_save = self.page.be.button(ui_name=self.els['button save'], section=whl_dlg.loc)
        btn_cancel = self.page.be.button(ui_name=self.els['button cancel'], section=whl_dlg.loc)
        assert_true(btn_save.is_displayed() and btn_save.is_enabled())
        assert_true(btn_cancel.is_displayed() and btn_cancel.is_enabled())
        
        self.after()
        
    def tearDown(self):
        try:
            self.step.genStep('Restore every thing.')
            Sel().refresh()
            self.restore()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
