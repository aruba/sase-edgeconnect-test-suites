from api.common.apmgm_dependency import *

class VxoaPolicyMaxRuleTemp(object):
    """
    1. Add a new map.
    2. Add rules untill it reaches MAX limit.
    3. Click Apply button.
    4. Verify msg "Changes successfully applied." is returned.
    5. Verify "Total Entries:" is displayed correctly.
    6. Verify all entries are saved through checking rest url.
    7. Click Add Rule button one more time.
    8. Verify alert "You have reached the max number of entries: XXX" is displayed.
    9. Verify "Total Entries:" is displayed correctly.
    author: bdong
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        #Define the page api instance
        self.page = None
        self.max_rules = None
        
    def before(self):
        #Hook the 'before' method for adding additional operations before testing.
        pass
    
    def getMapDataFromRest(self, map_name):
        return self.page.getMapsDataFromRest()[map_name]
    
    def after(self):
        #Hook the 'after' method for adding additional operations after testing.
        pass

    def restore(self):
        #Hook the 'restore' method for restoring custom settings in tearDown.
        pass
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.init()
        self.els = dict(list(self.page.el.items()) + list(self.page.ens.items()))
        
    def vxoaPolicyMaxRuleTemp(self):
        self.before()
        
        self.step.genStep("Add a new map.")
        map2 = genRandomChar('alphabet', 8)
        btn_add_map = self.page.be.button(ui_name=self.els['button add_map'])
        btn_add_map.click(1)
        self.page.be.inputbox(ui_name=self.els['inputbox map_name'], ignore_hidden=True).set(map2)
        self.page.be.button(ui_name=self.els['button add'], ignore_hidden=True).click(0.5)
        
        org_ents = self.page.getRulesNum()['total']
        self.step.genStep('Add rules untill it reaches MAX limit: %s.' % self.max_rules)
        btn_addrule = self.page.be.button(ui_name=self.els['button add_rule'])
        for i in range(org_ents, self.max_rules):
            btn_addrule.click()
        
        self.step.genStep('Click Apply button.')
        self.page.be.button(ui_name=self.els['button apply']).click()
        self.page.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify msg "%s" is returned.' % self.els['text apply_success_msg'])
        msg_bar = self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg'])
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.els['text apply_success_msg'])
        
        self.step.genStep('Verify "Total Entries:" is displayed correctly.')
        assert_equal(int(self.page.getRulesNum()['total']), self.max_rules)
        
        self.step.genStep('Verify %s entries are saved through checking rest url.' % self.max_rules)
        assert_equal(len(self.getMapDataFromRest(map2))-1, self.max_rules)
        
        self.step.genStep('Click Add Rule button one more time.')
        self.page.be.button(ui_name=self.els['button add_rule'], ignore_hidden=True).click(1)
        
        max_msg = self.els['text max_entries'] % self.max_rules
        self.step.genStep('Verify alert "%s" is displayed.' % max_msg)
        alert = Sel().alert('text')
        Sel().alert('ok')
        assert_equal(alert, max_msg)
        
        self.step.genStep('Verify "Total Entries:" is displayed correctly.')
        assert_equal(int(self.page.getRulesNum()['total']), self.max_rules)
        self.after()
        
    def tearDown(self):
        try:
            self.page.restoreMap()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
