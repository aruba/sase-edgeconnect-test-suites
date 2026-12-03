from .report import TabReport
from api.common.utils import genRandomChar
import random
import time
import logging

class BackupApp(TabReport):
    """
    Class for backup appliance.
    """
    def __init__(self):
        super(BackupApp, self).__init__()
        self.elb = self.be.el['gms_backup_appliance']
        self.elr = self.be.el['gms_restore_appliance']
        self.elm = self.be.el['gms_main_menu']
        self.tb = self.tb(table=self.elb['text backup'])
        
    def openBackupDlg(self):
        """
        Open backup dialog in main menu.
        """
        time.sleep(1.5)
        menu_mtnc = self.be.link(ui_name=self.elm['link administration'])
        menu_mtnc.click(1)
        menu_backup = self.be.link(ui_name=self.elm['link mtn_mgmt_backup'])
        menu_backup.click(4)
        
    def isBackupDlgOpen(self):
        """
        Verify whether dialog of backup appliances is open. 
        return: True/False
        """
        return self.be.icon(attr=self.be.el['gms_tech_support']['icon dialog']).is_displayed()

    def doBackupApp(self, comment):
        """
        Backup appliances.
        """
        logging.info('The backup comment is %s' % comment)
        com_text = self.be.inputbox(ui_name=self.elb['inputbox gms_backup_comment'],section=self.elb['text backup'])
        com_text.set(comment)
        self.be.button(ui_name=self.elb['button start']).click()
        
    def getBackupTable(self):
        """
        Get the table data of backup status.
        """
        return self.tb.data()
        
    def waitBackupTableChange(self, expect_text, timeout):
        """
        Wait the table to change after clicking start button.
        expect_text:expect text in status columns.
        """
        self.ui.waitTextDisplayed('backupapp_table_status', timeout, 0.3, txt=expect_text)
    
    def genBackupComment(self):
        """
        Generate a string as the backup comment.
        """
        return genRandomChar('alphabet', length = random.randint(1, 8)) + ' ' + genRandomChar('alphabet', length = random.randint(1, 8))
