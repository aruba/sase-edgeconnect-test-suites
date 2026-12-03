import pytest
from api.common.gms_dependency import *
from api.common.globals import ApMgmGlobals

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.configurationhistory,
    pytest.mark.test_configuration_history_compare
]
class TestConfigurationHistoryCompare(unittest.TestCase):
    """
    Verify the button 'compare' work well in Configuration History tab
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tree = DynaTree()
        self.ba = BackupApp()
        self.gms_menu = Menu()
        self.report = ConfigurationHistoryTab()

    def test_configurationHistoryCompare(self):
        test_app = ApMgmGlobals.getAppliance()
        test_othe_app = ApMgmGlobals.getOtherAppliance()
        self.sess1 = ApplianceSession(test_app)
        self.sess2 = ApplianceSession(test_othe_app)
        self.sess1.execute('system location xyz')
        self.sess1.execute('write memory')
        self.sess2.execute('banner login abc')
        self.sess2.execute('write memory')
        
        self.step.genStep("Select two appliance")
        self.tree.select(self.report.tl['link tree_root'])
        
        self.step.genStep('Delete the old data in Configuration History .')
        self.gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        self.report.delCfg()
        self.report.be.button(ui_name=self.report.el['button close'], section=self.report.el['text title']).click()
        
        self.step.genStep('Backup appliance in Maintenance.')
        self.ba.openBackupDlg()
        comment = self.ba.genBackupComment()
        self.ba.doBackupApp(comment)
        btn_close = self.ba.be.button(ui_name=self.ba.elb['button close'], section=self.ba.elb['section backup'])
        self.ba.waitBtnClickable(btn_close)
        btn_close.click()
        
        self.step.genStep('Open the Configuration History dialog directly.')
        self.gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        
        self.step.genStep('Select one records to compare.The button Compare is disabled')
        self.report.tb.select(row= 1,click=1)
        assert_false(self.report.be.button(ui_name=self.report.el['button compare']).is_enabled())
        
        self.step.genStep('Select two records to compare.')
        self.report.tb.select(row=[1,2],click=1)
        assert_true(self.report.be.button(ui_name=self.report.el['button compare']).is_enabled())
        self.report.be.button(ui_name=self.report.el['button compare'], section=self.report.el['text title']).click()
        
        ui_data = self.report.tb.data(columns = [self.report.el['table host_name'],self.report.el['table file_name'],self.report.el['table backup_time']])
        compare_title_1= ui_data[0][0] +" " + ui_data[0][1]+" " + ui_data[0][2]
        compare_title_2= ui_data[1][0] +" " + ui_data[1][1]+" " + ui_data[1][2]
        compare_result = self.report.be.icon(attr=self.report.el['icon compare_result']).text
        self.step.genInfo('compare_result== %s.' %compare_result)
        
        self.step.genStep('Compare every line')
        compare_table = self.report.parseTable()
        attr_left = compare_table[0]
        attr_right = compare_table[1]
        tb_text_left = compare_table[2]
        tb_text_right = compare_table[3]
        left_len = len(tb_text_left)
        right_len = len(tb_text_right)
        
        self.step.genInfo('attr_left== %s.' %attr_left)
        self.step.genInfo('attr_right== %s.' %attr_right)
        self.step.genInfo('tb_text_left== %s.' %tb_text_left)
        self.step.genInfo('tb_text_right== %s.' %tb_text_right)
        self.step.genInfo('tb_text_left len== %s.' %len(tb_text_left))
        self.step.genInfo('tb_text_right len== %s.' %len(tb_text_right))
        
        for i in range(len(tb_text_left)):
            self.step.genInfo('i== %s.' %i)
            if tb_text_left[i] == tb_text_right[i] and tb_text_left[i].strip() != "" and tb_text_right[i].strip() !="":
                self.step.genInfo('tb_text_left[i]== %s.' %tb_text_left[i])
                self.step.genInfo('tb_text_right[i]== %s.' %tb_text_right[i])
                self.step.genInfo('attr_left[i]== %s.' %attr_left[i])
                self.step.genInfo('attr_right[i]== %s.' %attr_right[i])
                assert_equal(attr_left[i],"equal")
                assert_equal(attr_right[i],"equal")
            
            elif tb_text_left[i].strip() == "" and tb_text_right[i].strip() =="":
                self.step.genInfo('empty===empty')
                
            elif tb_text_left[i].strip() != "" and tb_text_right[i].strip() !="":
                self.step.genInfo('tb_text_left[i]== %s.' %tb_text_left[i])
                self.step.genInfo('tb_text_right[i]== %s.' %tb_text_right[i])
                self.step.genInfo('attr_left[i]== %s.' %attr_left[i])
                self.step.genInfo('attr_right[i]== %s.' %attr_right[i])
                assert_equal(attr_left[i],"replace")
                assert_equal(attr_right[i],"replace")
                
            elif tb_text_left[i].strip() != "" and tb_text_right[i].strip() =="":
                self.step.genInfo('tb_text_left[i]== %s.' %tb_text_left[i])
                self.step.genInfo('tb_text_right[i]== %s.' %tb_text_right[i])
                self.step.genInfo('attr_left[i]== %s.' %attr_left[i])
                self.step.genInfo('attr_right[i]== %s.' %attr_right[i])
                assert_true(attr_left[i] in ["delete","replace"])
                assert_equal(attr_right[i],"empty")
                
            elif tb_text_left[i].strip() =="" and tb_text_right[i].strip()!="":
                self.step.genInfo('tb_text_left[i]== %s.' %tb_text_left[i])
                self.step.genInfo('tb_text_right[i]== %s.' %tb_text_right[i])
                self.step.genInfo('attr_left[i]== %s.' %attr_left[i])
                self.step.genInfo('attr_right[i]== %s.' %attr_right[i])
                assert_equal(attr_left[i],"empty")
                assert_true(attr_right[i] in ["insert","replace"])
        
        self.step.genStep('Delete the testing data.')
        self.report.delCfg()
        self.report.be.button(ui_name=self.report.el['button close'], section=self.report.el['text title'], ignore_hidden=True).click() 

    def tearDown(self):
        try:
            self.sess1.execute('system location ""')
            self.sess2.execute('no banner login')
            self.sess1.execute('write memory')
            self.sess2.execute('write memory')
            self.sess1.close()
            self.sess2.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
