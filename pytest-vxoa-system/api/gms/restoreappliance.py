from .report import TabReport
import time
from api.common.gmsrestsession import doJsonSQL

class RestoreApp(TabReport):
    """
    Class for restore appliance.
    """
    def __init__(self):
        super(RestoreApp, self).__init__()
        self.elb = self.be.el['gms_backup_appliance']
        self.elr = self.be.el['gms_restore_appliance']
        self.elm = self.be.el['gms_main_menu']
        self.tb = self.tb(table=self.elr['text def_reboot'])

    def restoreConfApp(self, comment = True, time = True, version = True):
        """
        Restore the configuraion of appliances.
        comment: A string.
        time: the format is like this '29 Oct 2013 10:11:03'
        version: the format is like this '<redacted-ip>_47136'
        At least have one parameter of comment, time, and version.
        return: True or False.
        """
        cfg_records = self.tb.data()
        i = 1
        result = False
        time_rst = True
        comment_rst = True
        version_rst = True
        for record in cfg_records:
            if time != True:
                time_rst = record[1] == time
            if comment != True:
                comment_rst =  record[4] == comment
            if version != True:
                version_rst = record[2] == version
            if time_rst & comment_rst & version_rst:
                result = True
                break
            else:
                i += 1
        if result:
            self.tb.select(i)
            btn_restore = self.be.button(ui_name=self.elr['button restore'])
            btn_restore.click()
            #self.be.button(ui_name=self.elr['button res_and_rbt']).click()
            self.waitBtnClickable(btn_restore)
        return result
        
    def openRestoreDlg(self):
        """
        Open restore dialog in main menu.
        """
        time.sleep(1.5)
        menu_mtnc = self.be.link(ui_name=self.elm['link administration'])
        menu_mtnc.click(1)
        menu_restore = self.be.link(ui_name=self.elm['link mtn_mgmt_restore'])
        menu_restore.click(3)

    def waitCloseButtonClickable(self, timeout):
        """
        Wait the button to be clickable.
        """
        self.ui.waitElementClickable('restoreapp_close_button', timeout)

    def waitAppBootUp(self, app_name):
        """
        After reboot appliacne, call this API to wait the appliance to boot up.
        """
        i = 0
        while i < 10:
            sql_command = "select NEID,HOSTNAME,USER_NAME,ACTUAL_WEB_PROTOCOL_TYPE,OPER_STATUS,OPER_SUB_STATUS,MGMT_STATUS,MGMT_SUB_STATUS,UNSAVED_CHANGES from ne " + "where HOSTNAME='" + app_name + "';" 
            app_status = doJsonSQL(sql_command)
            if app_status[0][4] == 1 and app_status[0][6] == 3:
                break
            time.sleep(30)
            i += 1
        return i < 10
        
