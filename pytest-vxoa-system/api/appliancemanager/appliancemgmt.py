from api.common.loaduielements import LoadUIElements
from api.common.basicelement import BasicElement
from api.appliancemanager.menu import Menu
from api.common.table import Table as NewStyleTable
import time
import random
import logging
logger=logging.getLogger(__name__)

class ApplianceMgmt(object):
    """
    Base class for appliance manager functions
    """
    def __init__(self, menuchain=None, wait_dlg=True):
        self.ui = LoadUIElements("ap")
        self.ui.readUIData("Apmgm_ui_resources")
        if menuchain is not None:
            self.menu = Menu(menuchain)
            self.menu.select()
        if wait_dlg:
            self.waitWaitingDialogInvisiable(timeout=60)
        self.be = BasicElement()
        self.tb = NewStyleTable()
        
    def saveChanges(self):
        btn_savechange = self.ui.getLocator("button_savechange")
        if btn_savechange.is_displayed():
            btn_savechange.click()

    def getSystemDatetime(self):
        """
        Get system's date, time, timezone info
        return: a dict like {'date': '2013/04/17', 'timezone': 'UTC', 'time': '10:00:00'}
        """
        sysdt = self.ui.getLocator("text_sys_date_time").text.split()
        return dict(list(zip(["date", "time", "timezone"], sysdt)))
        
    def checkElementsDisplayed(self, elements):
        """
        Check if all the web elements are displayed
        Return: True/False
        """
        result = True
        for element in elements:
            if self.ui.checkLocatorPresent(element) and self.ui.getLocator(element).is_displayed():
                logger.info("web element %s is displayed" % element)
            else:
                result = False
                logger.info("web element %s is NOT displayed" % element)
                break
        return result
    
    def parseButtonStatus(self, xpath):
        buttons_stat = {}
        self.buttons_locator = {}
        buttons = self.ui.getLocatorsBy("xpath", xpath)
        for button in buttons:
            name = button.get_attribute("value")
            stat = button.is_enabled()
            self.buttons_locator[name] = button
            buttons_stat[name] = stat
        logger.info("Button Status: %s" % buttons_stat)
        return buttons_stat

    def button(self, button_name, operation="is_displayed", latency=1, section=None):
        """
        Locate the specified button in WEB UI. 
        button_name: The display name of button in the WEB UI.
        operation: Accept "is_displayed", "is_enabled","click" method.
        section: A locator which is used to narrow down the scope when the current page include more than one button with the same name. 
        Return: The status of the specified button.
        """
        type_group = ["//input[@type='button'][@value='%s']" % button_name,
                    "//input[@type='submit'][@value='%s']" % button_name,
                    "//button[span/text()='%s']" % button_name,
                    "//label[@role='button'][span/text()='%s']" % button_name] 
        button_xpath = '|'.join(type_group)
        if section:
            locs = section.find_elements_by_xpath(button_xpath.replace('//','.//'))
        else:
            locs = self.ui.getLocatorsBy("xpath", button_xpath)
        for loc in locs:
            if loc.is_displayed():
                val = eval("loc.%s()" % operation)
                if val != None:
                    return val
                else:
                    time.sleep(latency)
    
    def genRandomSelectOpt(self, select_loc):
        """
        Generate a random select option from the dropdown list which is not current option.
        """
        opt_list = self.ui.getSelectOptionList(select_loc)
        current_opt = self.ui.getSelectedOption(select_loc)
        opt_list.remove(current_opt)
        opt = opt_list[random.randrange(len(opt_list))]
        return opt

    def getElementText(self, element):
        """
        Get specific element's text
        """
        locs = self.ui.getLocators(element)
        for loc in locs:
            if loc.is_displayed():
                return loc.text
    
    def scrollPage(self, location="end"):
        """
        Scroll page to the Home or the End
        location: home/end
        """
        if location == "home":
            self.ui.keyDown('\ue011')
            self.ui.keyUp('\ue011')
        elif location == "end":
            self.ui.keyDown('\ue010')
            self.ui.keyUp('\ue010')

    def waitWaitingDialogInvisiable(self, timeout=60):
        return self.ui.waitInvisibilityofElementLocated('dialog_waiting',timeout)
        
    def waitProgressBarInvisiable(self, timeout=20):
        self.be.wait(timeout).until(self.be.ec.invisibility_of_element_located(self.be.icon(attr=self.be.el['common_element']['icon progressbar'],comment='Progress Bar').xpath))
        time.sleep(1)
        
