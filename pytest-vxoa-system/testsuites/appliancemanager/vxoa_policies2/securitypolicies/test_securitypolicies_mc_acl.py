import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.securitypolicies,
    pytest.mark.test_securitypolicies_mc_acl
]
class TestSecuritypoliciesMcAcl(unittest.TestCase):
    """
    VXOA-45034: [VXOA-Configuration-Security Policies] Verify all operation about "ACL" in window "Match Criteria" works well.
    author: jlin
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.acl = Acl()
        self.acl.delAllACLs()
        self.page = ConfSecurityPolicies()
        self.mc_name = self.page.be.el['vxoa_conf_policy']['checkbox acl']
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))
        self.val_msg = self.els['text val_msg_acl']
        self.org_vals = ['Match Everything']

    def getRestMc(self, pri):
        rest_data = self.page.parseRest(applianceGet(self.page.rest)['map1'])
        chk_dt = [x for x in rest_data if x[2] == pri]
        self.rest_mc = chk_dt[0][3]

    def openMcWin(self):
        self.page.tb.select(column=self.els['table cmn_match_criteria'], click=1)
        self.page.be.wait(60).until(self.page.be.ec.visibility_of_element_located(('id', self.els['icon match_editor'])))
        div_section = self.page.be.icon(attr=self.els['icon match_editor'], comment='Match Criteria Dialog').loc
        expand_link = div_section.find_element_by_xpath('.//a[@class="widget_link"]')
        if expand_link.text == self.els['text others']: expand_link.click()
        self.set_ctn = self.page.be.text(ui_name=self.mc_name,section='Select Match Criteria').loc.find_element_by_xpath("..")
        self.input_ctn = self.set_ctn.find_element_by_xpath('./parent::div').find_element_by_class_name('inputsContainer')

    def verifyForSave(self, pri, sum_str):
        self.step.genStep('Verify summary text is right.')
        assert_equal(sum_str, self.page.be.icon(attr=self.els['icon summary_text'], num=2).text)

        self.step.genStep('Click save button.')
        self.page.be.button(ui_name=self.els['button save']).click()

        self.step.genStep('Verify field of "{}" for this rule is right.'.format(self.els['table cmn_match_criteria']))
        tb_dt = [x for x in self.page.tb.data([self.els['table cmn_pri'], self.els['table cmn_match_criteria']]) if x[0] == pri]
        assert_equal(sum_str, tb_dt[0][1])

        self.step.genStep('Click apply button and verify successful message is showed.')
        self.grid_sec = self.page.be.icon(attr=self.page.el['icon grid_view_container']).xpath
        self.page.be.button(ui_name=self.page.el['button def_apply'], section=self.grid_sec).click(5)
        self.page.waitWaitingDialogInvisiable()
        self.page.tb.set(row=pri, value={self.els['table cmn_pri']: pri})


        self.step.genStep('Reopen MC window and verify all MC setting is right through checking web UI.')
        self.openMcWin()
        assert_equal(sum_str, self.page.be.icon(attr=self.els['icon summary_text'], num=2).text)

        self.step.genStep('Verify all MC setting is right through checking Rest URL.')
        self.getRestMc(pri)
        assert_equal(sum_str, self.rest_mc)

    def test_securitypolicies_mc_acl(self):
        self.step.genStep('Click Table View tab.')
        self.page.be.button(ui_name=self.els["button def_table_view"]).click()

        self.step.genStep('Click button "Add Rule" to add a new rule.')
        self.page.tb.delete()
        self.page.be.button(ui_name=self.els['button add_rule']).click()

        self.step.genStep('Click field "Match Criteria" to open MC window.')
        self.openMcWin()

        self.step.genStep('Set checkbox for "{}" as true.'.format(self.mc_name))
        self.page.be.checkbox(section=self.set_ctn).set(True)

        self.step.genStep('Verify text "{}" is showed.'.format(self.val_msg))
        assert_equal(self.val_msg, self.input_ctn.text)
        self.page.be.button(ui_name=self.els['button save']).click()

        self.step.genStep('Click on button Cancel.')
        self.grid_sec = self.page.be.icon(attr=self.page.el['icon grid_view_container']).xpath
        self.page.be.button(ui_name=self.page.be.el['common_element']['button cancel'], section=self.grid_sec).click(1)

        self.step.genStep('Add three acl maps for test.')
        acl = self.acl
        acl.menu.select()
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

        self.step.genStep('Click Table View tab.')
        self.page.be.button(ui_name=self.els["button def_table_view"]).click()

        self.step.genStep('Click button "Add Rule" to add a new rule.')
        self.page.be.button(ui_name=self.els['button add_rule']).click()
        self.page.tb.set(value={self.els['table cmn_pri']: '10'})  # bug VXOA-46223

        self.step.genStep('Click field "Match Criteria" to open MC window.')
        self.openMcWin()

        self.step.genStep('Set all checkboxes above ACL option as True.')
        mcs = [self.els['checkbox ip_itl'], self.els['checkbox domain'], self.els['checkbox geo_loc'],
               self.els['checkbox app'], self.els['checkbox intf'], self.els['checkbox protocol'],
               self.els['checkbox dscp'], self.els['checkbox ip_sub'], self.els['checkbox port'], self.els['checkbox traffic_behavior']]
        chk_boxes = []
        for mc in mcs:
            set_ctn = self.page.be.text(ui_name=mc, section='Select Match Criteria').loc.find_element_by_xpath("..")
            chk_box = self.page.be.checkbox(section=set_ctn)
            chk_box.set(True)
            chk_boxes.append(chk_box)

        self.step.genStep('Set check box ACL as True and verify all check boxes set in last step are reset to false.')
        chk_box_acl = self.page.be.checkbox(section=self.page.be.text(ui_name=self.els['checkbox acl'],section='Select Match Criteria').loc.find_element_by_xpath(".."))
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
        self.page.tb.set(value={self.els['table cmn_pri']: '20'})  # bug VXOA-46223

        self.step.genStep('Set "{}" as "{}".'.format(self.mc_name, acl_names[1]))
        self.openMcWin()
        self.page.be.checkbox(section=self.set_ctn).set(True)
        self.page.be.select(section=self.input_ctn, ignore_hidden=True).set(acl_names[1])
        self.sum_str2 = self.mc_name + ' ' + acl_names[1]

        self.verifyForSave('20', self.sum_str2)
        self.page.be.button(ui_name=self.els['button save']).click()

        self.step.genStep('Click button "Add Rule" to add the third one.')
        self.page.be.button(ui_name=self.els['button add_rule']).click()
        self.page.tb.set(value={self.els['table cmn_pri']: '30'})  # bug VXOA-46223

        self.step.genStep('Set "{}" as "{}".'.format(self.mc_name, acl_names[2]))
        self.openMcWin()
        org_summary = self.page.be.icon(attr=self.els['icon summary_text'], num=2).text if self.els['text title'] != 'NAT Policies' else self.els['text def_mc_val1']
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
        self.page.be.button(ui_name=self.els['button save']).click()

    def tearDown(self):
        try:
            self.step.genStep('Delete all policies.')
            self.page.tb.delete()
            self.page.be.button(ui_name=self.page.el['button def_apply'], section=self.grid_sec).click(5)
            self.page.waitWaitingDialogInvisiable()
            self.acl.menu.select()
            self.acl.delAllACLs()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

