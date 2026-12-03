import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.optpolicy,
    pytest.mark.TestOptimizationPolicyRuleSearch
]
class TestOptimizationPolicyRuleSearch(unittest.TestCase):
    """
    Verify the function of "Search" field works well.
    author:tzhao
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.opt = Optimization()
       
    def test_optimizationpolicyRuleSearch(self):
        col = self.opt.el['table hdr_match_criteria']
        rule_ips = self.drive_data['src_ip']
        rule_subnets = self.drive_data['subnet']
        rule_ip_subnets = [rule_ips[0] + '/' + rule_subnets[0], rule_ips[1] + '/' + rule_subnets[1]]
        self.opt.delAllRules()
        
        self.step.genStep("Add two rule and update 'Source IP/Subnet' with %s." % rule_ip_subnets)
        self.opt.be.button(ui_name=self.opt.ens['button add_rule']).click()
        self.opt.tb.set(value={col: "Source IP/Subnet %s" % rule_ip_subnets[0]})
        self.opt.be.button(ui_name=self.opt.ens['button add_rule']).click()
        self.opt.tb.set(value={col: "Dest IP/Subnet %s" % rule_ip_subnets[1]})
        
        self.step.genStep("Verify that the new rules are added successfully.")
        table_ips = self.opt.tb.data(columns=[col])
        assert_true(["Source IP/Subnet %s" % rule_ip_subnets[0]] in table_ips)
        assert_true(["Dest IP/Subnet %s" % rule_ip_subnets[1]] in table_ips)
        self.step.genInfo("Apply changes.")
        self.opt.be.button(ui_name=self.opt.ens['button apply']).click()
        self.opt.waitWaitingDialogInvisiable()

        self.step.genStep("Input %s to Search Field separated and Verify that rules is filtered correctly." % rule_ip_subnets)
        self.opt.be.inputbox(ui_name=self.opt.ens['inputbox def_search']).set(value="Source IP/Subnet %s" % rule_ip_subnets[0] + '\ue007')
        time.sleep(3)
        table_filtered = self.opt.tb.data(columns=[col])
        assert_true(len(table_filtered) == 1)
        assert_true(["Source IP/Subnet %s" % rule_ip_subnets[0]] in table_filtered)
            
        self.step.genStep("Empty Search Field and Verify that all the rules are displayed")
        self.opt.be.inputbox(ui_name=self.opt.ens['inputbox def_search']).set(value='' + '\ue007')
        time.sleep(3)
        table_filtered = self.opt.tb.data(columns=[col])
        assert_true(assertRecordsEqual(table_filtered, table_ips))
        
    def tearDown(self):
        try:
            self.opt.delAllRules()
            self.step.genInfo("Apply changes.")
            self.opt.be.button(ui_name=self.opt.ens['button apply']).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit() 
