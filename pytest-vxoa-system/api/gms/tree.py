import logging
import re
import time
import lab_credentials
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import StaleElementReferenceException
from api.common.basicelement import BasicElement
from api.common.loaduielements import LoadUIElements

logger=logging.getLogger(__name__)

class DynaTree(object):
    """
    Load dynamic tree from UI
    """
    def __init__(self):
        self.ui = LoadUIElements()
        self.ui.readUIData("Gms_ui_resources")
        self.root_xpath = self.ui.uidata["element_tree_root"][1]
        self.be = BasicElement()
        self.el = self.be.el['gms_tree']

    def __generateTree(self, xpath, parent=None):
        """
        xpath: xpath of current node
        """
        xpath = xpath + "/li"
        node_num = 1
        nodes = self.ui.getLocatorsBy("xpath", xpath)
        for node in nodes:
            node_xpath = xpath + "[" + str(node_num) + "]"
            node_txt_xpath = node_xpath + "/span/a"
            node_attr_xpath = node_xpath + "/span"
            node_txt = self.ui.getLocatorBy("xpath", node_txt_xpath).text
            node_attr = self.ui.getLocatorBy("xpath", node_attr_xpath).get_attribute("class")
            self.tree[node_txt.split('\n')[0]] = {"xpath":node_txt_xpath,"attr":node_attr,"parent":parent}
            if node_attr.find("dynatree-has-children") != -1:
                if node_attr.find("dynatree-expanded") == -1:
                    # expand all the node to parse their xpaths and attributes
                    node_attr_xpath_exp = node_attr_xpath + "/span"
                    self.ui.getLocatorBy("xpath", node_attr_xpath_exp).click()
                child_node_xpath = node_xpath + "/ul"
                self.__generateTree(child_node_xpath,node_txt)
            node_num = node_num + 1

    def __parse(self):
        """
        Parse the dynamic tree
        """
        for i in range(12):
            try:
                self.tree = {}
                self.__generateTree(self.root_xpath)
                break
            except StaleElementReferenceException:
                logger.warning("Re-generate tree info")
                time.sleep(5)
                continue
        logger.info("tree info: %s" % list(self.tree.keys()))

    def isSelected(self, node):
        """
        Check if the node is selected
        node: node name showing in the tree
        """
        self.__parse()
        if self.tree[node]["attr"].find("dynatree-selected") == -1:
            return False
        else:
            return True

    def isPartSelected(self, node):
        """
        Check if the node is part selected
        node: node name showing in the tree
        """
        self.__parse()
        if self.tree[node]["attr"].find("dynatree-partsel") == -1:
            return False
        else:
            return True

    def select(self, node):
        """
        Select the node
        node: node name showing in the tree
        """
        if not (self.isSelected(node)):
            for i in range(12):
                try:
                    self.ui.keyDown(Keys.CONTROL)
                    self.ui.getLocatorBy("xpath", self.tree[node]["xpath"]).click()
                    self.ui.keyUp(Keys.CONTROL)
                    break
                except StaleElementReferenceException:
                    logger.warning("Re-select node")
                    time.sleep(5)
                    continue
            alarm_pane = self.be.icon(attr=self.be.el['common_element']['icon right_pane'],comment='Alarm Pane',ignore_hidden=True).loc
            self.be.action_chains.move_to_element(alarm_pane).perform()
            time.sleep(1)


    def disselect(self, node):
        """
        Disselect the node
        node: node name showing in the tree
        """
        if self.isPartSelected(node):
            for i in range(12):
                try:
                    self.ui.keyDown(Keys.CONTROL)
                    self.ui.getLocatorBy("xpath", self.tree[node]["xpath"]).click()
                    self.ui.keyUp(Keys.CONTROL)
                    break
                except StaleElementReferenceException:
                    logger.warning("Re-disselect node")
                    time.sleep(5)
                    continue
            alarm_pane = self.be.icon(attr=self.be.el['common_element']['icon right_pane'],comment='Alarm Pane',ignore_hidden=True).loc
            self.be.action_chains.move_to_element(alarm_pane).perform()
            time.sleep(1)
        if self.isSelected(node):
            for i in range(12):
                try:
                    self.ui.keyDown(Keys.CONTROL)
                    self.ui.getLocatorBy("xpath", self.tree[node]["xpath"]).click()
                    self.ui.keyUp(Keys.CONTROL)
                    break
                except StaleElementReferenceException:
                    logger.warning("Re-disselect node")
                    time.sleep(5)
                    continue
            alarm_pane = self.be.icon(attr=self.be.el['common_element']['icon right_pane'],comment='Alarm Pane',ignore_hidden=True).loc
            self.be.action_chains.move_to_element(alarm_pane).perform()
            time.sleep(1)

    def getAppliances(self):
        """
        Get Appliance node name
        return: ['Appliance_1','Appliance_2']
        """
        self.__parse()
        apps = []
        for node in list(self.tree.keys()):
            if self.tree[node]["attr"].find("appliance") != -1:
                apps.append(node)
        return apps
        
    def getGroups(self):
        """
        Get sub-group names.
        return: ['group1_name','group2_name'], like ['Auto Discovered','HCC-Selenium'].
        """
        apps = self.getAppliances()
        for app in apps:
            self.tree.pop(app)
        for node in list(self.tree.keys()):
            if self.tree[node]["parent"] == None:
                self.tree.pop(node)
        return list(self.tree.keys())

    def getAppIPName(self):
        """
        Get Appliance IPs and Names from tree
        return: [[IP_1,Name_1],[IP_2,Name_2]]
        """
        apps = self.getAppliances()
        ip_name = []
        for app in apps:
            p_regex = re.compile('([\d\.]+) \((.*)\)')
            p_match = p_regex.search(app)
            if p_match:
                ip_name.append([p_match.group(1), p_match.group(2)])
            else:
                ip_name.append([app, ""])
        return ip_name

    def getParent(self, node):
        """
        Get parent node name
        node: current node name
        return: parent node name
        """
        self.__parse()
        if not(node in list(self.tree.keys())):
            return None
        return self.tree[node]["parent"]

    def getContextMenu(self, node):
        """
        Get the context menu of selected node
        node: current node name
        return: a list of context menu
        """
        self.disselect("Ecorg Systems")
        self.select(node)
        self.ui.contextClick("xpath", self.tree[node]["xpath"])
        context_menu = []
        self.menu_info = {}
        r_xpath = self.ui.uidata["element_context_menu"][1]
        num = 1
        all_menus = self.ui.getLocatorsBy("xpath", r_xpath)
        for i_menu in all_menus:
            if i_menu.is_displayed():
                entries = i_menu.find_elements_by_tag_name("li")
                i_num = 1
                for entry in entries:
                    if entry.text != "":
                        i_xpath = r_xpath + "[" + str(num) + "]/li[" + str(i_num) + "]/span"
                        context_menu.append(entry.text)
                        self.menu_info[entry.text] = i_xpath
                    i_num += 1
            num += 1
        logger.info("context menu info: %s" % self.menu_info)
        return context_menu
        
    def isNodePresent(self, node):
        """
        Check if the node presents
        node: node name
        return: True/False
        """
        self.__parse()
        result = False
        if node in list(self.tree.keys()):
            result = True
        logger.info("Node %s presents: %s" % (node, result))
        return result

    def selectContextMenu(self, node, action):
        """
        Select the context menu
        node: the node to do action
        action: "Add Group", "Delete", "Rename", etc.
        """
        menus = self.getContextMenu(node)
        if not (action in menus):
            logger.info("can not find context menu: %s" % action)
            return False
        if action == "Appliance Manager":
            # press 'shift' key, force to open a new window, not a tab
            self.ui.keyDown(Keys.SHIFT)
            self.ui.getLocatorBy("xpath", self.menu_info[action]).click()
            self.ui.keyUp(Keys.SHIFT)
        else:
            self.ui.getLocatorBy("xpath", self.menu_info[action]).click()
        time.sleep(3)
        return True

    def closeContextMenu(self):
        """
        Send ESCAPE Key to close tree context menu
        """
        self.ui.getLocatorBy("xpath", self.tree["Ecorg Systems"]["xpath"]).send_keys(Keys.ESCAPE)

    def addGroup(self, group_name, parent="Ecorg Systems"):
        """
        group_name: the name of group to add
        parent: the parent of the adding group. Default is "Ecorg Systems"
        return: True/False
        """
        if not self.selectContextMenu(parent, "Add Group"):
            return False
        self.ui.getLocator("input_add_group").send_keys(group_name)
        self.ui.getLocator("button_add_group_ok").click()
        # capture error message
        logger.info("checking if there is an error")
        if self.ui.checkLocatorPresent("text_tree_alert"):
            alert_msg  = self.ui.getLocator("text_tree_alert").text
            logger.info("Error message: %s" % alert_msg)
            self.ui.getLocator("button_tree_alert").click()
            self.ui.getLocator("button_add_group_cancel").click()
            return False
        return True

    def deleteGroup(self, group_name):
        """
        group_name: the name of group to delete
        return: True/False
        """
        if not self.selectContextMenu(group_name, "Delete"):
            return False
        dialog_msg = self.ui.getLocator("text_tree_alert").text
        logger.info("dialog message: %s" % dialog_msg)
        buttons = self.ui.getLocators("button_tree_alert")
        for button in buttons:
            if button.text == "Delete" or button.text == "Close":
                button.click()
                break
        time.sleep(5)
        return True

    def renameGroup(self, old_name, new_name):
        """
        old_name: old group name
        new_name: new group name
        return: True/False
        """
        if not self.selectContextMenu(old_name, "Rename"):
            return False
        self.ui.getLocator("input_rename_group").send_keys(new_name)
        self.ui.getLocator("button_rename_group_ok").click()
        # capture error message
        logger.info("checking if there is an error")
        if self.ui.checkLocatorPresent("text_tree_alert"):
            alert_msg  = self.ui.getLocator("text_tree_alert").text
            logger.info("Error message: %s" % alert_msg)
            self.ui.getLocator("button_tree_alert").click()
            self.ui.getLocator("button_add_group_cancel").click()
            return False
        return True

    def addAppliance(self, appliance, group):
        """
        appliance: {"ipname": "<redacted-ip>",
                    "role": "Mesh",
                    "username": "admin",
                    "password": lab_credentials.get('web_password'),
                    "protocol": "Both"}
        group: the appliance's parent node
        return: True/False
        """
        if not self.selectContextMenu(group, "Add Appliance"):
            return False
        self.ui.getLocator("input_add_app_ip").send_keys(appliance["ipname"])
        self.ui.selectOption("select_add_app_role", appliance["role"])
        self.ui.getLocator("input_add_app_user").clear()
        self.ui.getLocator("input_add_app_user").send_keys(appliance["username"])
        self.ui.getLocator("input_add_app_password").clear()
        self.ui.getLocator("input_add_app_password").send_keys(appliance["password"])
        self.ui.selectOption("select_add_app_protocol", appliance["protocol"])
        self.ui.getLocator("button_add_app_ok").click()
        # capture error message
        logger.info("checking if there is an error")
        if self.ui.checkLocatorPresent("text_tree_alert"):
            alert_msg  = self.ui.getLocator("text_tree_alert").text
            logger.info("Error message: %s" % alert_msg)
            self.ui.getLocator("button_tree_alert").click()
            self.ui.getLocator("button_add_app_cancel").click()
            return False
        else:
            time.sleep(10)
            return True

    def changeGroup(self, app, group):
        """
        app: appliance name
        group: group name
        return: True/False
        """
        if not self.selectContextMenu(app, "Change Group"):
            return False
        self.ui.selectOption("select_change_group", group)
        self.ui.getLocator("button_change_group_ok").click()
        time.sleep(5)
        return True

    def getSysInfo(self):
        """
        Get system information after selecting 'System Information' from tree context menu
        return: dict of system information
        """
        sys_info = {}
        trs = self.ui.getLocators("element_sys_info")
        for tr in trs:
            tds = tr.find_elements_by_tag_name("td")
            if len(tds) == 2:
                name = tds[0].text
                input_box = tds[1].find_element_by_tag_name("input")
                if input_box.get_attribute("type") == "checkbox":
                    if input_box.is_selected():
                        value = "1"
                    else:
                        value = "0"
                else:
                    value = input_box.get_attribute("value")
                sys_info[name] = value
        logger.info("System Information: %s" % sys_info)
        self.be.button(ui_name=self.el['button close'], section=self.be.icon(attr=self.be.el['common_element']['icon btn_set'], ignore_hidden=True).xpath).click()
        return sys_info
