from .report import TabReport
import logging
import time
logger=logging.getLogger(__name__)

class BroadcastCli(TabReport):
    """
    Load the Broadcast Cli from UI
    """
    def __init__(self):
        super(BroadcastCli, self).__init__()
        self.el = self.be.el['gms_broadcast_cli']
        self.menu_nav = [self.be.el['gms_main_menu']['link administration'],self.be.el['gms_main_menu']['link mtn_broadcast_cli']]
        
    def parseButtonStatus(self):
        self.buttons_locator = {}
        self.buttons_stat = {}
        cmd_btns_xpath = self.ui.uidata["cmd_btns"][1]
        close_btn_xpath = self.ui.uidata["cli_close_btn"][1]
        cmd_btns_locator = self.ui.getLocatorsBy("xpath", cmd_btns_xpath)
        close_btn_locator = self.ui.getLocatorsBy("xpath", close_btn_xpath)
        buttons = cmd_btns_locator + close_btn_locator
        for button in buttons:
            button_name = button.text
            button_stat = button.is_enabled()
            self.buttons_locator[button_name] = button
            self.buttons_stat[button_name] = button_stat
        
    def chkButtonStat(self):
        """
        Check the status of the button is enabled or disabled
        Return: button_info{btn_name:button status}
        """
        self.parseButtonStatus()
        logging.info("The buttons status: %s" % self.buttons_stat)
        return self.buttons_stat
    
    def clickButton(self, btn_name):
        """
        Click the specified button in Broadcast Cli dialog.
        btn_name: The button name showing in the Broadcast Cli dialog.
        """
        if self.chkButtonStat()[btn_name]:
            self.buttons_locator[btn_name].click()
            
    def sendCmd(self, cmd_list):
        """
        Send command to the CLI textarea.
        cmd_list: the CLI command list
        """
        cli_text_area = self.ui.getLocator("cli_text")
        cli_text_area.clear()
        if not isinstance(cmd_list,list):
            cmd_list = cmd_list.split(",")
        for cmd in cmd_list:
            cli_text_area.send_keys(cmd + "\n")

    def getDefaultCmd(self):
        """
        Get the default commands of the CLI textarea.
        Return: the default command list
        """
        default_cmd = []
        default_cmds_locator = self.ui.getLocators("default_cmds")
        for cmd in default_cmds_locator:
            default_cmd.append(cmd.text)
        logger.info("The default commands: %s" % default_cmd)
        return default_cmd
    
    def chkAlertExist(self):
        """
        Capture the Broadcast CLI alert.
        Return: "True" - indicate that the alert is displayed. "False" - indicate that the alert is NOT displayed. 
        """
        if self.ui.checkLocatorPresent("cli_alert"):
            alert_msg  = self.ui.getLocator("cli_alert").text
            logger.info("Error message: %s" % alert_msg)
            self.ui.getLocators("button_cli_alert")[-1].click()
            return True
        return False
    
    def output(self):
        """
        Get all the commands output
        return: list of output
        """
        results = {}
        apps = self.ui.getLocators("cli_output_root")
        for app in apps:
            cmds = app.find_elements_by_xpath(self.ui.uidata["cli_output_allcmds"][1])
            cmd_results = []
            node = ""
            for cmd in cmds:
                ip = cmd.find_element_by_xpath(self.ui.uidata["cli_output_ip"][1]).text
                name = cmd.find_element_by_xpath(self.ui.uidata["cli_output_name"][1]).text
                node = ip + " (" + name + ")"
                cli = cmd.find_element_by_xpath(self.ui.uidata["cli_output_cmd"][1]).text
                raw_response = cmd.find_element_by_xpath(self.ui.uidata["cli_output_response"][1]).get_attribute("innerHTML")
                raw_response = raw_response.replace("&nbsp;", " ")
                rows = raw_response.split("<br>")
                rows = [_f for _f in rows if _f]
                cmd_results.append([cli, rows])
            results[node] = cmd_results
        logging.info("The output: %s" % results)
        return results

    def waitingResults(self, checktimes=10, interval=5):
        """
        Waiting for the results of the broadcast cli commands
        checktimes: repeat times
        interval: interval between checks
        return: True/False
        """
        i = 0
        completed = False
        while i < checktimes:
            logger.info("Checking buttons status: %d times" % (i + 1))
            btn_stat = self.chkButtonStat()
            if btn_stat["Send Commands"] and not btn_stat["Cancel"]:
                completed = True
                break
            i += 1
            time.sleep(interval)
        if not completed:
            logger.info("It took too long for the cli results")
        return completed
