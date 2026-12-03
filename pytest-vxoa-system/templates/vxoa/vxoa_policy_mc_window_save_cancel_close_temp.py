import lab_credentials
from api.common.apmgm_dependency import *
from selenium.webdriver.common.keys import Keys

class VxoaPolicyMcWindowSaveCancelCloseTemp(object):
    """
    Steps of this template:
    1. Add a Route/QoS/Optimation/ACL rule.
    2. Click field "Match Criteria" to open window "Match Criteria". 
    3. Click icon "X".
    4. Verify window can be closed.
    5. Reopen this window and change all settings except acl.
    6. Click cancel.
    7. Verify window is closed and value about MC is not changed.
    8. Reopen MC window.
    9. Verify all setting is not changed.
    10. Change all settings except acl.
    11. Save it.
    12. Verify the window is closed and value about match criteria is right.
    13. Reopen MC window.
    14. Verify all setting is right.
    15. Change all settings except acl and click button cancel.
    16. Verify window is closed and value about MC is same as one that saved.
    17. Repeat steps from 2 to 16 for acl. Note: ACL doesn't contain acl match criteria.
    author: yizhang
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        #Define the page api instance
        self.page = None
        
    def before(self):
        #Hook the 'before' method for adding additional operations before testing.
        self.step.genStep('Add ACLs.')
        self.acl = Acl()
        self.acl_names = []
        for i in range(5):
            self.acl_name = genRandomChar('alphabet', 8)
            self.acl.be.button(ui_name=self.acl.el['button def_add_acl']).click(1)
            self.acl.be.inputbox(ui_name=self.acl.el['inputbox acl_name'], ignore_hidden=True).set(self.acl_name)
            self.acl.be.button(ui_name=self.acl.el['button add']).click(1)
            self.step.genStep('Click button "Add Rule" to add a new rule.')
            self.acl.be.button(ui_name=self.els['button add_rule']).click()
            self.acl_names.append(self.acl_name)
        self.acl.be.button(ui_name=self.els['button apply']).click()
        self.acl.waitWaitingDialogInvisiable()
        self.page.menu.select()
        self.step.genStep("Add a rule.")
        self.page.tb.delete()
        self.page.be.button(ui_name=self.els['button def_add_entry']).click(1)
    
    def after(self):
        #Hook the 'after' method for adding additional operations after testing.
        pass

    def restore(self):
        #Hook the 'restore' method for restoring custom settings in tearDown.
        self.acl.menu.select()
        self.acl.delAllACLs()
        
    def openMcWin(self):
        self.page.tb.select(column=self.els['table cmn_match_criteria'], click=1)
        self.page.be.wait(60).until(self.page.be.ec.visibility_of_element_located(('id',self.els['icon match_editor'])))
        time.sleep(1)
        self.div_section = self.page.be.icon(attr=self.els['icon match_editor'], comment='Match Criteria Dialog').loc
        expand_link = self.div_section.find_element_by_xpath('.//a[@class="widget_link"]')
        if expand_link.text == 'Others...': expand_link.click()
    
    def collapseDlg(self):
        mc_text = self.div_section.find_element_by_class_name('optional')
        mc_text.click()
    
    def setMc(self, mc):
        self.step.genStep('Set checkbox for "{}" as True.'.format(mc))
        self.set_ctn = self.page.be.text(ui_name=mc, section=self.div_section).loc.find_element_by_xpath("..")
        self.input_ctn = self.set_ctn.find_element_by_xpath('./parent::div').find_element_by_class_name('inputsContainer')
        self.page.be.checkbox(section=self.set_ctn).set(True)
        
        # IP Intelligence, Domain, Geo Location
        if mc in [self.els['checkbox mc_ip_itl'], self.els['checkbox mc_domain'], self.els['checkbox mc_geo_loc']]:
            self.step.genInfo('Set checkbox "Source:Dest" as True.')
            self.page.be.checkbox(section=self.input_ctn).set(True)
            self.step.genInfo('Input random values for source and dest.')
            ipb_src = self.page.be.inputbox(ui_name=self.els['inputbox cmn_source'], section=self.input_ctn)
            ipb_src.set('')
            ipb_dst = self.page.be.inputbox(ui_name=self.els['inputbox cmn_dst'], section=self.input_ctn)
            ipb_dst.set('')
            for ipb in [ipb_src, ipb_dst]:
                time.sleep(3)
                ipb_vals = self.getAvailableDropDownValues(ipb)
                time.sleep(5)
                self.random_value = random.choice(ipb_vals)
                time.sleep(3)
                ipb.set(self.random_value)
                ipb.loc.send_keys(Keys.ENTER)
                prefix = self.els['inputbox cmn_source'] if ipb == ipb_src else self.els['inputbox cmn_dst']
                if mc == self.els['checkbox geo_loc']:
                    self.sum_str.append(prefix + ' Location ' + self.random_value)
                else:
                    self.sum_str.append(prefix + ' ' + mc + ' ' + self.random_value)
                self.collapseDlg()
                
        # Protocol, DSCP
        elif mc in [self.els['checkbox mc_protocol'], self.els['checkbox mc_dscp']]:
            self.step.genInfo("Select a random value.")
            ipb_mc = self.page.be.select(section=self.input_ctn, ignore_hidden=True)
            ipb_mc_options = ipb_mc.options
            if 'any' in ipb_mc_options: ipb_mc_options.remove('any')
            self.random_value = random.choice(ipb_mc_options)
            ipb_mc.set(self.random_value)
            self.sum_str.append(mc + ' ' + self.random_value)
        
        # Port
        elif mc in [self.els['checkbox mc_port']]:
            self.page.be.checkbox(section=self.input_ctn).set(True)
            ipb_src = self.page.be.inputbox(ui_name=self.els['inputbox cmn_source'], section=self.input_ctn)
            ipb_dst = self.page.be.inputbox(ui_name=self.els['inputbox cmn_dst'], section=self.input_ctn)
            ipb_src_val = str(random.randint(1025, 65535))
            ipb_dst_val = str(random.randint(1025, 65535))
            ipb_src.set(ipb_src_val)
            ipb_dst.set(ipb_dst_val)
            ipb_dst.loc.send_keys(Keys.ENTER)
            self.sum_str.append('Source ' + mc + ' ' + ipb_src_val)
            self.sum_str.append('Destination ' + mc + ' ' + ipb_dst_val)
        
        # Interface, Application, Application Group
        elif mc in [self.els['checkbox mc_intf'], self.els['checkbox mc_app'], self.els['checkbox mc_app_grp']]:
            ipb_mc = self.page.be.inputbox(section=self.input_ctn, ignore_hidden=True)
            if mc == self.els['checkbox mc_intf']:
                ipb_mc_vals = ['lan0', 'lan1']
            elif mc == self.els['checkbox mc_app']:
                tmpData = applianceGet(RestURL.APP_DEFINITION_PORT_PROTOCOL_GET)
                ipb_mc_vals = [x[2] for x in tmpData]
            elif mc == self.els['checkbox mc_app_grp']:
                ipb_mc_vals = list(applianceGet(RestURL.APPLICATION_TAGS).keys())
            self.random_value = random.choice(ipb_mc_vals)
            ipb_mc.set(self.random_value)
            ipb_mc.loc.send_keys(Keys.ENTER)
            self.sum_str.append(mc + ' ' + self.random_value)
        
        # IP/Subnet
        elif mc in [self.els['checkbox mc_ip_sub']]:
            self.page.be.checkbox(section=self.input_ctn).set(True)
            ipb_src = self.page.be.inputbox(section=self.input_ctn, num=1)
            ipb_dst = self.page.be.inputbox(section=self.input_ctn, num=2)
            ipb_src.set((lab_credentials.get('ip_3021') + '/16'))
            self.sum_str.append(self.els['inputbox cmn_source'] + ' ' + mc + (' ' + lab_credentials.get('ip_3021') + '/16'))
            ipb_dst.set((lab_credentials.get('ip_3034') + '/24'))
            ipb_dst.loc.send_keys(Keys.ENTER)
            self.sum_str.append(self.els['inputbox cmn_dst'] + ' ' + mc + (' ' + lab_credentials.get('ip_3034') + '/24'))
        
        # ACL
        elif mc in [self.els['checkbox mc_acl']]:
            ipb_mc = self.page.be.select(section=self.input_ctn, ignore_hidden=True)
            self.random_value = random.choice(self.acl_names)
            ipb_mc.set(self.random_value)
            self.sum_str.append(mc + ' ' + self.random_value)
        
        else:
            pass
        
        time.sleep(3)
        
    def changeSettings(self, mcs):
        self.sum_str = []
        for mc in mcs: self.setMc(mc)
            
    def getAvailableDropDownValues(self, drop_down_list):
        ddl = drop_down_list.loc
        values = []
        ddl.clear()
        i = 0
        while True:
            ddl.send_keys(Keys.ARROW_DOWN)
            values.append(drop_down_list.value)
            if len(values) != 1 and values[0] == values[-1]:
                break
            i += 1
            if i == 5:
                break
        ddl.send_keys(Keys.ESCAPE)
        return values[:-2]
    
    def verifySaveCancel(self):
        self.step.genStep("Reopen this window and change these settings: %s." % self.mcs)
        self.openMcWin()
        self.changeSettings(self.mcs)
        
        self.step.genStep("Click cancel.")
        self.page.be.button(ui_name=self.els['button cancel'], section=self.page.be.icon(attr=self.els['icon match_editor']).loc.find_element_by_xpath('./parent::*/parent::*//*[@class="ui-dialog-buttonset"]')).click(0.5)
        
        self.step.genStep("Verify window is closed.")
        assert_false(self.page.be.icon(attr=self.els['icon match_editor']).is_existed())
        
        self.step.genStep("Reopen MC window.")
        self.openMcWin()
        
        self.step.genStep("Verify all setting is not changed.")
        self.exp_sum_label_me = self.org_summary
        self.act_sum_label_me = self.page.be.icon(attr=self.els['icon summary_text'],num=2).text
        self.step.genInfo("Exp: %s, act: %s." % (self.exp_sum_label_me, self.act_sum_label_me))
        assert_equal(self.exp_sum_label_me, self.act_sum_label_me)
        
        self.step.genStep("Change all settings except acl if any.")
        self.changeSettings(self.mcs)
        self.exp1_sum_str = self.sum_str
        self.act1_sum_label = self.page.be.icon(attr=self.els['icon summary_text'],num=2).text
        self.act1_sum_str = re.split(r',\s*', self.act1_sum_label)
        
        self.step.genStep("Save it.")
        self.page.be.button(ui_name=self.els['button save'], section=self.page.be.icon(attr=self.els['icon match_editor']).loc.find_element_by_xpath('./parent::*/parent::*//*[@class="ui-dialog-buttonset"]')).click(0.5)
        
        self.step.genStep("Verify the window is closed and value about match criteria is right.")
        assert_false(self.page.be.icon(attr=self.els['icon match_editor']).is_existed())
        self.step.genInfo("Exp: %s, act: %s." % (self.exp1_sum_str, self.act1_sum_str))
        assert_equal(sorted(self.exp1_sum_str), sorted(self.act1_sum_str))
        
        self.step.genStep("Reopen MC window.")
        self.openMcWin()
        
        self.step.genStep("Verify all setting is right.")
        self.act2_sum_label = self.page.be.icon(attr=self.els['icon summary_text'],num=2).text
        self.step.genInfo("Exp: %s, act: %s." % (self.act1_sum_label, self.act2_sum_label))
        assert_equal(self.act1_sum_label, self.act2_sum_label)
        
        self.step.genStep("Change these settings: %s and click button cancel." % self.mcs)
        self.changeSettings(self.mcs)
        self.page.be.button(ui_name=self.els['button cancel'], section=self.page.be.icon(attr=self.els['icon match_editor']).loc.find_element_by_xpath('./parent::*/parent::*//*[@class="ui-dialog-buttonset"]')).click(0.5)
        
        self.step.genStep("Verify window is closed.")
        assert_false(self.page.be.icon(attr=self.els['icon match_editor']).is_existed())
        
        self.step.genStep("Reopen MC window.")
        self.openMcWin()
        
        self.step.genStep("Verify MC is same as one that saved.")
        self.act3_sum_label = self.page.be.icon(attr=self.els['icon summary_text'],num=2).text
        self.page.be.button(ui_name=self.els['button cancel'], section=self.page.be.icon(attr=self.els['icon match_editor']).loc.find_element_by_xpath('./parent::*/parent::*//*[@class="ui-dialog-buttonset"]')).click(0.5)
        self.step.genInfo("Exp: %s, act: %s." % (self.act1_sum_label, self.act3_sum_label))
        assert_equal(self.act1_sum_label, self.act3_sum_label)
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.init()
        self.els = dict(list(self.page.el.items()) + list(self.page.ens.items()) + list(self.page.be.el['common_element'].items()))
        self.mcs = [self.els['checkbox mc_ip_itl'], self.els['checkbox mc_domain'], self.els['checkbox mc_geo_loc'], self.els['checkbox mc_intf'], 
                    self.els['checkbox mc_dscp'], self.els['checkbox mc_ip_sub'], self.els['checkbox mc_app'], self.els['checkbox mc_app_grp'], self.els['checkbox mc_port']]
        
    def vxoaPolicyMcWindowSaveCancelCloseTemp(self, acl=True):
        self.before()
        
        self.step.genStep("Click 'Match Criteria' field to open window 'Match Criteria'.")
        self.openMcWin()
        self.org_summary = self.page.be.icon(attr=self.els['icon summary_text'],num=2).text
        self.step.genStep("Verify window is opened.")
        assert_true(self.page.be.icon(attr=self.els['icon match_editor']).is_existed())
        self.step.genStep("Click on icon 'X'.")
        self.page.be.icon(attr=self.els['icon dlg_titlebar_close'], ignore_hidden=True).click()
        self.step.genStep("Verify window is closed.")
        assert_false(self.page.be.icon(attr=self.els['icon match_editor']).is_existed())
        
        self.verifySaveCancel()
        
        if acl:
            self.mcs = [self.els['checkbox mc_acl']]
            self.page.tb.delete()
            self.page.be.button(ui_name=self.els['button def_add_entry']).click(1)
            self.verifySaveCancel()
        
        self.after()
        
    def tearDown(self):
        try:
            self.step.genStep('Delete all policies.')
            Sel().refresh()
            self.restore()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
