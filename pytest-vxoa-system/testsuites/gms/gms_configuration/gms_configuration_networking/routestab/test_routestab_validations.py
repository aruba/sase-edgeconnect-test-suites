import lab_credentials
import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.routestab,
    pytest.mark.test_routestab_validations
]
class TestRoutesTabValidations(unittest.TestCase):
    """
    sel-1338:Validations for "Subnet", "Next-hop IP", "Source IP", "Metric"
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.report = RoutesTab()
        self.tree = DynaTree()
        self.menu = Menu()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.sp = ApMgmGlobals.getAppliance()
        self.tree.select("%s (%s)" % (self.sp['mgmt_addr'], self.sp['name'].upper()))
        self.report.waitWaitingDialogInvisiable()
        self.raw_rest = applianceGet(self.report.rest)
        self.invalid_str = genRandomChar('alphabet',length=3)
        self.mgmt_vals = {self.report.el['table mgmt_subnet']:[['1.1.256.0/24', self.report.el['text invalid_val1']],
                                                               [(lab_credentials.get('ip_0011') + '/8'), self.report.el['text invalid_val2']],
                                                               [(lab_credentials.get('ip_2726') + '/8'), self.report.el['text invalid_val3']],
                                                               [(('224.0.0.0/8')), self.report.el['text invalid_val4']],
                                                               [(lab_credentials.get('ip_0011') + '/33'), self.report.el['text invalid_val5'] % "33"],
                                                               ['%s/8' % self.invalid_str, self.report.el['text invalid_val1']],
                                                               [(lab_credentials.get('ip_0012') + '/%s') % self.invalid_str, self.report.el['text invalid_val5'] % self.invalid_str],
                                                               [('::/0'), self.report.el['text invalid_val1']],
                                                               ['%s/32' % genIpAddr()[0]]],
                         self.report.el['table mgmt_nexthop_ip']:[['1.1.1.256', self.report.el['text invalid_val1']],
                                                                  [(lab_credentials.get('ip_2726')), self.report.el['text invalid_val3']],
                                                                  [(('224.0.0.0')), self.report.el['text invalid_val4']],
                                                                  [self.invalid_str, self.report.el['text invalid_val1']],
                                                                  [(lab_credentials.get('ip6_0014')), self.report.el['text invalid_val1']],
                                                                  [(('0.0.0.0')), self.report.el['text invalid_val6']],
                                                                  [genIpAddr()[0]]],
                         self.report.el['table mgmt_src_ip']:[['1.1.1.256', self.report.el['text invalid_val1']],
                                                              [(lab_credentials.get('ip_2726')), self.report.el['text invalid_val3']],
                                                              [(('224.0.0.0')), self.report.el['text invalid_val4']],
                                                              [self.invalid_str, self.report.el['text invalid_val1']],
                                                              [(lab_credentials.get('ip6_0014')), self.report.el['text invalid_val1']],
                                                              [genIpAddr()[0]]],
                         self.report.el['table mgmt_metric']:[[self.invalid_str, self.report.el['text invalid_val7']],
                                                              ['251', self.report.el['text invalid_val8']],
                                                              [str(random.randint(0,250))]]}
        self.lan_vals = {self.report.el['table lan_subnet']:[['1.1.256.0/24', self.report.el['text invalid_val1']],
                                                             [(lab_credentials.get('ip_0011') + '/8'), self.report.el['text invalid_val2']],
                                                             [(lab_credentials.get('ip_2726') + '/8'), self.report.el['text invalid_val3']],
                                                             [(('224.0.0.0/8')), self.report.el['text invalid_val4']],
                                                             [(lab_credentials.get('ip_0011') + '/33'), self.report.el['text invalid_val5'] % "33"],
                                                             [(lab_credentials.get('ip_0012') + '/%s') % self.invalid_str, self.report.el['text invalid_val5'] % self.invalid_str],
                                                             ['%s/32' % genIpAddr()[0]]],
                         self.report.el['table lan_nexthop_ip']:[['1.1.1.256', self.report.el['text invalid_val1']],
                                                                 [(lab_credentials.get('ip_2726')), self.report.el['text invalid_val3']],
                                                                 [(('224.0.0.0')), self.report.el['text invalid_val4']],
                                                                 [self.invalid_str, self.report.el['text invalid_val1']],
                                                                 [(('0.0.0.0')), self.report.el['text invalid_val1']],
                                                                 [genIpAddr()[0], self.report.el['text invalid_val9'] if len(self.raw_rest['lanIfs']) >=2 else self.report.el['text invalid_val9_1']],
                                                                 [self.raw_rest['lanIfs'][0]['ipaddr']]],
                         self.report.el['table lan_metric']:[[self.invalid_str, self.report.el['text invalid_val7']],
                                                             ['256', self.report.el['text invalid_val10']],
                                                             ['0', self.report.el['text invalid_val10']],
                                                             ['\ue007', self.report.el['text invalid_val11']],
                                                             [str(random.randint(1,255))]]}
        
    def test_RoutesTabValidations(self):
        
        self.apply_btn = self.report.be.button(ui_name=self.report.el['button def_apply'])
        self.cancel_btn = self.report.be.button(ui_name=self.report.el['button def_cancel'])
        self.msg_bar = self.report.be.icon(attr=self.report.be.el['common_element']['icon global_msg'])
        
        self.__validate(self.mgmt_vals)
        self.__validate(self.lan_vals, False)
        
        self.step.genStep("Add routes with same subnet and metric for LAN table.")
        self.report.be.button(ui_name=self.report.el['button def_add'], section=self.report.el['text lan']).click()
        subnet = "%s/32" % genIpAddr()[0]
        nh = self.raw_rest['lanIfs'][0]['ipaddr']
        ift =  self.raw_rest['lanIfs'][0]['ifname']
        metric = str(random.randint(1,255))
        val = [subnet, nh, ift, metric]
        self.report.be.button(ui_name=self.report.el['button def_add'], section=self.report.el['text lan']).click()
        self.report.tb_lan.set(value=val)
        self.report.be.button(ui_name=self.report.el['button def_add'], section=self.report.el['text lan']).click()
        self.report.tb_lan.set(value=val)
        self.step.genStep("Verify error '%s' is displayed." % self.report.el['text invalid_val12'] % (subnet, metric))
        assert_true(self.msg_bar.is_displayed())
        assert_equal(self.msg_bar.text, self.report.el['text invalid_val12'] % (subnet, metric))
        
    def __validate(self, values, mgmt=True):
        table = self.report.tb_mgmt if mgmt else self.report.tb_lan
        add_btn = self.report.be.button(ui_name=self.report.el['button def_add'], section=self.report.el['text mgmt'] if mgmt else self.report.el['text lan'])
        self.step.genStep("Click on button '%s' to add a rule." % self.report.el['button def_add'])
        add_btn.click()
        for col, vals in list(values.items()):
            valid_value = vals[-1][0]
            for invalid_val, err in vals[:-1]:
                self.step.genStep("Input invalid value '%s' for field '%s'." % (invalid_val, col))
                if err in [self.report.el['text invalid_val6'],self.report.el['text invalid_val8'],self.report.el['text invalid_val9'],self.report.el['text invalid_val9_1']]:
                    table.delete()
                    add_btn.click()
                    table.set(value={self.report.el['table mgmt_subnet']:"%s/32" % genIpAddr()[0]})
                    if err == self.report.el['text invalid_val8']:
                        table.set(value={self.report.el['table mgmt_nexthop_ip']:genIpAddr()[0]})
                    table.set(value={col:invalid_val})
                    self.step.genStep("Click on button Apply.")
                    self.apply_btn.click()
                    self.report.waitWaitingDialogInvisiable()
                else:
                    table.set(value={col:invalid_val})
                self.step.genStep("Verify error '%s' is displayed." % err)
                assert_true(self.msg_bar.is_displayed())
                assert_true(err in self.msg_bar.text)
                self.step.genStep("Input valid value '%s' for field '%s'." % (valid_value, col))
                table.set(value={col:valid_value})
                if err in [self.report.el['text invalid_val6'],self.report.el['text invalid_val8'],self.report.el['text invalid_val9'],self.report.el['text invalid_val9_1']]:
                    self.step.genStep("Click on button Apply.")
                    self.apply_btn.click()
                    self.report.waitWaitingDialogInvisiable()
                    self.step.genStep("Verify change is applied successfully.")
                    assert_true(self.msg_bar.is_displayed())
                    assert_equal(self.msg_bar.text, self.report.el['text apply_success'])
                    table.delete()
                    add_btn.click()
                else:
                    self.step.genStep("Verify no error is displayed.")
                    assert_false(self.msg_bar.is_displayed())
        table.delete()

    def tearDown(self):
        try:
            self.step.genStep("Restore all settings.")
            self.report.tb_mgmt.delete()
            self.report.tb_lan.delete()
            self.apply_btn.click()
            self.report.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
