import lab_credentials
import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.securitypolicies,
    pytest.mark.test_securitypolicies_rules_validation
]
class TestSecuritypoliciesRulesValidation(unittest.TestCase):
    """
    VXOA-45083: [VXOA-Configuration-Security Policies] Validation for the matrix view of the Security Policies edit dialog
    author: jlin
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = ConfSecurityPolicies()
        self.els = dict(list(self.page.ens.items()) + list(self.page.el.items()))
        self.page.vtb = self.page.tb(table=self.page.el['text edit_rules_title'])

    def test_securitypolicies_rules_validation(self):
        self.step.genStep('Open edit rules dialog.')
        self.page.be.button(ui_name=self.els["button def_matrix_view"]).click()
        self.page.be.icon(attr=self.page.el['icon matrix_cell_allow']).click()

        msg_bar = self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg'])
        
        self.step.genStep('Add two rules with same Priority configured. Verify err "%s" is displayed.' % self.els['text invalid_priority3'])
        pri = str(random.randint(1,39999))
        self.page.be.button(ui_name=self.els['button add_rule'], section=self.page.el['text edit_rules_title']).click()
        self.page.vtb.set(value={self.els['table cmn_pri']:pri})
        self.page.be.button(ui_name=self.els['button add_rule'], section=self.page.el['text edit_rules_title']).click()
        self.page.vtb.set(value={self.els['table cmn_pri']:pri})
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.els['text invalid_priority3'])

        mc_vals = { self.els['checkbox intf']: [[random.choice(list(genRandomChar().replace('.', ''))), self.els['text invalid_intf1']],
                                                ['.', self.els['text invalid_intf2']]],
                    self.els['checkbox ip_sub']: [[('2002:::'), self.els["text ipv6_colon"]],
                                          ['2002:', self.els["text ipv6_colon"]],
                                          [(lab_credentials.get('ip6_0171')), self.els["text ipv6_colon"]],
                                          ['20022::', self.els["text ipv6_colon"]],
                                          [('::/129'), self.els["text ipv6_mask_range"]],
                                          [('::/-1'), self.els["text ipv6_mask_range"]],
                                          [('::/a'), self.els["text ipv6_mask_char"]],
                                          [('::/'), self.els["text ipv6_colon"]],
                                          ['200s::/32', self.els["text ipv6_invalid_hex"]],
                                          [(lab_credentials.get('ip_2726') + '/8'), self.els['text invalid_ipsub1']],
                                          [(('224.0.0.0/8')), self.els['text invalid_ipsub2']],
                                          ['1.1.256.0/24', self.els['text invalid_ipsub3']],
                                          [(lab_credentials.get('ip_0011') + '/33'), self.els['text invalid_ipsub5']],
                                          [genRandomChar(length=1), self.els['text invalid_ipsub6']],
                                          ],
                    self.els['checkbox port']: [['65535', self.els['text invalid_port4']]]
        }
        validations = {self.els['table cmn_comment']:[[genRandomChar('alphabet',length=65),self.els['text invalid_comment_msg']],
                                                   genRandomChar('alphabet',length=64)]}

        self.step.genStep('Add a rule.')
        self.page.vtb.delete()
        self.page.be.button(ui_name=self.els['button add_rule'], section=self.page.el['text edit_rules_title']).click()
        self.page.vtb.set(value={self.els['table cmn_match_criteria']:'Match Everything'})
        
        self.step.genStep('Input different ip versions to source and dest ip and verify error message is showed.')
        self.page.vtb.set(value={self.els['table cmn_match_criteria']: self.els['inputbox cmn_source']+' '+self.els['checkbox ip_sub']+' '+(lab_credentials.get('ip6_0171') + '/64, ')
                                                                        + self.els['inputbox cmn_dst']+' '+self.els['checkbox ip_sub']+' '+(lab_credentials.get('ip_0011') + '/16')})
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.els['text invalid_ipsub7'])
        self.step.genStep('Click cancel and verify error msg is disappeared.')
        self.page.be.text(ui_name=self.page.el['text hide_opt']).click(0.5)
        self.page.be.button(ui_name=self.els['button cancel'], section=self.els['text smc']).click(0.5)
        assert_false(msg_bar.is_displayed())
        
        self.page.vtb.set(value={self.els['table cmn_match_criteria']: self.els['inputbox cmn_source']+' '+self.els['checkbox ip_sub']+' '+(lab_credentials.get('ip_0011') + '/16, ')
                                                                        + self.els['inputbox cmn_dst']+' '+self.els['checkbox ip_sub']+' '+(lab_credentials.get('ip6_0171') + '/64')})
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.els['text invalid_ipsub7'])
        self.step.genStep('Click cancel and verify error msg is disappeared.')
        self.page.be.text(ui_name=self.page.el['text hide_opt']).click(0.5)
        self.page.be.button(ui_name=self.els['button cancel'], section=self.els['text smc']).click(0.5)
        assert_false(msg_bar.is_displayed())
        
        for col in list(mc_vals.keys()):
            if col == self.els['checkbox ip_sub']:
                for item in [[self.els['inputbox cmn_source'], 'Source'], [self.els['inputbox cmn_dst'],'Destination']]:
                    for grp in mc_vals[col]:
                        if '%s' in grp[1]:
                            err_msg = grp[1] % item[1]
                        else:
                            err_msg = grp[1]
                        self.step.genStep('Input invalid value "%s" to "%s" and verify error is displayed.' % (grp[0], col+' '+item[0]))
                        self.page.vtb.set(value={self.els['table cmn_match_criteria']: item[0]+' '+col+' '+grp[0]})
                        assert_true(msg_bar.is_displayed())
                        assert_equal(msg_bar.text, err_msg)
                        self.step.genStep('Click cancel and verify error msg is disappeared.')
                        self.page.be.text(ui_name=self.page.el['text hide_opt']).click(0.5)
                        self.page.be.button(ui_name=self.els['button cancel'], section=self.els['text smc']).click(0.5)
                        assert_false(msg_bar.is_displayed())
            elif col in [self.els['checkbox intf']]:
                for grp in mc_vals[col]:
                    self.step.genStep('Input invalid value "%s" to "%s" and verify error is displayed.' % (grp[0], col))
                    self.page.vtb.set(value={self.els['table cmn_match_criteria']: col+' '+grp[0]})
                    assert_true(msg_bar.is_displayed())
                    assert_equal(msg_bar.text, grp[1])
                    self.step.genStep('Click cancel and verify error msg is disappeared.')
                    self.page.be.text(ui_name=self.page.el['text hide_opt']).click(0.5)
                    self.page.be.button(ui_name=self.els['button cancel'], section=self.els['text smc']).click(0.5)
                    assert_false(msg_bar.is_displayed())
            else:
                for item in [self.els['inputbox cmn_source'], self.els['inputbox cmn_dst'],'']:
                    if col == self.els['checkbox port']:
                        cfg_str = self.els['checkbox protocol']+' tcp, '+ item + ' ' + col
                    elif col == self.els['checkbox app']:
                        cfg_str = self.els['checkbox protocol']+' ip, '+ item + ' ' + col
                    else:
                        cfg_str = item + ' ' + col
                    for grp in mc_vals[col]:
                        self.step.genStep('Input invalid value "%s" to "%s" and verify error is displayed.' % (grp[0], col+' '+item))
                        self.page.vtb.set(value={self.els['table cmn_match_criteria']: cfg_str+' '+grp[0]})
                        self.page.be.text(ui_name=self.page.el['text hide_opt']).click(0.5)
                        self.page.be.button(ui_name=self.els['button save'], section=self.els['text smc']).click(0.5)
                        assert_true(msg_bar.is_displayed())
                        if col in [self.els['checkbox ip_itl'],self.els['checkbox domain'],self.els['checkbox geo_loc']]:
                            if item == self.els['inputbox cmn_source']:
                                err_msg = 'The Source ' + grp[1]
                            elif item == self.els['inputbox cmn_dst']:
                                err_msg = 'The Destination ' + grp[1]
                            else:
                                err_msg = 'The ' + grp[1]
                        elif col in [self.els['checkbox port']]:
                            if item == self.els['inputbox cmn_source']:
                                err_msg = 'Source ' + grp[1]
                            elif item == self.els['inputbox cmn_dst']:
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
            self.step.genStep('Test validations for column "%s"' % col)
            valid_val = validations[col].pop()
            for grp in validations[col]:
                err = grp.pop()
                for invalid_val in grp:
                    self.step.genStep('Input an invalid value "%s". Verify err "%s" is displayed.' % (invalid_val, err))
                    self.page.vtb.set(value={col: invalid_val})
                    assert_true(msg_bar.is_displayed())
                    assert_equal(msg_bar.text, err)
                    self.step.genStep('Input a valid value. Verify error is disappeared.')
                    self.page.vtb.set(value={col:valid_val})
                    assert_false(msg_bar.is_displayed())
          

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
