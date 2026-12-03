import logging
import time
from api.common.loaduielements import LoadUIElements

logger=logging.getLogger(__name__)

class TabNav(object):
    """
    Load tab navigator from UI
    """
    def __init__(self):
        self.ui = LoadUIElements()
        self.ui.readUIData("Gms_ui_resources")
        self.root_xpath = self.ui.uidata["element_tab_nav"][1]

    def __parse(self):
        """
        Get the tab navigator info
        """
        self.tabs_opened = []
        self.tabs_info = {}
        tabs_num = 1
        tabs = self.ui.getLocatorsBy("xpath", self.root_xpath)
        for tab in tabs:
            tab_xpath = self.root_xpath + "[" + str(tabs_num) + "]"
            tab_name_xpath = tab_xpath + "/a"
            tab_name = self.ui.getLocatorBy("xpath", tab_name_xpath).text
            attr = self.ui.getLocatorBy("xpath", tab_xpath).get_attribute("class")
            self.tabs_opened.append(tab_name)
            self.tabs_info[tab_name] = {"name_xpath":tab_name_xpath, "attr": attr}
            tabs_num = tabs_num + 1
        logger.info("opened tabs: %s. all tabs info: %s" % (self.tabs_opened, self.tabs_info))

    def activeTab(self):
        """
        Get the active tab
        Return: active tab name
        """
        self.__parse()
        for tab in self.tabs_opened:
            if self.tabs_info[tab]["attr"].find("ui-state-active") != -1:
                return tab

    def switch(self, tab_name):
        """
        tab_name: tab name showing in the tab navigator
        Return: True/False
        """
        if self.activeTab() != tab_name:
            self.ui.getLocatorBy("xpath", self.tabs_info[tab_name]["name_xpath"]).click()
            time.sleep(10)
            return self.activeTab() == tab_name
        else:
            return True

    def openedTabs(self):
        """
        Return a list of opened tabs name
        """
        self.__parse()
        return self.tabs_opened
    
    def closeTab(self, tab_name):
        """
        Close the specific tab
        tab_name: tab name showing in the tab navigator
        """
        if tab_name in self.openedTabs():
            self.switch(tab_name)
            self.ui.getLocatorBy("xpath", self.tabs_info[tab_name]["name_xpath"]+"/../span").click()
            time.sleep(10)
