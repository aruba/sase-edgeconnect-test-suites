import lab_credentials
from api.common.apmgm_dependency import *
from selenium.webdriver.common.keys import Keys

class VxoaPolicyMcIpSubnetTemp(object):
    """
    Steps of this template:
    Step 1: Click button "Add Rule" to add a new rule.
    Step 2: Click field "Match Criteria" to open MC window.
    Step 3: Set checkbox for "IP/Subnet" as true.
    Step 4: Verify input boxes 'Source' and 'Dest' for "IP/Subnet" are enabled.
    Step 5: Verify default text in these input boxes 'Source' and 'Dest' is "any".
    Step 6: Test saving IP Subnet pairs for source and dest.
    Step 7: Verify summary text is right.
    Step 8: Click save button.
    Step 9: Verify field of "Match Criteria" for this rule is right.
    Step 10: Click apply button and verify successful message is showed.
    Step 11: Reopen MC window and verify all MC setting is right through checking web UI.
    Step 12: Verify all MC setting is right through checking Rest URL.
    Step 13: Set checkbox "IP/Subnet" as False.
    Step 14: Verify input box for "IP/Subnet" is disabled.
    Step 15: Verify summary text is right.
    Step 16: Click save button.
    Step 17: Verify field of "Match Criteria" for this rule is right.
    Step 18: Click apply button and verify successful message is showed.
    Step 19: Reopen MC window and verify all MC setting is right through checking web UI.
    Step 20: Verify all MC setting is right through checking Rest URL.
    Step 21: Restore everything.
    author: yizhang
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        #Define the page api instance
        self.page = None
        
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
        self.rest_mc = None
        self.init()
        self.mc_name = self.page.be.el['vxoa_conf_policy']['checkbox ip_sub']
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))
        self.val_msg = self.els['text val_msg_ip_sub']
        
    def openMcWin(self):
        self.page.tb.select(column=self.els['table cmn_match_criteria'], click=1)
        self.page.be.wait(60).until(self.page.be.ec.visibility_of_element_located(('id',self.els['icon match_editor'])))
        div_section = self.page.be.icon(attr=self.els['icon match_editor'], comment='Match Criteria Dialog').loc
        expand_link = div_section.find_element_by_xpath('.//a[@class="widget_link"]')
        if expand_link.text == self.els['text others']: expand_link.click()
        self.set_ctn = self.page.be.text(ui_name=self.mc_name).loc.find_element_by_xpath("..")
        self.input_ctn = self.set_ctn.find_element_by_xpath('./parent::div').find_element_by_class_name('inputsContainer')
        
    def getRestMc(self):
        rest_data = self.page.parseRest(applianceGet(self.page.rest))['map1']
        self.rest_mc = rest_data[0][1]
        
    def verifyForSave(self):
        self.step.genStep('Verify summary text is right.')
        assert_equal(self.sum_str, self.page.be.icon(attr=self.els['icon summary_text'],num=2).text)
        
        self.step.genStep('Click save button.')
        self.page.be.button(ui_name=self.els['button save']).click()
        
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
        
        cb = self.page.be.checkbox(section=self.set_ctn)
        if self.sum_str == self.org_summary:
            self.step.genStep("Verify check box for %s is unchecked since source/dest ip subnets match all IPs." % self.mc_name)
            assert_false(cb.value)
            self.step.genStep("Re-check the checkbox.")
            cb.set(True)
        else:
            self.step.genStep("Verify check box for %s is checked." % self.mc_name)
            assert_true(cb.value)
        
        self.step.genStep('Verify all MC setting is right through checking Rest URL.')
        self.getRestMc()
        assert_equal(self.sum_str, self.rest_mc)
    
    def vxoaPolicyMcIpSubnetTemp(self):
        self.before()
        
        self.step.genStep('Click field "Match Criteria" to open MC window.')
        self.openMcWin()
        self.org_summary = self.page.be.icon(attr=self.els['icon summary_text'],num=2).text
        
        self.step.genStep('Set checkbox for "{}" as true.'.format(self.mc_name))
        self.page.be.checkbox(section=self.set_ctn).set(True)


        self.step.genStep('Verify input boxes "Source" and "Dest" for "{}" are enabled.'.format(self.mc_name))
        ipb_src = self.page.be.inputbox(section=self.input_ctn, num=1)
        ipb_dst = self.page.be.inputbox(section=self.input_ctn, num=2)
        assert_true(ipb_src.is_enabled())
        assert_true(ipb_dst.is_enabled())
        
        self.step.genStep('Verify default text in these input boxes is "{}".'.format(self.val_msg))
        assert_equal(self.val_msg, ipb_src.loc.get_attribute('placeholder'))
        assert_equal(self.val_msg, ipb_dst.loc.get_attribute('placeholder'))
        
        self.step.genStep('Test saving multiple IP subnet pairs for source and dest.')
        subnets = [['', (lab_credentials.get('ip_3021') + '/16')], [(lab_credentials.get('ip_3021') + '/16'), ''], [(lab_credentials.get('ip_3021') + '/16'), (lab_credentials.get('ip_3034') + '/24')],
                   ['', (lab_credentials.get('ip6_0220') + '/64')], [(lab_credentials.get('ip6_0220') + '/64'), ''], [(lab_credentials.get('ip6_0219') + '/64'), (lab_credentials.get('ip6_0220') + '/64')],
                   ['', ''], [(('0.0.0.0/0')), (('0.0.0.0/0'))], [('::/0'), ('::/0')]]
        
        for subnet in subnets:
            self.step.genStep('Set "%s" as Source, set "%s" as Dest.' % (subnet[0], subnet[1]))
            self.page.be.checkbox(ui_name=self.els['checkbox checkbox_source_dest'],section=self.input_ctn).set(True)
            ipb_src = self.page.be.inputbox(section=self.input_ctn, num=1)
            ipb_dst = self.page.be.inputbox(section=self.input_ctn, num=2)
            ipb_src.set(subnet[0])
            ipb_dst.set(subnet[1])
            ipb_dst.loc.send_keys(Keys.ENTER)
        
            if subnet[0] not in ['', (('0.0.0.0/0')), ('::/0')] and subnet[1] not in ['', (('0.0.0.0/0')), ('::/0')]:
                self.sum_str = 'Source IP/Subnet %s,  Dest IP/Subnet %s' % (subnet[0], subnet[1])
            if subnet[0] not in ['', (('0.0.0.0/0')), ('::/0')] and subnet[1] in ['', (('0.0.0.0/0')), ('::/0')]:
                self.sum_str = 'Source IP/Subnet %s' % subnet[0]
            if subnet[0] in ['', (('0.0.0.0/0')), ('::/0')] and subnet[1] not in ['', (('0.0.0.0/0')), ('::/0')]:
                self.sum_str = 'Dest IP/Subnet %s' % subnet[1]
            if subnet[0] in ['', (('0.0.0.0/0')), ('::/0')] and subnet[1] in ['', (('0.0.0.0/0')), ('::/0')]:
                self.sum_str = self.org_summary
            
            self.verifyForSave()
        
        self.step.genStep('Set checkbox "{}" as False.'.format(self.mc_name))
        self.page.be.checkbox(section=self.set_ctn).set(False)
        
        self.step.genStep('Verify input boxes  for "{}" is disabled.'.format(self.mc_name))
        ipb_src = self.page.be.inputbox(section=self.input_ctn, num=1)
        ipb_dst = self.page.be.inputbox(section=self.input_ctn, num=2)
        assert_false(ipb_src.is_enabled())
        assert_false(ipb_dst.is_enabled())
        
        self.sum_str = self.org_summary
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
