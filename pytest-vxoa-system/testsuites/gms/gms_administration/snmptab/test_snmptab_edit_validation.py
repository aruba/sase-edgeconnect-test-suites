import lab_credentials
import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.snmptab,
    pytest.mark.test_snmptab_edit_validation
]
class TestSNMPTabEditValidation(unittest.TestCase):
    """
    Validations for SNMP tab Edit dialog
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
        self.report = SNMPTab()
        self.report.vel = self.report.be.el['vxoa_admin_snmp']
        self.common_el = self.report.be.el['common_element']
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
    def test_SNMPTabEditValidation(self):
        self.step.genStep("click edit icon")
        self.report.tb.select(row=1,column=self.report.el['table edit'],click=10)
        self.edit_sec = self.report.be.icon(attr=self.common_el['icon edit_dialog'], attr_partial=False)
        self.edit_section = self.edit_sec.xpath

        self.msg_bar = self.report.be.icon(attr=self.common_el['icon global_msg'])
        self.report.be.checkbox(ui_name=self.report.vel["checkbox enable_snmp"], ignore_hidden=True, section=self.edit_section).set(True)
        time.sleep(3)
        dtc = self.report.be.inputbox(ui_name=self.report.vel['inputbox default_trap_community'], ignore_hidden=True)
        roc = self.report.be.inputbox(ui_name=self.report.vel['inputbox read_only_community'], ignore_hidden=True)
        add_trap = self.report.be.button(ui_name=self.report.vel["button add"], section=self.report.be.icon(attr=self.report.vel['icon addcontain'], ignore_hidden=True).xpath)
        trap_tb = self.report.tb(table=self.report.be.icon(attr=self.report.vel['icon trap_table'], ignore_hidden=True).xpath)
        add_snmpv3 = self.report.be.button(ui_name=self.report.vel['button add'], section=self.report.be.icon(attr=self.report.vel['icon v3_add']).xpath)
        snmpv3_tb = self.report.tb(table=self.edit_section)
        cancel = self.report.be.button(ui_name=self.report.vel['button cancel'], section=self.edit_section)
        
        self.step.genStep("Clear inputbox '%s'." % self.report.vel['inputbox default_trap_community'])
        dtc.set('\ue003')
        self.__verify(self.report.vel['text alert_default_trap_community'])
        dtc.set(genRandomChar('alphabet', 8))
        
        self.step.genStep("Clear inputbox '%s'." % self.report.vel['inputbox read_only_community'])
        roc.set('\ue003')
        self.__verify(self.report.vel['text alert_read_only_community'])
        roc.set(genRandomChar('alphabet', 8))
        
        self.step.genStep("Add two snmp v3 entries with same username.")
        user_name = genRandomChar('alphabet', 8)
        add_snmpv3.click()
        snmpv3_tb.set(value={self.report.vel['table v3_username']:user_name})
        add_snmpv3.click()
        snmpv3_tb.set(value={self.report.vel['table v3_username']:user_name})
        self.__verify(self.report.vel["text validation_username_dup"])
        snmpv3_tb.delete()
        
        self.step.genStep("Add snmp v3 entry with invalid username.")
        invalid_user_name = genRandomChar('spec_char', 8)
        add_snmpv3.click()
        snmpv3_tb.set(value={self.report.vel['table v3_username']:invalid_user_name})
        self.__verify(self.report.vel['text validation_username_spec'])
        snmpv3_tb.set(value={self.report.vel['table v3_username']:'\ue003'})
        self.__verify(self.report.vel['text validation_username_empty'])
        snmpv3_tb.delete()
        
        self.step.genStep("Add snmp v3 entry with shorter authentication and privacy password.")
        add_snmpv3.click()
        snmpv3_tb.set(value={self.report.vel['table v3_username']:user_name, self.report.vel['table v3_auth_password']:genRandomChar('alphabet', 7)})
        self.__verify(self.report.vel['text alert_auth_psw'])
        snmpv3_tb.set(value={self.report.vel['table v3_username']:user_name, self.report.vel['table v3_auth_password']:genRandomChar('alphabet', 8), self.report.vel['table v3_pri_password']:genRandomChar('alphabet', 7)})
        self.__verify(self.report.vel['text alert_pri_psw'])
        snmpv3_tb.delete()
        
        self.step.genStep("Add two snmp traps with same hosts.")
        ip = genIpAddr()[0]
        trap_tb.delete()
        add_trap.click()
        trap_tb.set(value={self.report.vel['table tr_host']:ip})
        add_trap.click()
        trap_tb.set(value={self.report.vel['table tr_host']:ip})
        self.__verify(self.report.vel["text alert_dup_ip"])
        trap_tb.delete()
        
        self.step.genStep("Add snmp trap with invalid hosts.")
        invalid_settings = {self.report.vel['text alert_invalid_host']:[random.randint(0,256), "%s.%s" % (random.randint(0,256), random.randint(0,256)), "%s.%s.%s" % (random.randint(1,256), random.randint(0,256), random.randint(0,256)), "0.%s.%s.%s" % (random.randint(0,256), random.randint(0,256), random.randint(0,256)), "1.1.1.%s" % random.randint(256,300), "1.1.%s.1" % random.randint(256,300), "1.%s.1.1" % random.randint(256,300), "%s.1.1.1" % random.randint(256,300), (lab_credentials.get('ip_0013') + "/"), "1.1/1.1"],
                            self.report.vel['text alert_loopback_addr']:[(lab_credentials.get('ip_2727'))],
                            self.report.vel['text alert_multicast_addr']:[(lab_credentials.get('ip_3155')), (lab_credentials.get('ip_3140')), (lab_credentials.get('ip_3149'))]}
        add_trap.click()
        for err, ips in list(invalid_settings.items()):
            for ip in ips:
                trap_tb.set(value={self.report.vel['table tr_host']:ip})
                self.__verify(err)
    
    def __verify(self, error):
        self.step.genStep("Verify error '%s' is displayed." % error)
        assert_true(self.msg_bar.is_displayed())
        assert_equal(self.msg_bar.text, error)
        
    def tearDown(self):
        try:
            self.report.be.button(ui_name=self.common_el['button close_dialog'], section=self.edit_section).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
