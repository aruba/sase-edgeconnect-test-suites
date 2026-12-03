import logging
import re
import time

from api.common.loaduielements import LoadUIElements
from api.common.utils import doScp
from api.common.globals import GmsTestGlobals
from api.common.loadcsvfile import ReadCSVConfigFile
from selenium.webdriver.common.keys import Keys
from .report import TabReport

logger=logging.getLogger(__name__)

class Topology(TabReport):
    """
    Class for Topology
    """
    def __init__(self):
        super(Topology, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],self.be.el['gms_main_menu']['link tabs_topology']]
        self.ui = LoadUIElements()
        self.ui.readUIData("Gms_ui_resources")
        self.el = self.be.el['gms_topology']
        self.tb(index=self.el['table hdr_name'])
        self.path="resources/"

    def isSettingsDisplayed(self):
        return self.ui.getLocator("settings_topo_container").is_displayed()

    def openSettingsContainer(self):
        if not self.isSettingsDisplayed():
            self.ui.getLocator("button_topo_settings").click()


    def openUploadMapUiDlg(self):
        """
        Open map upload dialog
        return: True/False
        """
        self.openSettingsContainer()
        self.ui.getLocator("link_map_upload").click()
        return self.ui.getLocator("element_uploaddlg_title").text == \
                "Only files with the following extensions are allowed: jpg jpeg gif png."

    def closeUploadMapUiDlg(self):
        """
        Close map upload dialog
        """
        self.ui.getLocator("button_mapsclose").click()

    def getCurrentMap(self):
        """
        Get which map is select currently
        """
        self.openSettingsContainer()
        return self.ui.getSelectedOption("select_topo_map")

    def getMapsList(self):
        """
        Get list of all maps including uploaded and default
        """
        self.openSettingsContainer()
        options = self.ui.getLocators("select_topo_map_opts")
        return list(map((lambda element: element.text), options))

    def getUploadedMapsList(self):
        """
        Get uploaded maps list
        """
        self.openSettingsContainer()
        options = self.ui.getLocators("select_topo_map_uploaded_opts")
        return list(map((lambda element: element.text), options))

    def uploadMap(self, files):
        """
        Upload map files to GMS server with scp
        files: list of files 
        """
        host = GmsTestGlobals.getGMSHost()
        hostip = host["mgmt_addr"]
        user = host["login"]
        passwd = host["password"]
        path = ReadCSVConfigFile("config.csv")["Topo_mappath"]
        doScp(user, passwd, hostip, path, files)

    def selectMap(self, mapname):
        """
        Select Map
        mapname: map option name in select
        """
        self.openSettingsContainer()
        self.ui.selectOption("select_topo_map", mapname)

    def getTopoBgMap(self):
        """
        Get map name from Topology 
        return: map name
        """
        bgmap = self.ui.getLocator("element_map_img").get_attribute("src")
        return bgmap.split('/')[-1]
        
    def parseUploadMapUiDlg(self):
        """
        Parse maps in the table of map dialog and return a dict of the maps.
        The key of the dict returned is the name of the map.
        The value of the dict returned is the xpath of 'delete' button.
        The return value maps may be empty.
        """
        tbody = self.ui.getLocator("report_maps_uploaded")
        self.upload_maps = {}
        table_tr0_td0 = tbody.find_element_by_xpath(".//tr/td")
        if table_tr0_td0.get_attribute("class") == "dataTables_empty":
            logger.info("Map table is empty: %s" % table_tr0_td0.text)
            return []
        tr_xpath = self.ui.uidata["report_maps_uploaded"][1] + "/tr"
        trs = self.ui.getLocatorsBy("xpath", tr_xpath)
        tr_num = 1
        for tr in trs:
            td_xpath = tr_xpath + "[" + str(tr_num) + "]/td"
            tds = self.ui.getLocatorsBy("xpath", td_xpath)
            self.upload_maps[tds[0].text] = td_xpath + '[2]/span'
            tr_num += 1
        logging.debug("dict maps is: %s" % self.upload_maps)
        return list(self.upload_maps.keys())
        
    def delTopoMap(self, map_name):
        """
        Delete one topology map in map set.
        map_name: The file name of topology map which will be deleted.
        """
        maps_name_list = self.tb.data(columns='', included=False)
        if maps_name_list == []:
            logging.info("The map dict is empty, so just ignore the operation.")
            return
        if [map_name] in maps_name_list:
            #The map to deleted is in the system, so do operation "Delete".
            self.tb.delete(row=map_name)
            confirm_btn = self.ui.getLocator("confirm_btn_by_xpath")
            confirm_btn.click()
            time.sleep(2)
        else:
            logging.info("Map %s isn't in the map list, so just ignore the operation." % map_name)

    def setLinkLimit(self, key_value=None, func_key=None):
        """
        Set the "Link Display Limit" in the Settings Container.
        key_value: The value you want the type.
        func_key: Accept "BACKSPACE", "DELETE", "HOME", "END", "LEFT", "RIGHT" function key etc.
        Note: Suport to press combination key
        Usage:
            setLinkLimit(key_value="123")   #Type "123" into the "Link Display Limit" field.
            setLinkLimit(func_key="HOME")   #Type "HOME" function key in the "Link Display Limit" field.
            setLinkLimit(func_key="CTRL", key_value="a")   #Type "CTRL + A"(Select All) combination key in the "Link Display Limit" field.
        """
        input_field = self.ui.getLocator("input_threshold_limit")
        if key_value != None and func_key == None:
            input_field.clear()
            input_field.send_keys(key_value)
            logger.info("Set the 'Link Display Limit' number as %s." % key_value)
        elif key_value == None and func_key != None:
            logger.info("Type '%s' key." % func_key)
            input_field.send_keys(eval("Keys." + func_key))
        elif key_value != None and func_key != None:
            logger.info("Type '%s + %s' combination key." % (func_key,key_value))
            input_field.send_keys(eval("Keys." + func_key), key_value)
        else:
            logger.info("Both function key and key value are not specified.")
        time.sleep(1)
    
    def chkTabKeyAvail(self):
        """
        Check the "Tab" function key is available.
        Return: True/False
        """
        before_press = self.ui.getActiveElement()
        logger.info("Type 'TAB' key.")
        self.setLinkLimit(func_key="TAB")
        after_press = self.ui.getActiveElement()
        return before_press != after_press
    
    def getThresholdValue(self):
        """
        Get the max value of "Link Display Limit" field
        Return: the max value of "Link Display Limit" field
        """
        max_value_str = self.ui.getLocator("max_limit_value").text
        max_value_str_slice = re.match(r'\d{1,5}',max_value_str.split()[1])
        max_value = int(max_value_str_slice.group())
        logger.info("The max value 'Link Display Limit' is %s." % max_value)
        return max_value
        
    def getLinkLimitValue(self):
        """
        get the value of the "Link Display Limit" field.
        Return: the value of the "Link Display Limit" field/
        """
        input_field_value = self.ui.getLocator("input_threshold_limit").get_attribute("value")
        if input_field_value == "":
            logger.info("The 'Link Display Limit' value is empty.")
        else:
            logger.info("The 'Link Display Limit' value is %s." % input_field_value)
        return str(input_field_value)
    
    def getLinkNum(self):
        """
        Get the number of links in the map.
        Return: the number of links in the map.
        """
        paths = []
        if self.ui.isElementPresent("tag name", "path", 1):
            topo_map = self.ui.getLocator("topo_group")
            paths = topo_map.find_elements_by_tag_name("path")
        logger.info("The number of links in the map: %d." % len(paths))
        return len(paths)
