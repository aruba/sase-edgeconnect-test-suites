import logging
import time
from selenium.common.exceptions import NoSuchElementException,StaleElementReferenceException
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.select import Select
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from api.common.loadcsvfile import ReadCSVDataFile,ReadCSVConfigFile
from api.common.globals import GmsTestGlobals, ApMgmGlobals

logger=logging.getLogger(__name__)

class LoadUIElements(object):
    """
    Load elements from UI
    """
    UIDATA = None
    UIRESO = None

    def __init__(self,drivertype="gms"):
        """
        Get the selenium web driver
        """
        if drivertype == "gms":
            self.driver = GmsTestGlobals.getWebDriver()
        else:
            self.driver = ApMgmGlobals.getWebDriver()

    def readUIData(self, ui_resource):
        """
        UI component file
        File Format:
            ui_element_name_1,id,id_value
            ui_element_name_2,xpath,xpath_value
        """
        if LoadUIElements.UIRESO != ui_resource:
            LoadUIElements.UIRESO = ui_resource
            ui_file = ReadCSVConfigFile("config.csv")[ui_resource]
            LoadUIElements.UIDATA = ReadCSVDataFile(ui_file)
        self.uidata = LoadUIElements.UIDATA

    def checkLocatorPresent(self, element, timeout=5):
        """
        Check if the selenium locator exists
        element: name of the UI element
        Return: True/False
        """
        try:
            GmsTestGlobals.WEBDRIVER.implicitly_wait(timeout)
            logger.info("check element by %s: %s" % (self.uidata[element][0], self.uidata[element][1]))
            self.driver.find_element(self.uidata[element][0], self.uidata[element][1])
            return True
        except NoSuchElementException:
            return False
        finally:
            GmsTestGlobals.WEBDRIVER.implicitly_wait(30)
    
    def isElementPresent(self, method, evalue, timeout=5,locator=None):
        """
        Check if the element exists
        method: id/xpath/name/link text
        evalue: the element value
        Return: True/False
        """
        try:
            GmsTestGlobals.WEBDRIVER.implicitly_wait(timeout)
            #logger.info("check element by %s: %s" % (method, evalue))
            if locator:
                locator.find_element(method, evalue)
            else:
                self.driver.find_element(method, evalue)
            return True
        except NoSuchElementException:
            return False
        finally:
            GmsTestGlobals.WEBDRIVER.implicitly_wait(30)
    
    def isElementDisplay(self, element, timeout=5):
        """
        Check if the element displays
        element: name of the UI element
        Return: True/False
        """
        try:
            GmsTestGlobals.WEBDRIVER.implicitly_wait(timeout)
            logger.info("check element by %s: %s" % (self.uidata[element][0], self.uidata[element][1]))
            webelement = self.driver.find_element(self.uidata[element][0], self.uidata[element][1])
            if "display: block" in webelement.get_attribute("style"):
                return True
            else:
                return False
        except NoSuchElementException:
            return False
        finally:
            GmsTestGlobals.WEBDRIVER.implicitly_wait(30)

    def __findElement(self, method, evalue):
        """
        method: id/xpath/name/link text
        evalue: the element value
        Return: a list of selenium locators
        """
        #logger.info("find element by %s: %s" % (method, evalue))
        return self.driver.find_element(method, evalue)

    def __findElements(self, method, evalue):
        """
        method: id/xpath/name/link text
        evalue: the element value
        Return: a list of selenium locators
        """
        #logger.info("find elements by %s: %s" % (method, evalue))
        return self.driver.find_elements(method, evalue)

    def getLocator(self, element):
        """
        element: name of the UI element
        Return: selenium locator of the element
        """
        return self.__findElement(self.uidata[element][0], self.uidata[element][1])

    def getLocators(self, element):
        """
        element: name of the UI element
        Return: a list of selenium locators
        """
        return self.__findElements(self.uidata[element][0], self.uidata[element][1])

    def getLocatorBy(self, method, evalue):
        """
        method: id/xpath/name/link text
        evalue: the element value
        Return: selenium locator of the element
        """
        return self.__findElement(method, evalue)

    def getLocatorsBy(self, method, evalue):
        """
        method: id/xpath/name/link text
        evalue: the element value
        Return: a list of selenium locators
        """
        return self.__findElements(method, evalue)

    def contextClick(self, method, evalue):
        """
        Performs a context-click (right click) on an element
        method: id/xpath/name/link text
        evalue: the element value
        """
        locator = self.getLocatorBy(method, evalue)
        ActionChains(self.driver).context_click(locator).perform()
        
    def doubleClick(self, locator):
        """
        Performs a double-click on an element
        method: id/xpath/name/link text
        evalue: the element value
        """
        ActionChains(self.driver).double_click(locator).perform()

    def moveToElement(self, method, evalue, parent_loc=None):
        """
        Moving the mouse to the middle of an element.
        method: id/xpath/name/link text
        evalue: the element value
        """
        locator = parent_loc.find_element(method, evalue) if parent_loc else self.getLocatorBy(method, evalue)
        ActionChains(self.driver).move_to_element(locator).perform()

    def dragAndDropByOffset(self, locator, xoffset, yoffset):
        """
        Holds down the left mouse button on the element, then moves to the target offset and releases the mouse button
        """
        ActionChains(self.driver).drag_and_drop_by_offset(locator, xoffset, yoffset).perform()

    def keyDown(self, key):
        """
        Send a key press only, without releasing it.
        """
        ActionChains(self.driver).key_down(key).perform()

    def keyUp(self, key):
        """
        Release a modifier key.
        """
        ActionChains(self.driver).key_up(key).perform()

    def selectOption(self, element=None, option=None, locator=None):
        """
        Select an option from a drop-down box
        element: name of the UI element
        option: the display text of an option
        """
        if locator is None:
            locator = self.getLocator(element)
        Select(locator).select_by_visible_text(option)

    def getSelectedOption(self, element=None, locator=None):
        """
        Return option name of the selected one
        """
        if locator is None:
            locator = self.getLocator(element)
        return Select(locator).first_selected_option.text.strip()
        
    def getSelectOptionList(self, element):
        """
        Return option list of the drop-down list
        """
        return [x.text.strip() for x in Select(self.getLocator(element)).options]
    
    def getActiveElement(self):
        """
        Returns the element with focus, or BODY if nothing has focus.
        """
        return self.driver.switch_to_active_element()

    def switchToFrame(self, frame=None):
        """
        Switches focus to a frame
        frame: frame name, frame index, webelement. Default is to switch to the default frame.
        """
        if frame:
            self.driver.switch_to_frame(frame)
        else:
            self.driver.switch_to_default_content()

    def selectRadioButton(self, element, option):
        """
        Select an option from a radio button
        element: name of the UI element
        option: the value of radio button
        """
        locators = self.getLocators(element)
        for locator in locators:
            if locator.get_attribute("value") == option:
                locator.click()
                break

    def getRadioOption(self, element):
        """
        Get the value of a selected radio option
        element: name of the UI element
        """
        locators = self.getLocators(element)
        for locator in locators:
            if locator.is_selected():
                return locator.get_attribute("value")
    
    def waitElementClickable(self, element, timeout):
        WebDriverWait(self.driver, timeout).until(EC.element_to_be_clickable(tuple(self.uidata[element])))
        
    def waitTextDisplayed(self, element, timeout, poll_frequency, txt):
        return WebDriverWait(self.driver, timeout, poll_frequency).until(EC.text_to_be_present_in_element(tuple(self.uidata[element]), txt))

    def waitInvisibilityofElementLocated(self, element, timeout):
        return WebDriverWait(self.driver, timeout).until(EC.invisibility_of_element_located(tuple(self.uidata[element])))
