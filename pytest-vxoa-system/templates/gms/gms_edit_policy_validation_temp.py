import lab_credentials
from api.common.gms_dependency import *

class GmsEditPolicyValidationTemp(object):
    """
    Steps of this template:
    1. Click on Edit link to open the dialog
    2. Validates fields with invalid values
    3. Close the Edit dialog
    author: yizhang
    """
    
    def init(self):
        #Overload the 'init' method to initialize variable
        #Define the page api instance
        self.report = None
        self.report.vel = None
    
    def before(self):
        #Hook the 'before' method for adding additional operations before testing.
        pass
    
    def extra(self):
        #Hook the 'extra' method for adding extra operations.
        pass
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tree = DynaTree()
        self.app = ApMgmGlobals.getAppliance()
        self.app_name = self.app['mgmt_addr'] + ' ' + '(' + self.app['name'].upper() + ')'
        self.tree.select(self.app_name)
        self.menu = Menu()
        self.init()
        self.common_el = self.report.be.el['common_element']
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
    def gmsEditPolicyValidationTemp(self):
        self.before()
        self.step.genStep("click edit icon")
        self.report.tb.select(row=1,column=self.report.el['table edit'],click=10)
        self.edit_sec = self.report.be.icon(attr=self.common_el['icon edit_dialog'], attr_partial=False)
        self.edit_section = self.edit_sec.xpath
        self.extra()
        self.report.vtb = self.report.tb(table=self.edit_section)

        msg_bar = self.report.be.icon(attr=self.common_el['icon global_msg'])
        
        self.step.genStep('Add two rules with same Priority configured. Verify err "%s" is displayed.' % self.report.vel['text invalid_priority3'])
        pri = str(random.randint(1,39999))
        self.report.be.button(ui_name=self.report.vel['button add_rule']).click()
        self.report.vtb.set(value={self.report.vel['table cmn_pri']:pri})
        self.report.be.button(ui_name=self.report.vel['button add_rule']).click()
        self.report.vtb.set(value={self.report.vel['table cmn_pri']:pri})
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.report.vel['text invalid_priority3'])
        
        invalid_str = genRandomChar('alphabet',1)+random.choice(list(genRandomChar('spec_char').replace(',-.','').replace('_','')))+genRandomChar('alphabet',1)
        mc_vals = {self.report.vel['checkbox ip_itl']:[[invalid_str, self.report.vel['text invalid_saas']]],
                    self.report.vel['checkbox domain']:[[invalid_str, self.report.vel['text invalid_dns']]],
                    self.report.vel['checkbox geo_loc']:[[invalid_str, self.report.vel['text invalid_loc']]],
                    self.report.vel['checkbox intf']:[[random.choice(list(genRandomChar().replace('.',''))), self.report.vel['text invalid_intf1']],
                                                ['.', self.report.vel['text invalid_intf2']]],
                    self.report.vel['checkbox ip_sub']:[[('2002:::'), self.report.vel["text ipv6_colon"]],
                                                         ['2002:', self.report.vel["text ipv6_colon"]],
                                                         [(lab_credentials.get('ip6_0171')), self.report.vel["text ipv6_colon"]],
                                                         ['20022::',self.report.vel["text ipv6_colon"]],
                                                         [('::/129'),self.report.vel["text ipv6_mask_range"]],
                                                         [('::/-1'),self.report.vel["text ipv6_mask_range"]],
                                                         [('::/a'),self.report.vel["text ipv6_mask_char"]],
                                                         [('::/'),self.report.vel["text ipv6_colon"]],
                                                         ['200s::/32',self.report.vel["text ipv6_invalid_hex"]],
                                                         [(lab_credentials.get('ip_2726') + '/8'), self.report.vel['text invalid_ipsub1']],
                                                         [(('224.0.0.0/8')), self.report.vel['text invalid_ipsub2']],
                                                         ['1.1.256.0/24', self.report.vel['text invalid_ipsub3']],
                                                         #['<redacted-ip>/8', self.report.vel['text invalid_ipsub4']],
                                                         [(lab_credentials.get('ip_0011') + '/33'), self.report.vel['text invalid_ipsub5']],
                                                         [genRandomChar(length=2).replace(',',''), self.report.vel['text invalid_ipsub6']],
                                                         ],
                    self.report.vel['checkbox port']:[[genRandomChar(length=2).replace(',',''), self.report.vel['text invalid_port3']],
                                                    [str(random.choice([-1, 65535])), self.report.vel['text invalid_port4']]
                                                    ]
                }
        validations = {self.report.vel['button add_map']:[[self.report.vel['text def_map_name'] + '\ue007', self.report.vel['text invalid_map_name2']],
                                                [genRandomChar('spec_char'), self.report.vel['text invalid_map_name1']], self.report.vel['button add']],
                       self.report.vel['button rename_map']:[[self.report.vel['text def_map_name'], self.report.vel['text invalid_map_name2']],
                                                   [genRandomChar('spec_char'), self.report.vel['text invalid_map_name1']], self.report.vel['button rename_apply']],
                       self.report.vel['table cmn_pri']:[[genRandomChar(length=3), self.report.vel['text invalid_priority1']],
                                                ['-1', '65535', self.report.vel['text invalid_priority2']],
                                                str(random.randint(1,39999))],
                       self.report.vel['table cmn_comment']:[[genRandomChar('alphabet',length=65),self.report.vel['text invalid_comment_msg']],
                                                   genRandomChar('alphabet',length=64)]
                    }
                    
        self.step.genStep('Add a rule.')
        self.report.vtb.delete()
        self.report.be.button(ui_name=self.report.vel['button add_rule']).click()
        self.report.vtb.set(value={self.report.vel['table cmn_match_criteria']:'Match Everything'})
        
        self.step.genStep('Input different ip versions to source and dest ip and verify error message is showed.')
        self.report.vtb.set(value={self.report.vel['table cmn_match_criteria']: self.report.vel['checkbox ip_sub']+' '+self.report.vel['inputbox cmn_source']+' '+(lab_credentials.get('ip6_0171') + '/64, ')
                                                                        + self.report.vel['checkbox ip_sub']+' '+self.report.vel['inputbox cmn_dst']+' '+(lab_credentials.get('ip_0011') + '/16')})
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.report.vel['text invalid_ipsub7'])
        self.step.genStep('Click cancel and verify error msg is disappeared.')
        self.report.be.button(ui_name=self.report.vel['button cancel'], section=self.report.vel['text smc']).click(0.5)
        assert_false(msg_bar.is_displayed())
        
        self.report.vtb.set(value={self.report.vel['table cmn_match_criteria']: self.report.vel['checkbox ip_sub']+' '+self.report.vel['inputbox cmn_source']+' '+(lab_credentials.get('ip_0011') + '/16, ')
                                                                        + self.report.vel['checkbox ip_sub']+' '+self.report.vel['inputbox cmn_dst']+' '+(lab_credentials.get('ip6_0171') + '/64')})
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.report.vel['text invalid_ipsub7'])
        self.step.genStep('Click cancel and verify error msg is disappeared.')
        self.report.be.button(ui_name=self.report.vel['button cancel'], section=self.report.vel['text smc']).click(0.5)
        assert_false(msg_bar.is_displayed())
        
        for col in list(mc_vals.keys()):
            if col == self.report.vel['checkbox ip_sub']:
                for item in [[self.report.vel['inputbox cmn_source'], 'Source'], [self.report.vel['inputbox cmn_dst'],'Destination']]:
                    for grp in mc_vals[col]:
                        if '%s' in grp[1]:
                            err_msg = grp[1] % item[1]
                        else:
                            err_msg = grp[1]
                        self.step.genStep('Input invalid value "%s" to "%s" and verify error is displayed.' % (grp[0], col+' '+item[0]))
                        self.report.vtb.set(value={self.report.vel['table cmn_match_criteria']: col+' '+item[0]+' '+grp[0]})
                        assert_true(msg_bar.is_displayed())
                        assert_equal(msg_bar.text, err_msg)
                        self.step.genStep('Click cancel and verify error msg is disappeared.')
                        self.report.be.button(ui_name=self.report.vel['button cancel'], section=self.report.vel['text smc']).click(0.5)
                        assert_false(msg_bar.is_displayed())
            elif col in [self.report.vel['checkbox intf']]:
                for grp in mc_vals[col]:
                    self.step.genStep('Input invalid value "%s" to "%s" and verify error is displayed.' % (grp[0], col))
                    self.report.vtb.set(value={self.report.vel['table cmn_match_criteria']: col+' '+grp[0]})
                    assert_true(msg_bar.is_displayed())
                    assert_equal(msg_bar.text, grp[1])
                    self.step.genStep('Click cancel and verify error msg is disappeared.')
                    self.report.be.button(ui_name=self.report.vel['button cancel'], section=self.report.vel['text smc']).click(0.5)
                    assert_false(msg_bar.is_displayed())
            else:
                for item in [self.report.vel['inputbox cmn_source'], self.report.vel['inputbox cmn_dst'],'']:
                    if col == self.report.vel['checkbox port']:
                        cfg_str = self.report.vel['checkbox protocol']+' tcp, '+col
                    elif col == self.report.vel['checkbox app']:
                        cfg_str = self.report.vel['checkbox protocol']+' ip, '+col
                    else:
                        cfg_str = col
                    for grp in mc_vals[col]:
                        self.step.genStep('Input invalid value "%s" to "%s" and verify error is displayed.' % (grp[0], col+' '+item))
                        self.report.vtb.set(value={self.report.vel['table cmn_match_criteria']: cfg_str+' '+item+' '+grp[0]})
                        assert_true(msg_bar.is_displayed())
                        if col in [self.report.vel['checkbox ip_itl'],self.report.vel['checkbox domain'],self.report.vel['checkbox geo_loc']]:
                            if item == self.report.vel['inputbox cmn_source']:
                                err_msg = 'The Source ' + grp[1]
                            elif item == self.report.vel['inputbox cmn_dst']:
                                err_msg = 'The Destination ' + grp[1]
                            else:
                                err_msg = 'The ' + grp[1]
                        elif col in [self.report.vel['checkbox port']]:
                            if item == self.report.vel['inputbox cmn_source']:
                                err_msg = 'Source ' + grp[1]
                            elif item == self.report.vel['inputbox cmn_dst']:
                                err_msg = 'Destination ' + grp[1]
                            else:
                                err_msg = grp[1]
                        else:
                            err_msg = grp[1]
                        assert_equal(msg_bar.text, err_msg)
                        self.step.genStep('Click cancel and verify error msg is disappeared.')
                        self.report.be.button(ui_name=self.report.vel['button cancel'], section=self.report.vel['text smc']).click(0.5)
                        assert_false(msg_bar.is_displayed())
        
        for col in list(validations.keys()):
            if col in [self.report.vel['button add_map'], self.report.vel['button rename_map']]:
                btn = validations[col].pop()
                self.report.be.button(ui_name=col).click(2)
                dlg_sec = self.report.be.icon(attr=self.report.vel['icon map_dialog2'], ignore_hidden=True).loc.find_element_by_xpath("..")
                for grp in validations[col]:
                    self.step.genStep('%s with invalid map name "%s". Verify err "%s" is displayed. Button "%s" is disabled.' % (col, grp[0], grp[1], btn))
                    self.report.be.inputbox(ui_name=self.report.vel['inputbox map_name'], section=dlg_sec).set(grp[0])
                    assert_true(self.report.be.text(ui_name=grp[1], section=dlg_sec).is_displayed())
                    assert_false(self.report.be.button(ui_name=btn, section=dlg_sec).is_enabled())
                self.report.be.button(ui_name=self.report.vel['button cancel'], section=dlg_sec).click(2)
            else:
                self.step.genStep('Test validations for column "%s"' % col)
                valid_val = validations[col].pop()
                for grp in validations[col]:
                    err = grp.pop()
                    for invalid_val in grp:
                        self.step.genStep('Input an invalid value "%s". Verify err "%s" is displayed.' % (invalid_val, err))
                        self.report.vtb.set(value={col: invalid_val})
                        assert_true(msg_bar.is_displayed())
                        assert_equal(msg_bar.text, err)
                        self.step.genStep('Input a valid value. Verify error is disappeared.')
                        self.report.vtb.set(value={col:valid_val})
                        assert_false(msg_bar.is_displayed())
        
    def tearDown(self):
        try:
            self.report.be.button(ui_name=self.common_el['button close_dialog'], section=self.edit_section).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

