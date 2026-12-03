import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.qospolicy,
    pytest.mark.test_qospolicy_rule_search
]
class TestQospolicyRuleSearch(unittest.TestCase):
    """
    Verify the function of "Search" field works well.
    author:tzhao
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.qos = QoS()
       
    def test_qospolicyRuleSearch(self):
        col = self.qos.el['table hdr_match_criteria']
        rule_ips = self.drive_data['src_ip']
        rule_subnets = self.drive_data['subnet']
        rule_ip_subnets = [rule_ips[0] + '/' + rule_subnets[0], rule_ips[1] + '/' + rule_subnets[1]]

        self.qos.delAllRules()
        
        self.step.genStep("Add two rule and update 'Source IP/Subnet' with %s." % rule_ip_subnets)
        for i in range(2):
            self.qos.be.button(ui_name=self.qos.ens['button add_rule']).click()
            self.qos.tb.set(value={col: 'Source IP/Subnet %s' % rule_ip_subnets[i]})
        
        self.step.genStep("Verify that the new rules are added successfully.")
        table_ips = self.qos.tb.data(columns=[col])
        for i in range(2):
            self.step.genInfo("ip%s: %s." % (i, rule_ip_subnets[i]))
            assert_true(['Source IP/Subnet %s' % rule_ip_subnets[i]] in table_ips)
        
        self.step.genStep("Input %s to Search Field separated and Verify that rules is filtered correctly." % rule_ip_subnets)
        for i in range(2):
            self.qos.be.inputbox(ui_name=self.qos.ens['inputbox def_search']).set(value=rule_ip_subnets[i] + '\ue007')
            time.sleep(3)
            table_filtered = self.qos.tb.data(columns=[col])
            assert_true(len(table_filtered) == 1)
            assert_true(['Source IP/Subnet %s' % rule_ip_subnets[i]] in table_filtered)
            assert_true(['Source IP/Subnet %s' % rule_ip_subnets[(i + 1) % 2]] not in table_filtered)
            
        self.step.genStep("Empty Search Field and Verify that all the rules are displayed")
        self.qos.be.inputbox(ui_name=self.qos.ens['inputbox def_search']).set(value='' + '\ue007')
        time.sleep(3)
        table_filtered = self.qos.tb.data(columns=[col])
        assert_true(assertRecordsEqual(table_filtered, table_ips))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit() 
