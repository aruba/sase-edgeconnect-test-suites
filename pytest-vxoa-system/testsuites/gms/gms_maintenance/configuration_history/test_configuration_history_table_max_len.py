import pytest
from api.common.gms_dependency import *
from api.common.globals import ApMgmGlobals

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.configurationhistory,
    pytest.mark.test_configuration_history_table_max_len
]
class TestConfigurationHistoryTableMaxLen(unittest.TestCase):
    """
    Verfity the Max length of table "Configuration History" is 30 for every appliance.
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tree = DynaTree()
        self.ba = BackupApp()
        self.gms_menu = Menu()
        self.report = ConfigurationHistoryTab()
    
    def __backup(self,comment):
        
        self.step.genStep("Configure new banners")
        self.sess1.execute('banner login %s' % comment)
        self.sess1.execute('write memory')
        self.sess2.execute('banner login %s' % comment)
        self.sess2.execute('write memory')
        
        self.ba.openBackupDlg()
        self.ba.doBackupApp(comment)
        btn_close = self.ba.be.button(ui_name=self.ba.elb['button close'], section=self.ba.elb['section backup'])
        self.ba.waitBtnClickable(btn_close)
        btn_close.click()
            
    def test_configurationHistoryTableMaxLen(self):
        
        self.step.genStep("Select two appliance")
        self.tree.select(self.report.tl['link tree_root'])
        this_app = ApMgmGlobals.getAppliance()
        other_app = ApMgmGlobals.getOtherAppliance()
        this_app_ip = this_app['mgmt_addr']
        other_app_ip = other_app['mgmt_addr']
        self.sess1 = ApplianceSession(this_app)
        self.sess2 = ApplianceSession(other_app)
        
        self.step.genStep('Delete the testing data.')
        self.gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        self.report.delCfg()
        data_all = self.report.tb.data()
        before_data_len = len(data_all)
        assert_equal(before_data_len,0)
        self.step.genInfo('before_data_len==%s.' %before_data_len)
        self.report.be.button(ui_name=self.report.el['button close'], section=self.report.el['text title']).click()
        
        self.step.genStep('Backup appliance 30 times in Maintenance-->Backup Now .')
        for i in range(30):
            comment = "testing" + str(i)
            self.__backup(comment);
            
        self.step.genStep('Open the Configuration History dialog directly. Verify the length of table is 30')
        self.gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        self.report.be.inputbox(ui_name=self.report.el['inputbox search'],section = self.report.be.icon(attr=self.report.el['icon app_cfg_dlg'],attr_partial=False).xpath).set(this_app_ip)
        data_all = self.report.tb.data()
        after_data_len = len(data_all)
        self.step.genInfo('after_data_len==%s.' %after_data_len)
        assert_equal(after_data_len,30)
        
        self.report.be.button(ui_name=self.report.el['button close'], section=self.report.el['text title']).click()
        self.gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        self.report.be.inputbox(ui_name=self.report.el['inputbox search'],section = self.report.be.icon(attr=self.report.el['icon app_cfg_dlg'],attr_partial=False).xpath).set(other_app_ip)
        data_all = self.report.tb.data()
        after_data_len = len(data_all)
        self.step.genInfo('after_data_len==%s.' %after_data_len)
        assert_equal(after_data_len,30)
        self.report.be.button(ui_name=self.report.el['button close'], section=self.report.el['text title']).click()
        
        self.step.genStep('Backup appliance 31 times in Maintenance-->Backup Now. Verify the length of table is 30')
        comment = "testing" + str(31)
        self.__backup(comment);
        self.gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        self.report.be.inputbox(ui_name=self.report.el['inputbox search'],section = self.report.be.icon(attr=self.report.el['icon app_cfg_dlg'],attr_partial=False).xpath).set(this_app_ip)
        data_all = self.report.tb.data()
        after_data_len = len(data_all)
        self.step.genInfo('after_data_len==%s.' %after_data_len)
        assert_equal(after_data_len,30)
        
        self.step.genStep('Verify the new data has been covered the old data')
        self.report.be.inputbox(ui_name=self.report.el['inputbox search'],section = self.report.be.icon(attr=self.report.el['icon app_cfg_dlg'],attr_partial=False).xpath).set(comment)
        data_all = self.report.tb.data()
        after_data_len = len(data_all)
        assert_equal(after_data_len,2)
        
        old_comment = "testing" + str(0)
        self.report.be.inputbox(ui_name=self.report.el['inputbox search'],section = self.report.be.icon(attr=self.report.el['icon app_cfg_dlg'],attr_partial=False).xpath).set(old_comment)
        data_all = self.report.tb.data()
        after_data_len = len(data_all)
        assert_equal(after_data_len,0)
        
        self.step.genStep('Delete the testing data.')
        self.report.delCfg()
        self.report.be.button(ui_name=self.report.el['button close'], section=self.report.el['text title']).click()
        
        self.step.genStep('Delete the testing data  in Maintenance --> Restore.')
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        nepks = [x['nePk'] for x in appliances]
        result_0 = getGmsRestSession(GmsRestURL.APPLIANCE_BACKUP_NEID % nepks[0])
        result_1 = getGmsRestSession(GmsRestURL.APPLIANCE_BACKUP_NEID % nepks[1])
        for i in range(0,len(result_0)):
            deleteGmsRestSession(GmsRestURL.APPLIANCE_BACKUP_NEID % result_0[i]["id"])
        for i in range(0,len(result_1)):
            deleteGmsRestSession(GmsRestURL.APPLIANCE_BACKUP_NEID % result_1[i]["id"])
        
        
    def tearDown(self):
        try:
            self.sess1.execute('no banner login')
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
        
