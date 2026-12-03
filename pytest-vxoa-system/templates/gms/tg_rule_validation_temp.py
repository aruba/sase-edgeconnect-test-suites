import lab_credentials
from api.common.gms_dependency import *

class TgRuleValidationTemp(object):
    """
    Validations for map name, "Priority", "Source IP/subnet", "Dest IP/subnet", "Source:Dest Po" fields.
    author: bdong
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        self.els = None
        self.temp = None
        self.pri_min = 1
        self.pri_max = 65524
        
    def before(self):
        #Hook the 'before' method for adding additional operations before testing.
        pass
    
    def after(self):
        #Hook the 'after' method for adding additional operations after testing.
        pass

    def restore(self):
        #Hook the 'restore' method for restoring custom settings in tearDown.
        pass
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.is_textarea = False
        self.page = TemplateGroups()
        self.init()
        menu = Menu()
        menu.open(self.page.menu_nav[0],self.page.menu_nav[1])
        self.page.switchTemplate(self.temp)
        
    def tgRuleValidationTemp(self):
        self.before()
        msg_bar = self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg'])
        
        self.step.genStep('Add two rules with same Priority configured. Verify err "%s" is displayed.' % self.els['text invalid_priority3'])
        self.page.tb.delete()
        pri = str(random.randint(self.pri_min,self.pri_max))
        self.page.be.button(ui_name=self.els['button add_rule']).click()
        self.page.tb.set(value={self.els['table cmn_pri']:pri})
        self.page.be.button(ui_name=self.els['button add_rule']).click()
        self.page.tb.set(value={self.els['table cmn_pri']:pri})
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.els['text invalid_priority3'])
        
        invalid_str = genRandomChar('alphabet',1)+random.choice(list(genRandomChar('spec_char').replace(',-.','').replace('_','')))+genRandomChar('alphabet',1)
        mc_vals = {self.els['checkbox mc_ip_itl']:[[invalid_str, self.els['text invalid_saas']]],
                    self.els['checkbox mc_domain']:[[invalid_str, self.els['text invalid_dns']]],
                    self.els['checkbox mc_geo_loc']:[[invalid_str, self.els['text invalid_loc']]],
                    self.els['checkbox mc_intf']:[[random.choice(list(genRandomChar().replace('.',''))), self.els['text invalid_intf1']],
                                                ['.', self.els['text invalid_intf2']]],
                    self.els['checkbox mc_ip_sub']:[[('2002:::'), self.els["text ipv6_colon"]],
                                                         ['2002:', self.els["text ipv6_colon"]],
                                                         [(lab_credentials.get('ip6_0171')), self.els["text ipv6_colon"]],
                                                         ['20022::',self.els["text ipv6_colon"]],
                                                         [('::/129'),self.els["text ipv6_mask_range"]],
                                                         [('::/-1'),self.els["text ipv6_mask_range"]],
                                                         [('::/a'),self.els["text ipv6_mask_char"]],
                                                         [('::/'),self.els["text ipv6_colon"]],
                                                         ['200s::/32',self.els["text ipv6_invalid_hex"]],
                                                         [(lab_credentials.get('ip_2726') + '/8'), self.els['text invalid_ipsub1']],
                                                         [(('224.0.0.0/8')), self.els['text invalid_ipsub2']],
                                                         ['1.1.256.0/24', self.els['text invalid_ipsub3']],
                                                         #['<redacted-ip>/8', self.els['text invalid_ipsub4']],
                                                         [(lab_credentials.get('ip_0011') + '/33'), self.els['text invalid_ipsub5']],
                                                         [genRandomChar(length=1), self.els['text invalid_ipsub6']],
                                                         ],
                    self.els['checkbox mc_port']:[[genRandomChar(length=2).replace(',',''), self.els['text invalid_port3']],
                                                    [str(random.choice([-1, 65535])), self.els['text invalid_port4']]
                                                    ]
                }
        validations = {self.els['button add_map']:[[self.els['text def_map_name'], self.els['text invalid_map_name2']],
                                                [genRandomChar('spec_char'), self.els['text invalid_map_name1']], self.els['button add']],
                       self.els['button rename_map']:[[self.els['text def_map_name'], self.els['text invalid_map_name2']],
                                                   [genRandomChar('spec_char'), self.els['text invalid_map_name1']], self.els['button rename']],
                       self.els['table cmn_pri']:[[genRandomChar(length=3), self.els['text invalid_priority1']],
                                                [str(self.pri_min-1), str(self.pri_max+1), self.els['text invalid_priority2'] % (self.pri_min, self.pri_max)],
                                                str(random.randint(self.pri_min,self.pri_max))],
                       self.els['table cmn_comment']:[[genRandomChar('alphabet',length=65),self.els['text invalid_comment_msg']],
                                                   genRandomChar('alphabet',length=64)]
                    }
                    
        self.step.genStep('Add a rule.')
        self.page.tb.delete()
        self.page.be.button(ui_name=self.els['button add_rule']).click()
        
        self.step.genStep('Input different ip versions to source and dest ip and verify error message is showed.')
        self.page.tb.set(value={self.els['table cmn_match_criteria']: self.els['checkbox mc_ip_sub']+' '+self.els['text cmn_source']+' '+(lab_credentials.get('ip6_0171') + '/64, ')
                                                                        + self.els['checkbox mc_ip_sub']+' '+self.els['text cmn_dst']+' '+(lab_credentials.get('ip_0011') + '/16')})
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.els['text invalid_ipsub7'])
        self.step.genStep('Click cancel and verify error msg is disappeared.')
        self.page.be.button(ui_name=self.els['button cancel'], section=self.els['text smc']).click(0.5)
        assert_false(msg_bar.is_displayed())
        
        self.step.genStep('Set source and destination IP to any.')
        self.page.tb.set(value={self.els['table cmn_match_criteria']: self.els['checkbox mc_ip_sub']+' '+self.els['text cmn_source']+' '+'any, '
                                                                        + self.els['checkbox mc_ip_sub']+' '+self.els['text cmn_dst']+' '+'any'})
        for col in list(mc_vals.keys()):
            if col == self.els['checkbox mc_ip_sub']:
                for item in [[self.els['text cmn_source'], 'Source'], [self.els['text cmn_dst'],'Destination']]:
                    for grp in mc_vals[col]:
                        if '%s' in grp[1]:
                            err_msg = grp[1] % item[1]
                        else:
                            err_msg = grp[1]
                        self.step.genStep('Input invalid value "%s" to "%s" and verify error is displayed.' % (grp[0], col+' '+item[0]))
                        self.page.tb.set(value={self.els['table cmn_match_criteria']: col+' '+item[0]+' '+grp[0]})
                        assert_true(msg_bar.is_displayed())
                        assert_equal(msg_bar.text, err_msg)
                        self.step.genStep('Click cancel and verify error msg is disappeared.')
                        self.page.be.button(ui_name=self.els['button cancel'], section=self.els['text smc']).click(0.5)
                        assert_false(msg_bar.is_displayed())
            elif col in [self.els['checkbox mc_intf']]:
                for grp in mc_vals[col]:
                    self.step.genStep('Input invalid value "%s" to "%s" and verify error is displayed.' % (grp[0], col))
                    self.page.tb.set(value={self.els['table cmn_match_criteria']: col+' '+grp[0]})
                    assert_true(msg_bar.is_displayed())
                    assert_equal(msg_bar.text, grp[1])
                    self.step.genStep('Click cancel and verify error msg is disappeared.')
                    self.page.be.button(ui_name=self.els['button cancel'], section=self.els['text smc']).click(0.5)
                    assert_false(msg_bar.is_displayed())
            else:
                for item in [self.els['text cmn_source'], self.els['text cmn_dst'],'']:
                    if col == self.els['checkbox mc_port']:
                        cfg_str = self.els['checkbox mc_protocol']+' tcp, '+col
                    elif col == self.els['checkbox mc_app']:
                        cfg_str = self.els['checkbox mc_protocol']+' ip, '+col
                    else:
                        cfg_str = col
                    for grp in mc_vals[col]:
                        self.step.genStep('Input invalid value "%s" to "%s" and verify error is displayed.' % (grp[0], col+' '+item))
                        self.page.tb.set(value={self.els['table cmn_match_criteria']: cfg_str+' '+item+' '+grp[0]})
                        assert_true(msg_bar.is_displayed())
                        if col in [self.els['checkbox mc_ip_itl'],self.els['checkbox mc_domain'],self.els['checkbox mc_geo_loc']]:
                            if item == self.els['text cmn_source']:
                                err_msg = 'The Source ' + grp[1]
                            elif item == self.els['text cmn_dst']:
                                err_msg = 'The Destination ' + grp[1]
                            else:
                                err_msg = 'The ' + grp[1]
                        elif col in [self.els['checkbox mc_port']]:
                            if item == self.els['text cmn_source']:
                                err_msg = 'Source ' + grp[1]
                            elif item == self.els['text cmn_dst']:
                                err_msg = 'Destination ' + grp[1]
                            else:
                                err_msg = grp[1]
                        else:
                            err_msg = grp[1]
                        assert_equal(msg_bar.text, err_msg)
                        self.step.genStep('Click cancel and verify error msg is disappeared.')
                        self.page.be.button(ui_name=self.els['button cancel'], section=self.els['text smc']).click(0.5)
                        assert_false(msg_bar.is_displayed())
                        
        for col in list(validations.keys()):
            if col in [self.els['button add_map'], self.els['button rename_map']]:
                btn = validations[col].pop()
                self.page.be.button(ui_name=col).click()
                dlg_sec = self.page.be.icon(attr=self.els['icon map_dialog'], ignore_hidden=True).loc
                for grp in validations[col]:
                    self.step.genStep('%s with invalid map name "%s". Verify err "%s" is displayed. Button "%s" is disabled.' % (col, grp[0], grp[1], btn))
                    self.page.be.inputbox(num=1, section=dlg_sec).set(grp[0])
                    assert_true(self.page.be.text(ui_name=grp[1], section=dlg_sec).is_displayed())
                    assert_false(self.page.be.button(ui_name=btn, section=dlg_sec).is_enabled())
                self.page.be.button(ui_name=self.els['button cancel'], section=dlg_sec).click(2)
            else:
                self.step.genStep('Test validations for column "%s"' % col)
                valid_val = validations[col].pop()
                for grp in validations[col]:
                    err = grp.pop()
                    for invalid_val in grp:
                        self.step.genStep('Input an invalid value "%s". Verify err "%s" is displayed.' % (invalid_val, err))
                        self.page.tb.set(value={col: invalid_val})
                        assert_true(msg_bar.is_displayed())
                        assert_equal(msg_bar.text, err)
                        self.step.genStep('Input a valid value. Verify error is disappeared.')
                        self.page.tb.set(value={col:valid_val})
                        assert_false(msg_bar.is_displayed())
        self.after()
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
