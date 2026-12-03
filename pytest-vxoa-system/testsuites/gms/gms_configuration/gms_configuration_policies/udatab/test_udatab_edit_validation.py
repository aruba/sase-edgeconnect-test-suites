import lab_credentials
import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.udatab,
    pytest.mark.test_udatab_edit_validation
]
class TestUDATabEditValidation(unittest.TestCase):
    """
    Validations for UDA tab Edit dialog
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
        self.report = UDATab()
        self.report.vel = self.report.be.el['vxoa_conf_app_user_defined']
        self.common_el = self.report.be.el['common_element']
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
    def test_UDATabEditValidation(self):
        self.step.genStep("click edit icon")
        self.report.tb.select(row=1,column=self.report.el['table edit'],click=10)
        self.edit_sec = self.report.be.icon(attr=self.common_el['icon edit_dialog'], attr_partial=False)
        self.edit_section = self.edit_sec.xpath
        self.report.vtb = self.report.tb(table=self.edit_section)

        msg_bar = self.report.be.icon(attr=self.common_el['icon global_msg'])
    
        self.step.genStep('Add an entry')
        self.report.be.button(ui_name=self.report.vel['button add_rule']).click()
        self.report.vtb.set(value={self.report.vel['table hdr_proto']:'tcp'})#Enable Source/Dest Port/Range field
        
        self.step.genStep('Generate values for validation')
        info = {self.report.vel['table hdr_prio']:{self.report.vel['text invalid_priority1']:['\ue003', genRandomChar('alphabet',length=1), '&', random.randint(1,50000), False], 
                                                self.report.vel['text invalid_priority2']:['0', '50001', random.randint(1,50000), False]},
                self.report.vel['table hdr_app']:{self.report.vel['text invalid_application1']:['\ue003', genRandomChar('alphabet', 8), False],
                                               self.report.vel['text invalid_application2']:[genRandomChar('alphabet', 65), genRandomChar('alphabet', 8), False],
                                               self.report.vel['text invalid_application3']:['&', genRandomChar('alphabet', 8), False]},
                self.report.vel['table hdr_src_ip']:{self.report.vel['text invalid_src_dest_ip1'] % '':['\ue003', ('0.0.0.0/16, 0.0.0.0/24, 0.0.0.0/32'), False],
                                                  self.report.vel['text invalid_src_dest_ip1']:[(lab_credentials.get('ip_0013')), '::/16,::/24,::/32', True],
                                                  self.report.vel['text invalid_src_dest_ip2']:['1.1.1/8', ('0.0.0.0/0'), True],
                                                  self.report.vel['text invalid_src_dest_ip3']:[(lab_credentials.get('ip_0013') + '/0'), ('0.0.0.0/0'), False],
                                                  self.report.vel['text invalid_src_dest_ip4']:[(lab_credentials.get('ip_0012') + '-256'), ('0.0.0.0/0'), False],
                                                  self.report.vel['text invalid_src_dest_ip5']:[(lab_credentials.get('ip_0012') + '/33'), ('0.0.0.0/0'), False],
                                                  self.report.vel['text invalid_src_dest_ip6']:[(lab_credentials.get('ip_0012') + '/-300'), ('0.0.0.0/0'), False],
                                                  self.report.vel['text invalid_src_dest_ip7']:[('0.0.0.0/0 ' + lab_credentials.get('ip_0012') + '/24'), (lab_credentials.get('ip_0012') + '/24 0.0.0.0/0'), ('0.0.0.0/0'), False]},
                self.report.vel['table hdr_dest_ip']:{self.report.vel['text invalid_src_dest_ip1'] % '':['\ue003', ('0.0.0.0/16, 0.0.0.0/24, 0.0.0.0/32'), False],
                                                  self.report.vel['text invalid_src_dest_ip1']:[(lab_credentials.get('ip_0013')), '::/16,::/24,::/32', True],
                                                  self.report.vel['text invalid_src_dest_ip2']:['1.1.1/8', ('0.0.0.0/0'), True],
                                                  self.report.vel['text invalid_src_dest_ip3']:[(lab_credentials.get('ip_0013') + '/0'), ('0.0.0.0/0'), False],
                                                  self.report.vel['text invalid_src_dest_ip4']:[(lab_credentials.get('ip_0012') + '-256'), ('0.0.0.0/0'), False],
                                                  self.report.vel['text invalid_src_dest_ip5']:[(lab_credentials.get('ip_0012') + '/33'), ('0.0.0.0/0'), False],
                                                  self.report.vel['text invalid_src_dest_ip6']:[(lab_credentials.get('ip_0012') + '/-300'), ('0.0.0.0/0'), False],
                                                  self.report.vel['text invalid_src_dest_ip7']:[('0.0.0.0/0 ' + lab_credentials.get('ip_0012') + '/24'), (lab_credentials.get('ip_0012') + '/24 0.0.0.0/0'), ('0.0.0.0/0'), False]},
                self.report.vel['table hdr_src_port']:{self.report.vel['text invalid_src_dest_port1'] % '':['\ue003', '3,45,456,56564', False],
                                                    self.report.vel['text invalid_src_dest_port1']:['65536', genRandomChar('alphabet',length=1), '&', random.randint(0,65535), True],
                                                    self.report.vel['text invalid_src_dest_port4']:["6-65536", random.randint(0,65535), True],
                                                    self.report.vel['text invalid_src_dest_port3']:["0-6", random.randint(0,65535), True]},
                self.report.vel['table hdr_dest_port']:{self.report.vel['text invalid_src_dest_port1'] % '':['\ue003', '3,45,456,56564', False],
                                                    self.report.vel['text invalid_src_dest_port1']:['65536', genRandomChar('alphabet',length=1), '&', random.randint(0,65535), True],
                                                    self.report.vel['text invalid_src_dest_port4']:["6-65536", random.randint(0,65535), True],
                                                    self.report.vel['text invalid_src_dest_port3']:["0-6", random.randint(0,65535), True]}}
        
        for col,err_val in list(info.items()):
            is_textarea = "Source " in col or "Dest " in col
            for err, vals in list(err_val.items()):
                is_combined_msg = vals.pop()
                valid_val = vals.pop()
                for val in vals:
                    self.step.genStep('Set invalid value "%s" for field "%s"' % (val, col))
                    if is_textarea:
                        self.report.vtb.select(column=col)
                        self.report.be.textarea(comment=col).set(val)
                    else:
                        self.report.vtb.set(value={col:val})
                    if is_combined_msg: exp_err = err % val
                    else: exp_err = err
                    self.step.genStep('Error "%s" should be displayed' % exp_err.strip())
                    assert_true(msg_bar.is_displayed())
                    assert_equal(msg_bar.text, exp_err.strip())
                    if is_textarea:
                        self.report.be.textarea(comment=col).set(valid_val)
                        assert_false(msg_bar.is_displayed())
                        self.report.be.button(ui_name='Close',section=("xpath","/descendant::*[./textarea and .//button[.//text()[normalize-space() = 'Close']]]")).click()
                    else:
                        self.report.vtb.set(value={col:valid_val})
                        assert_false(msg_bar.is_displayed())
        
        self.step.genStep("Add uda rules with same priority.")
        self.report.vtb.delete()
        pri = random.randint(1,50000)
        self.report.be.button(ui_name=self.report.vel['button add_rule']).click()
        self.report.vtb.set(value={self.report.vel['table hdr_prio']:pri})
        self.report.be.button(ui_name=self.report.vel['button add_rule']).click()
        self.report.vtb.set(value={self.report.vel['table hdr_prio']:pri})
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.report.vel['text invalid_priority3'])
    
    def tearDown(self):
        try:
            self.report.be.button(ui_name=self.common_el['button close_dialog'], section=self.edit_section).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
