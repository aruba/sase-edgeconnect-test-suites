from api.common.apmgm_dependency import *
from selenium.webdriver.common.keys import Keys

class VxoaPolicyMcSelectTemp(object):
    """
    Steps of this template(Using case testRoutePolicyMcDSCP as example):
    1.Click button "Add Rule" to add a new rule.
    2.Click field "Match Criteria" to open MC window.
    3.Set checkbox for "DSCP" as true.
    4.Verify drop down list for "DSCP" is enabled.
    5.Verify default value in this drop down list is "any".
    6.Click drop down list for this mc and verify all avialable values are showed.
    7.Select any one of them.
    8.Verify summary text is right.
    9.Click save button.
    10.Verify field of "Match Criteria" for this rule is right.
    11.Click apply button and verify successful message is showed.
    12.Reopen MC window and verify all MC setting is right through checking web UI.
    13.Verify all MC setting is right through checking Rest URL.
    14.Click button "Add Rule" to add another new rule.
    15.Set "DSCP" as "6".
    16.Verify summary text is right.
    17.Click save button.
    18.Verify field of "Match Criteria" for this rule is right.
    19.Click apply button and verify successful message is showed.
    20.Reopen MC window and verify all MC setting is right through checking web UI.
    21. Verify all MC setting is right through checking Rest URL.
    22.Click button "Add Rule" to add the third one.
    23.Set "DSCP" as "cs4".
    24.Verify summary text is right.
    25.Click save button.
    26.Verify field of "Match Criteria" for this rule is right.
    27.Click apply button and verify successful message is showed.
    28. Reopen MC window and verify all MC setting is right through checking web UI.
    29.Verify all MC setting is right through checking Rest URL.
    30.Set checkbox "DSCP" as False.
    31. Verify drop down list for "DSCP" is disabled.
    32.Verify summary text is right.
    33.Click save button.
    34.Verify field of "Match Criteria" for this rule is right.
    35.Click apply button and verify successful message is showed.
    36.Reopen MC window and verify all MC setting is right through checking web UI.
    37.Verify all MC setting is right through checking Rest URL.
    38.Verify all Match Criteria for the three rule are showed correctly.
    39.Retore every thing.
    author: bdong
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        #Define the page api instance
        self.page = None
        self.mc_name = None
        self.rest_all_values = None
        self.rest_mc = None
        self.def_val = None
        self.org_vals = None
        self.sel_vals = None
        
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
        
    def verifyForSave(self, pri, sum_str):
        self.step.genStep('Verify summary text is right.')
        sum_str = self.els['text def_mc_val1'] if sum_str.endswith('any') else sum_str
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
        sum_str_lst = sorted(re.split(r',\s*', sum_str))
        rest_mc_lst = sorted(re.split(r',\s*', self.rest_mc))
        assert_equal(sum_str_lst, rest_mc_lst)
    
    def vxoaPolicyMcSelectTemp(self):
        self.before()
        
        self.step.genStep('Click field "Match Criteria" to open MC window.')
        self.openMcWin()
        
        self.step.genStep('Set checkbox for "{}" as true.'.format(self.mc_name))
        self.page.be.checkbox(section=self.set_ctn).set(True)
        
        self.step.genStep('Verify drop down list for "{}" is enabled.'.format(self.mc_name))
        sel_mc = self.page.be.select(section=self.input_ctn, ignore_hidden=True)
        assert_true(sel_mc.is_enabled())
        
        self.step.genStep('Verify default value in this drop down list is "{}".'.format(self.def_val))
        assert_equal(self.def_val, sel_mc.value)
        
        self.step.genStep('Click drop down list for this mc and verify all avialable values are showed.')
        web_all_values = sel_mc.options
        if self.mc_name == self.els['checkbox app']:
            web_all_values += ['unassigned'] # bug 33768: won't fix
        self.rest_all_values.sort()
        web_all_values.sort()
        assert_equal(self.rest_all_values, web_all_values)

        self.step.genStep('Select any one of them.')
        sel_mc.set(self.sel_vals[0])
        self.sum_str1 = self.mc_name + ' ' + self.sel_vals[0]
        
        self.verifyForSave('10', self.sum_str1)
        self.page.be.button(ui_name=self.els['button save']).click()
        
        self.step.genStep('Click button "Add Rule" to add another new rule.')
        self.page.be.button(ui_name=self.els['button add_rule']).click()
        
        self.step.genStep('Set "{}" as "{}".'.format(self.mc_name, self.sel_vals[1]))
        self.openMcWin()
        self.page.be.checkbox(section=self.set_ctn).set(True)
        self.page.be.select(section=self.input_ctn, ignore_hidden=True).set(self.sel_vals[1])
        self.sum_str2 = self.mc_name + ' ' + self.sel_vals[1]
        
        self.verifyForSave('20', self.sum_str2)
        self.page.be.button(ui_name=self.els['button save']).click()
        
        self.step.genStep('Click button "Add Rule" to add the third one.')
        self.page.be.button(ui_name=self.els['button add_rule']).click()
        
        self.step.genStep('Set "{}" as "{}".'.format(self.mc_name, self.sel_vals[2]))
        self.openMcWin()
        org_summary = self.page.be.icon(attr=self.els['icon summary_text'],num=2).text
        self.page.be.checkbox(section=self.set_ctn).set(True)
        self.page.be.select(section=self.input_ctn, ignore_hidden=True).set(self.sel_vals[2])
        self.sum_str3 = self.mc_name + ' ' + self.sel_vals[2]
        
        self.verifyForSave('30', self.sum_str3)
        
        self.step.genStep('Set checkbox "{}" as False.'.format(self.mc_name))
        self.page.be.checkbox(section=self.set_ctn).set(False)
        
        self.step.genStep('Verify drop down list for "{}" is disabled.'.format(self.mc_name))
        select_mc = self.page.be.select(section=self.input_ctn, ignore_hidden=True)
        assert_false(select_mc.is_enabled())
        
        self.sum_str4 = self.org_vals[0] if self.els['text title'] == 'NAT Policies' and self.mc_name == self.els['checkbox protocol'] else org_summary
        self.verifyForSave('30', self.sum_str4)
        self.page.be.button(ui_name=self.els['button save']).click()
        
        self.step.genStep('Verify all Match Criteria for the three rule are showed correctly.')
        exp_vals = [self.sum_str1, self.sum_str2, self.sum_str4] + self.org_vals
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
