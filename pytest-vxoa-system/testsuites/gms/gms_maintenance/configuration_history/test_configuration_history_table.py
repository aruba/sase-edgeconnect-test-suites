import pytest
from api.common.gms_dependency import *
from api.common.globals import ApMgmGlobals
import datetime

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.configurationhistory,
    pytest.mark.test_configuration_history_table
]
class TestConfigurationHistoryTable(unittest.TestCase):
    """
    Verfity the data is correct in "Configuration History" table.
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tree = DynaTree()
        self.ba = BackupApp()
        self.report = ConfigurationHistoryTab()
            
    def test_configurationHistoryTable(self):
        self.step.genStep("Select two appliance")
        self.tree.select(self.report.tl['link tree_root'])
        
        self.step.genStep('Backup appliance in Maintenance-->Backup Now 30 times.')
        self.ba.openBackupDlg()
        comment = self.ba.genBackupComment()
        self.ba.doBackupApp(comment)
        btn_close = self.ba.be.button(ui_name=self.ba.elb['button close'], section=self.ba.elb['section backup'])
        self.ba.waitBtnClickable(btn_close)
        btn_close.click()
        
        self.step.genStep('Open the Configuration History dialog directly.')
        gms_menu = Menu()
        gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        
        self.step.genStep('Verfity the data is correct in "Configuration History" table.')
        data_all = self.report.tb.data()
        ui_data = self.report.tb.data(columns = [self.report.el['table host_name'],self.report.el['table file_name'],self.report.el['table backup_time'], self.report.el['table software_version']],included=True)
        before_data_len = len(data_all)
        self.step.genInfo('ui_data== %s.' %ui_data)
        app_info_rest = getGmsRestSession(GmsRestURL.APPLIANCE)
        app1_host_name = app_info_rest[0]['hostName']
        app1_info_ip = app_info_rest[0]['ip']
        app1_info_nePk = app_info_rest[0]['nePk']
        app2_host_name = app_info_rest[1]['hostName']
        app2_info_ip = app_info_rest[1]['ip']
        app2_info_nePk = app_info_rest[1]['nePk']
        self.step.genInfo('app1_info_ip== %s.' %app1_info_ip)
        self.step.genInfo('app1_info_nePk== %s.' %app1_info_nePk)
        
        app1_backup_rest = getGmsRestSession(GmsRestURL.APPLIANCE_BACKUP_NEID %app1_info_nePk)
        app1_host_name = app1_host_name + ' (' + app1_info_ip + ')'
        app1_backup_time = datetime.datetime.fromtimestamp((app1_backup_rest[0]['backupTime'])).strftime('%-d-%b-%y %H:%M:%S')
        app1_soft_version = app1_backup_rest[0]['swVersion']
        app1_file_name = app1_backup_rest[0]['fileName']
        self.step.genInfo('app1_soft_version== %s.' %app1_soft_version)
        self.step.genInfo('app1_backup_time== %s.' %app1_backup_time)
        self.step.genInfo('app1_file_name== %s.' %app1_file_name)
        
        app2_backup_rest = getGmsRestSession(GmsRestURL.APPLIANCE_BACKUP_NEID %app2_info_nePk)
        app2_host_name = app2_host_name + ' (' + app2_info_ip + ')'
        app2_backup_time = datetime.datetime.fromtimestamp((app2_backup_rest[0]['backupTime'])).strftime('%-d-%b-%y %H:%M:%S')
        app2_soft_version = app2_backup_rest[0]['swVersion']
        app2_file_name = app2_backup_rest[0]['fileName']
        self.step.genInfo('app2_soft_version== %s.' %app2_soft_version)
        self.step.genInfo('app2_backup_time== %s.' %app2_backup_time)
        self.step.genInfo('app2_file_name== %s.' %app2_file_name)
        
        rest_data=[[app1_host_name,app1_file_name,app1_backup_time,app1_soft_version],[app2_host_name,app2_file_name,app2_backup_time,app2_soft_version]]
        self.step.genInfo('rest_data== %s.' %rest_data)
        assert_true(assertRecordsEqual(ui_data,rest_data))
        self.report.be.button(ui_name=self.report.el['button close'], section=self.report.el['text title']).click() 
       
        self.step.genStep('No change between two backup version, the "Configuration History" table will do not add new data.') 
        self.ba.openBackupDlg()
        comment = self.ba.genBackupComment()
        self.ba.doBackupApp(comment)
        btn_close = self.ba.be.button(ui_name=self.ba.elb['button close'], section=self.ba.elb['section backup'])
        self.ba.waitBtnClickable(btn_close)
        btn_close.click()
    
        gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        
        after_data = self.report.tb.data()
        after_data_len = len(after_data)
        assert_equal(after_data_len,before_data_len+2)
        
        self.step.genStep('Verfity the file conent is correct in "Configuration History" table.')
        self.report.tb.select(column=self.report.el['table file_content'],row= 1,click=1)
        file_content = self.report.be.icon(attr=self.report.el['icon view_file_content'], section=self.report.el['text file_content_title']).text
        self.step.genInfo('file_content== %s.' %file_content)
        host_app_name = "hostname" + " " + after_data[0][0].split(" ")[0]
        self.step.genInfo('host_app_name== %s.' %host_app_name)
        assert_true(host_app_name in file_content)
        
        self.report.be.button(ui_name=self.report.el['button file_close'], section=self.report.el['text file_content_title']).click()
        
        self.step.genStep('Delete the testing data.')
        self.report.delCfg()
        time.sleep(50)
        self.report.be.button(ui_name=self.report.el['button close'], section=self.report.el['text title']).click()
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
