import lab_credentials
import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.wccptab,
    pytest.mark.test_wccptab_edit_validation
]
class TestWCCPTabEditValidation(unittest.TestCase):
    """
    Validations for WCCP tab Edit dialog
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tree = DynaTree()
        self.app = ApMgmGlobals.getAppliance()
        self.app_name = self.app['mgmt_addr'] + ' ' + '(' + self.app['name'].upper() + ')'
        self.tree.select(self.app_name)
        self.menu = Menu()
        self.report = WccpTab()
        self.report.vel = self.report.be.el['vxoa_conf_wccp']
        self.common_el = self.report.be.el['common_element']
        spsession = ApplianceSession(self.app)
        assert_true(setSystemMode(spsession, 'router'))
        spsession.close()
        spsession2 = ApplianceSession(self.app)
        spsession2.execute("wccp %s router %s protocol tcp interface wan0" % (random.randint(50, 100), genIpAddr()[0]))
        spsession2.close()
        time.sleep(10)
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
    def test_WCCPTabEditValidation(self):
        self.step.genStep("click edit icon")
        self.report.tb.select(row=1,column=self.report.el['table edit'],click=10)
        self.edit_sec = self.report.be.icon(attr=self.common_el['icon edit_dialog'], attr_partial=False)
        self.edit_section = self.edit_sec.xpath
        self.report.vtb = self.report.tb(table=self.edit_section)
        
        msg_bar = self.report.be.icon(attr=self.common_el['icon global_msg'])
        
        self.step.genStep('Add an entry.')
        self.report.be.button(ui_name=self.report.vel['button def_add_sg']).click(1)
        
        invalid_tb_val = {self.report.vel['table gid']:[[genRandomChar('alphabet',1), genRandomChar('spec_char',1), random.randint(51,255), self.report.vel['text error_invalid_gid2']],
                                             [random.randint(0,50), random.randint(256,300), '\ue007', random.randint(51,255), self.report.vel['text error_invalid_gid1']]],
                          self.report.vel['table router_ip']:[[(lab_credentials.get('ip_2726')), genIpAddr()[0], self.report.vel['text error_loopback_ip']],
                                                   [('224.0.0.0'), genIpAddr()[0], self.report.vel['text error_multicast_ip']],
                                                   ['d', '5', '%', '1.1.1.256', genIpAddr()[0], self.report.vel['text error_invalid_ip']]]}
        
        for key, vals in list(invalid_tb_val.items()):
            self.step.genStep('Validation for "%s".' % key)
            for val in vals:
                invalid_msg = val.pop()
                valid_val = val.pop()
                for i in val:
                    self.step.genStep('Input invalid value "%s".' % i)
                    self.report.vtb.set(value={key:i})
                    self.step.genStep('Verify error msg "%s" is displayed.' % invalid_msg)
                    assert_true(msg_bar.is_displayed())
                    assert_equal(msg_bar.text, invalid_msg)
                    self.step.genStep('Input a valid one.')
                    self.report.vtb.set(value={key:valid_val})
                    self.step.genStep('Verify invalid message is disappeared.')
                    assert_false(msg_bar.is_displayed())
        
        self.step.genStep('Open "%s" dialog.' % self.report.vel['table adv_settings'])
        self.report.be.icon(attr=self.report.vel['icon detail'], section=self.report.vtb.select(column=self.report.vel['table adv_settings'])['xpath']).click(2)
        
        invalid_dlg_val = {self.report.vel['inputbox sgd_weight']:[[genRandomChar('alphabet',1), genRandomChar('spec_char',1), self.report.vel['text error_invalid_weight1']],
                                                           ['-1', '101', self.report.vel['text error_invalid_weight2']]],
                           self.report.vel['inputbox sgd_priority']:[[genRandomChar('alphabet',1), genRandomChar('spec_char',1), self.report.vel['text error_invalid_priority1']],
                                                             ['-1', '256', self.report.vel['text error_invalid_priority2']]]}
        
        for key, vals in list(invalid_dlg_val.items()):
            self.step.genStep('Validation for "%s".' % key)
            for val in vals:
                invalid_msg = val.pop()
                for i in val:
                    if key == self.report.vel['inputbox sgd_weight']:n = 1
                    else:n =2
                    self.step.genStep('Input invalid value "%s".' % i)
                    self.report.be.inputbox(ui_name=key, num=n, section = self.report.vel['section svr_grp_adv_settings']).set(i)
                    self.step.genStep('Click on button "%s".' % self.report.vel['button ok'])
                    self.report.be.button(ui_name=self.report.vel['button ok']).click()
                    self.step.genStep('Verify error msg "%s" is displayed.' % invalid_msg)
                    assert_true(msg_bar.is_displayed())
                    assert_equal(msg_bar.text, invalid_msg)
                    self.step.genStep('Close the global message bar.')
                    self.report.be.icon(attr=self.report.be.el['common_element']['icon global_msg_close'], section=msg_bar.xpath)
        
        self.step.genStep('Close the dialog.')
        self.report.be.button(ui_name=self.report.vel['button def_cancel'], section=self.report.vel['section svr_grp_adv_settings']).click(2)
        
        self.step.genStep('Add entries with duplicated group id.')
        gid = random.randint(51,255)
        self.report.be.button(ui_name=self.report.vel['button def_add_sg']).click(1)
        self.report.vtb.set(value={self.report.vel['table gid']:gid})
        self.report.be.button(ui_name=self.report.vel['button def_add_sg']).click(1)
        self.report.vtb.set(value={self.report.vel['table gid']:gid})
        
        self.step.genStep('Verify error message "%s" is displayed.' % self.report.vel['text error_dup_gid'])
        assert_true(msg_bar.is_displayed())
        assert_true(msg_bar.text, self.report.vel['text error_dup_gid'])
        
    def tearDown(self):
        try:
            spsession = ApplianceSession(self.app)
            assert_true(setSystemMode(spsession, 'bridge'))
            spsession.close()
            self.report.be.button(ui_name=self.common_el['button close_dialog'], section=self.edit_section).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
