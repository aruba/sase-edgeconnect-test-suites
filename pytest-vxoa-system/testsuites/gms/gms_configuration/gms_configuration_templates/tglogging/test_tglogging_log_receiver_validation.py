import pytest
from api.common.gms_dependency import *
import random
from api.common.table import Table as NewStyleTable

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tglogging,
    pytest.mark.test_tglogging_log_receiver_validation
]
class TestTGLoggingLogReceiverValidation(unittest.TestCase):
    """
    Negative test of "Log Receiver".
    author: tzhao
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.tg.switchTemplate(self.tg.be.el['gms_templates']['link tn_logging'])

    def test_TGLoggingLogReceiverValidation(self):
        
        self.el = self.tg.be.el['gms_templates_logging']
        self.loc_logging = self.tg.be.icon(attr=self.el['icon logging']).xpath
        self.table = NewStyleTable()
        
        self.step.genStep("Verify that Error msg is displayed when setting receiver ip with negative values.")
        neg_values = negValue("number", valid_range=[0,255], allow_null=True)
        neg_ip = self.drive_data['ip']
        valid_ip = genIpAddr(qty=9)
        neg_ip.append(valid_ip[0] + '.' + str(random.randint(0,255)))
        for i in neg_values:
            neg_ip.append(neg_ip[2] + str(i))
            neg_ip.append(neg_ip[2] + str(i))
        neg_ip.append('\ue003')
        
        self.tg.be.button(ui_name=self.el['button add'], section=self.loc_logging).click(1)
        for ip in neg_ip:
            self.step.genInfo("Set receiver ip with negative value %s." % ip)
            self.table.set(value={self.el['table hdr_receiver']: ip})
            assert_true(self.tg.be.text(ui_name=self.el['text err_msg_ip']).is_displayed())
        for ip in self.drive_data['ip_loopback']:
            self.step.genInfo("Set receiver ip with loopback IP %s." % ip)
            self.table.set(value={self.el['table hdr_receiver']: ip})
            assert_true(self.tg.be.text(ui_name=self.el['text err_msg_ip_loopback']).is_displayed())
            
        for ip in self.drive_data['ip_multicast']:
            self.step.genInfo("Set receiver ip with multicast IP %s." % ip)
            self.table.set(value={self.el['table hdr_receiver']: ip})
            assert_true(self.tg.be.text(ui_name=self.el['text err_msg_ip_multicast']).is_displayed())
                    
        self.table.set(value={self.el['table hdr_receiver']: valid_ip[0]})
        assert_false(self.tg.be.text(ui_name=self.el['text err_msg_ip']).is_displayed())
        
        self.step.genStep("Verify that Error msg is displayed when more than 8 receiver is added.")
        for i in range(8):
            self.tg.be.button(ui_name=self.el['button add'], section=self.loc_logging).click(1)
            self.table.set(value={self.el['table hdr_receiver']: valid_ip[i + 1]})
        assert_true(self.tg.be.text(ui_name=self.el['text err_msg_receiver']).is_displayed())
        self.tg.be.icon(attr=self.el['icon del_rule']).click(3)
        assert_false(self.tg.be.text(ui_name=self.el['text err_msg_receiver']).is_displayed())
        self.__delReceivers()
        
        self.step.genStep("Verify that Error msg is displayed when adding two receivers with same IP, one's facility is All, the other's is local*.")
        
        self.tg.be.button(ui_name=self.el['button add'], section=self.loc_logging).click(1)
        self.table.set(value={self.el['table hdr_facility']: self.drive_data['facility'][0]})
        self.tg.be.button(ui_name=self.el['button add'], section=self.loc_logging).click(1)
        self.table.set(value={self.el['table hdr_facility']: self.drive_data['facility'][1]})
        assert_true(self.tg.be.text(ui_name=self.el['text err_msg_facility']).is_displayed())
        self.__delReceivers()
        
        self.step.genStep("Verify that only one receiver is added when adding two receivers with same IP, Facility and Min Severity")
        self.tg.be.button(ui_name=self.el['button add'], section=self.loc_logging).click(1)
        self.tg.be.button(ui_name=self.el['button add'], section=self.loc_logging).click(1)
        assert_true(self.tg.be.text(ui_name=self.el['text err_msg_same_receiver']).is_displayed())
        
        
    def __delReceivers(self):
        rule_num = len(self.table.data())
        while  rule_num != 0:
            self.tg.be.icon(attr=self.el['icon del_rule']).click()
            rule_num -= 1

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
