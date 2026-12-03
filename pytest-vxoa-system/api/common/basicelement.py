import inspect
import logging
import re
import time

from selenium.webdriver.support.select import Select
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.common.action_chains import ActionChains

from api.common.globals import GmsTestGlobals
from api.common.loaddrivedata import LoadDriveData

logger=logging.getLogger(__name__)

class BasicElement(object):
    def __init__(self):
        self.driver = GmsTestGlobals.getWebDriver()
        self.el = LoadDriveData.getElementData()
        self.ec = expected_conditions
        self.history = {}
    
    @property
    def action_chains(self):
        return ActionChains(self.driver)
    
    def wait(self,timeout, poll_frequency=0.5, ignored_exceptions=None):
        return WebDriverWait(self.driver,timeout,poll_frequency,ignored_exceptions)

    def isPageLoaded(self, driver):
        return driver.execute_script("return document.readyState") == "complete"

    def waitForPageLoad(self,timeout = 30):
        WebDriverWait(self.driver,timeout).until(self.isPageLoaded)
    
    def dict_filter(self, dictionary, key_words, included=True):
        """
        According to the key words to filter the dictionary.
        dictionary: A dictionary which is need to filter
        key_words: The key word which is within the key of the dictionary.
                    Using the list to specify multiple key words. such as: ['key_word_1', 'key_word_2']
        included:
            included=True: Return all items which are including the key words.
            included=False: Return all items which are not including the key words.
        Return: A dictionary
        """
        if isinstance(key_words, str):
            key_words = [key_words]
        if included:
            items = []
            for key_word in key_words:
                items += [item for item in list(dictionary.items()) if key_word in item[0]]
        else:
            items = list(dictionary.items())
            for key_word in key_words:
                items = [item for item in items if key_word not in item[0]]
        return dict(items)
    
    def section(self, para):
        """
        A locator which is used to narrow down the scope when the current page include more than one element with the same name.
        para: {'section':None, 'target':None, 'ignore_hidden':False}
        """
        if isinstance(para['section'], WebElement):
            return {'loc':para['section'],'xpath':None}
        elif isinstance(para['section'], tuple):
            loc = self.driver.find_element(para['section'][0],para['section'][1])
            return {'loc':loc,'xpath':para['section'][1] if para['section'][0]=='xpath' else None}
        elif isinstance(para['section'], str):
            parent_xpath = "/descendant::*[text()[normalize-space() = '%s']]" % para['section']
            i = 1
            while not self.driver.find_element_by_xpath("%s[%s]" % (parent_xpath,i)).is_displayed():
                i += 1
            parent_xpath = "%s[%s]" % (parent_xpath,i)
            if para['target'] in list(self.element_types.values()):
                target_xpath = ".//%s" % para['target']
            else:
                target_xpath = ".//*[text()[normalize-space() = '{0}'] or @value='{0}']".format(para['target']) if not para['ui_name_partial'] else ".//*[contains(normalize-space(text()), '{0}') or contains(@value,'{0}')]".format(para['target'])
            while True:
                parent_loc = self.driver.find_element_by_xpath(parent_xpath)
                if not self.is_element_present(target_xpath, parent_loc):
                    parent_xpath += "/parent::*"
                elif para['ignore_hidden'] and True not in [x.is_displayed() for x in parent_loc.find_elements_by_xpath(target_xpath)]:
                    parent_xpath += "/parent::*"
                else:
                    return {'loc':parent_loc,'xpath':parent_xpath}
        else:
            return {'loc':self.driver.find_element_by_xpath("/*"),'xpath':'/*'}
    
    def __history(self,para,val=None):
        if 'comment' in para: comment = para.pop('comment')
        para['section'] = tuple(sorted(para['section'].items()))
        history_key = tuple(sorted(para.items()))
        if val:
            self.history[history_key] = {'xpath':val['xpath'],'locator':val['locator']}
        else:
            if history_key in self.history:
                try:
                    self.driver.implicitly_wait(0)
                    self.history[history_key]['locator'].tag_name
                    self.driver.implicitly_wait(30)
                    target_loc = self.history[history_key]['locator']
                except Exception:
                    target_loc = self.driver.find_element_by_xpath(self.history[history_key]['xpath']) if self.is_element_present(self.history[history_key]['xpath']) else None
                    self.history[history_key]['locator'] = target_loc
                finally:
                    return {'xpath':self.history[history_key]['xpath'],'locator':self.history[history_key]['locator']}
            return None
        
    # def is_element_present(self, xpath, locator=None,timeout=0):
    #     try:
    #         self.driver.implicitly_wait(timeout)
    #         if locator:
    #             locator.find_element_by_xpath(xpath)
    #         else:
    #             self.driver.find_element_by_xpath(xpath)
    #         return True
    #     except NoSuchElementException:
    #         return False
    #     finally:
    #         self.driver.implicitly_wait(30)

    def is_element_present(self, webel, locator=None, timeout=0):
        try:
            self.driver.implicitly_wait(timeout)
            locator = locator if locator else self.driver
            locator.find_element(webel[0],webel[1])
            self.driver.implicitly_wait(30)
            return True
        except:
            self.driver.implicitly_wait(30)
            return False

    def __webElement(self, **kwargs):
        para = {'element_type': None, 'attr': None, 'attr_partial': True, 'ui_name': None, 'ui_name_partial': False,
                'ignore_hidden': False, 'axes': 'descendant', 'num': 1, 'section': None, 'comment': None}
        para.update(kwargs)
        para['element_type'] = inspect.getframeinfo(inspect.currentframe().f_back)[2]
        web3 = self.__webElement3(para)
        if web3:
            return web3
        ui_name_xpath = "/descendant::*[text()[normalize-space() = '%s']]" % para['ui_name'] if not para[
            'ui_name_partial'] else "/descendant::*[contains(normalize-space(text()), '%s')]" % para['ui_name']
        self.element_types = {
            "inputbox": "input[@type='text' or @type='password' or @type='email' or @type='search'or @type='number' or not(@type)]",
            "checkbox": "input[@type='checkbox']",
            "select": "select",
            "switch": "label[@class='switch']",
            "radiobutton": "input[@type='radio']",
            "textarea": "textarea",
            "uploadfile": "input[@type='file']",
            "icon": "*[contains(@class,'{0}') or contains(@data-bind,'{0}') or contains(@*,'{0}') or contains(@id,'{0}') or contains(@aria-describedby,'{0}')]".format(
                para['attr']) if para[
                'attr_partial'] else "*[@class='{0}' or @name='{0}' or @id='{0}' or @aria-describedby='{0}']".format(
                para['attr'])}
        para['section'] = {'section': para['section'],
                           'target': para['ui_name'] if para['ui_name'] else self.element_types[para['element_type']],
                           'ui_name_partial': para['ui_name_partial'], 'ignore_hidden': para['ignore_hidden']}

        history = self.__history(para.copy())
        if history:
            complete_xpath = history['xpath']
            target_loc = history['locator']
        else:
            section = self.section(para['section'])
            section_loc = section['loc']
            if not para['ui_name']:
                element_root_loc = section_loc
                if para['ignore_hidden']:
                    i = 1
                    while not section_loc.find_element_by_xpath(
                            "./descendant::%s[%s]" % (self.element_types[para['element_type']], i)).is_displayed():
                        i += 1
                    para['num'] = i
                target_xpath = "./descendant::%s[%s]" % (self.element_types[para['element_type']], para['num'])
                complete_xpath = target_xpath.replace("./descendant", "%s/descendant" % section['xpath']) if section[
                    'xpath'] else None
            else:
                if para['ignore_hidden']:
                    i = 1
                    while not section_loc.find_element_by_xpath(".%s[%s]" % (ui_name_xpath, i)).is_displayed():
                        i += 1
                    ui_name_xpath = "%s[%s]" % (ui_name_xpath, i)
                while True:
                    element_root_loc = section_loc.find_element_by_xpath(".%s" % ui_name_xpath)
                    target_xpath = "./%s::%s[%s]" % (
                    para['axes'], self.element_types[para['element_type']], para['num'])
                    if para['axes'] == 'descendant' and not self.is_element_present(
                            ('xpath', ".//%s" % self.element_types[para['element_type']]), element_root_loc):
                        ui_name_xpath += "/parent::*"
                    else:
                        break
                complete_xpath = "%s%s%s" % (
                section['xpath'], ui_name_xpath, target_xpath.replace("./%s" % para['axes'], "/%s" % para['axes'])) if \
                section['xpath'] else None
            target_loc = element_root_loc.find_element_by_xpath(target_xpath)
            if complete_xpath and not para['ignore_hidden']: self.__history(para.copy(), {'xpath': complete_xpath,
                                                                                          'locator': target_loc})
        if complete_xpath: logger.info("[%s: '%s'] xpath: %s" % (
        para['element_type'], para['ui_name'] if para['ui_name'] else para['comment'], complete_xpath))
        return BasicElementOperation(ele_type=para['element_type'],
                                     ui_name=para['ui_name'] if para['ui_name'] else para['comment'],
                                     ele_loc=target_loc, ele_xpath=complete_xpath)

    # def __webElement(self, **kwargs):
    #     para = {'element_type':None,'attr':None, 'attr_partial':True, 'ui_name':None, 'ui_name_partial':False, 'ignore_hidden':False, 'axes':'descendant', 'num':1, 'section':None, 'comment':None}
    #     para.update(kwargs)
    #     para['element_type'] = inspect.getframeinfo(inspect.currentframe().f_back)[2]
    #     ui_name_xpath = "/descendant::*[text()[normalize-space() = '%s']]" % para['ui_name'] if not para['ui_name_partial'] else "/descendant::*[contains(normalize-space(text()), '%s')]" % para['ui_name']
    #     self.element_types = {"inputbox" : "input[@type='text' or @type='password' or @type='email' or @type='search'or @type='number' or not(@type)]",
    #                     "checkbox" : "input[@type='checkbox']",
    #                     "select" : "select",
    #                     "switch" : "label[@class='switch']",
    #                     "radiobutton" : "input[@type='radio']",
    #                     "textarea" : "textarea",
    #                     "uploadfile" : "input[@type='file']",
    #                     "icon" : "*[contains(@class,'{0}') or contains(@data-bind,'{0}') or contains(@*,'{0}') or contains(@id,'{0}') or contains(@aria-describedby,'{0}')]".format(para['attr']) if para['attr_partial'] else "*[@class='{0}' or @name='{0}' or @id='{0}' or @aria-describedby='{0}']".format(para['attr'])}
    #     para['section'] = {'section':para['section'], 'target':para['ui_name'] if para['ui_name'] else self.element_types[para['element_type']], 'ui_name_partial':para['ui_name_partial'],'ignore_hidden':para['ignore_hidden']}
    #
    #     history = self.__history(para.copy())
    #     if history:
    #         complete_xpath = history['xpath']
    #         target_loc = history['locator']
    #     else:
    #         section = self.section(para['section'])
    #         section_loc = section['loc']
    #         if not para['ui_name']:
    #             element_root_loc = section_loc
    #             if para['ignore_hidden']:
    #                 i = 1
    #                 while not section_loc.find_element_by_xpath("./descendant::%s[%s]" % (self.element_types[para['element_type']],i)).is_displayed():
    #                     i += 1
    #                 para['num'] = i
    #             target_xpath = "./descendant::%s[%s]" % (self.element_types[para['element_type']],para['num'])
    #             complete_xpath = target_xpath.replace("./descendant","%s/descendant" % section['xpath']) if section['xpath'] else None
    #         else:
    #             if para['ignore_hidden']:
    #                 i = 1
    #                 while not section_loc.find_element_by_xpath(".%s[%s]" % (ui_name_xpath,i)).is_displayed():
    #                     i += 1
    #                 ui_name_xpath = "%s[%s]" % (ui_name_xpath,i)
    #             while True:
    #                 element_root_loc = section_loc.find_element_by_xpath(".%s" % ui_name_xpath)
    #                 target_xpath = "./%s::%s[%s]" % (para['axes'],self.element_types[para['element_type']],para['num'])
    #                 if para['axes'] == 'descendant' and not self.is_element_present(".//%s" % self.element_types[para['element_type']], element_root_loc):
    #                     ui_name_xpath += "/parent::*"
    #                 else:
    #                     break
    #             complete_xpath = "%s%s%s" % (section['xpath'],ui_name_xpath,target_xpath.replace("./%s" % para['axes'],"/%s" % para['axes'])) if section['xpath'] else None
    #         target_loc = element_root_loc.find_element_by_xpath(target_xpath)
    #         if complete_xpath and not para['ignore_hidden']: self.__history(para.copy(),{'xpath':complete_xpath,'locator':target_loc})
    #     if complete_xpath: logger.info("[%s: '%s'] xpath: %s" % (para['element_type'],para['ui_name'] if para['ui_name'] else para['comment'],complete_xpath))
    #     return BasicElementOperation(ele_type=para['element_type'],ui_name=para['ui_name'] if para['ui_name'] else para['comment'],ele_loc=target_loc,ele_xpath=complete_xpath)

    def __webElement2(self, **kwargs):
        para = {'element_type': None, 'ui_name': None, 'ignore_hidden': False, 'num': 1, 'section': None}
        para.update(kwargs)
        para['element_type'] = inspect.getframeinfo(inspect.currentframe().f_back)[2]
        web3 = self.__webElement3(para)
        if web3:
            return web3
        self.element_types = {
            "text": "*[text()[normalize-space() = '%s']][%s]" % (para['ui_name'], para['num']) if "'" not in para[
                'ui_name'] else '*[text()[normalize-space() = "%s"]][%s]' % (para['ui_name'], para['num']),
            "link": "a[.//text()[normalize-space() = '%s']][%s]" % (para['ui_name'], para['num']),
            "button": '|'.join(["input[@type='button' or @type='submit'][@value='{0}']",
                                "button[.//text()[normalize-space() = '{0}']]",
                                "*[@role='button' and .//text()[normalize-space() = '{0}']]"]).format(para['ui_name'])}
        para['section'] = {'section': para['section'],
                           'target': para['ui_name'] if para['ui_name'] else self.element_types[para['element_type']],
                           'ui_name_partial': False, 'ignore_hidden': para['ignore_hidden']}
        history = self.__history(para.copy())
        if history:
            complete_xpath = history['xpath']
            target_loc = history['locator']
        else:
            section = self.section(para['section'])
            target_xpath = "./descendant::%s" % self.element_types[para['element_type']].replace("|", "|./descendant::")
            complete_xpath = target_xpath.replace("./descendant", "%s/descendant" % section['xpath']) if section[
                'xpath'] else None
            target_loc = section['loc'].find_element_by_xpath(target_xpath)
            if complete_xpath and not para['ignore_hidden']: self.__history(para.copy(), {'xpath': complete_xpath,
                                                                                          'locator': target_loc})
        if complete_xpath: logger.info("[%s: '%s'] xpath: %s" % (para['element_type'], para['ui_name'], complete_xpath))
        return BasicElementOperation(ele_type=para['element_type'], ui_name=para['ui_name'], ele_loc=target_loc,
                                     ele_xpath=complete_xpath)
    # def __webElement2(self, **kwargs):
    #     para = {'element_type':None, 'ui_name':None, 'ignore_hidden':False, 'num':1, 'section':None}
    #     para.update(kwargs)
    #     para['element_type'] = inspect.getframeinfo(inspect.currentframe().f_back)[2]
    #     self.element_types = {"text" : "*[text()[normalize-space() = '%s']][%s]" % (para['ui_name'],para['num']) if "'" not in para['ui_name'] else '*[text()[normalize-space() = "%s"]][%s]' % (para['ui_name'],para['num']),
    #                         "link" : "a[.//text()[normalize-space() = '%s']][%s]" % (para['ui_name'],para['num']),
    #                         "button" : '|'.join(["input[@type='button' or @type='submit'][@value='{0}']",
    #                                         "button[.//text()[normalize-space() = '{0}']]",
    #                                         "*[@role='button' and .//text()[normalize-space() = '{0}']]"]).format(para['ui_name'])}
    #     para['section'] = {'section':para['section'], 'target':para['ui_name'] if para['ui_name'] else self.element_types[para['element_type']], 'ui_name_partial':False, 'ignore_hidden':para['ignore_hidden']}
    #     history = self.__history(para.copy())
    #     if history:
    #         complete_xpath = history['xpath']
    #         target_loc = history['locator']
    #     else:
    #         section = self.section(para['section'])
    #         target_xpath = "./descendant::%s" % self.element_types[para['element_type']].replace("|","|./descendant::")
    #         complete_xpath = target_xpath.replace("./descendant","%s/descendant" % section['xpath']) if section['xpath'] else None
    #         target_loc = section['loc'].find_element_by_xpath(target_xpath)
    #         if complete_xpath and not para['ignore_hidden']: self.__history(para.copy(),{'xpath':complete_xpath,'locator':target_loc})
    #     if complete_xpath: logger.info("[%s: '%s'] xpath: %s" % (para['element_type'],para['ui_name'],complete_xpath))
    #     return BasicElementOperation(ele_type=para['element_type'],ui_name=para['ui_name'],ele_loc=target_loc,ele_xpath=complete_xpath)
    #
    # ########################
    # # This Description is suitable for the 'inputbox','checkbox','radiobutton','select','textarea','icon'.
    # ########################
    # """
    # Description: Locate the specified element in WEB UI.
    # General Options:
    #     ui_name:            The display name of element in the WEB UI.
    #     attr:               Using attribute to locate the element, this attribute can be used only in the 'icon' method. Acceptable value: The attribute of element. Defalut value: None
    #     ignore_hidden:      ignore the hidden text in the WEB UI or not. Acceptable value: True/False. Defalut value: False
    #     axes:               XPath Axes. 'axes' parameter accept following value. Defalut value: None
    #         ancestor:           Selects all ancestors (parent, grandparent, etc.) of the current node
    #         ancestor-or-self:   Selects all ancestors (parent, grandparent, etc.) of the current node and the current node itself
    #         attribute:          Selects all attributes of the current node
    #         child:              Selects all children of the current node
    #         descendant:         Selects all descendants (children, grandchildren, etc.) of the current node
    #         descendant-or-self: Selects all descendants (children, grandchildren, etc.) of the current node and the current node itself
    #         following:          Selects everything in the document after the closing tag of the current node
    #         following-sibling:  Selects all siblings after the current node
    #         namespace:          Selects all namespace nodes of the current node
    #         parent:             Selects the parent of the current node
    #         preceding:          Selects all nodes that appear before the current node in the document, except ancestors, attribute nodes and namespace nodes
    #         preceding-sibling:  Selects all siblings before the current node
    #         self:               Selects the current node
    #     num:                Specified a element if more than one element belong to a UI text. Acceptable value: int. Defalut value: 1
    #     section:            A locator which is used to narrow down the scope when the current page include more than one element with the same name.
    #                         Acceptable value: String/WebElement. Defalut value: None
    #     ui_name_partial:    Defalut value: False. If the ui_name contains "&nbsp;" in header or tail, you can set it as True to strip it.
    # Return: BasicElementOperation instance.
    # """

    def __webElement3(self, para):
        if 'id' in para:
            ele_loc = self.driver.find_element_by_id(para['id'])
            if not para['ui_name']: para['ui_name'] = "id:%s" % para['id']
        elif 'name' in para:
            ele_loc = self.driver.find_element_by_name(para['name'])
            if not para['ui_name']: para['ui_name'] = "name:%s" % para['name']
        elif 'cls' in para:
            ele_loc = self.driver.find_element_by_class_name(para['cls'])
            if not para['ui_name']: para['ui_name'] = "class:%s" % para['cls']
        else:
            ele_loc = None
        return BasicElementOperation(ele_type=para['element_type'], ui_name=para['ui_name'], ele_loc=ele_loc,
                                     ele_xpath=None) if ele_loc else None

        ########################
        # This Description is suitable for the 'inputbox','checkbox','radiobutton','select','textarea','icon'.
        ########################

    """
    Description: Locate the specified element in WEB UI.
    General Options:
        ui_name:            The display name of element in the WEB UI.
        attr:               Using attribute to locate the element, this attribute can be used only in the 'icon' method. Acceptable value: The attribute of element. Defalut value: None
        ignore_hidden:      ignore the hidden text in the WEB UI or not. Acceptable value: True/False. Defalut value: False
        axes:               XPath Axes. 'axes' parameter accept following value. Defalut value: None
            ancestor:           Selects all ancestors (parent, grandparent, etc.) of the current node
            ancestor-or-self:   Selects all ancestors (parent, grandparent, etc.) of the current node and the current node itself
            attribute:          Selects all attributes of the current node
            child:              Selects all children of the current node
            descendant:         Selects all descendants (children, grandchildren, etc.) of the current node
            descendant-or-self: Selects all descendants (children, grandchildren, etc.) of the current node and the current node itself
            following:          Selects everything in the document after the closing tag of the current node
            following-sibling:  Selects all siblings after the current node
            namespace:          Selects all namespace nodes of the current node
            parent:             Selects the parent of the current node
            preceding:          Selects all nodes that appear before the current node in the document, except ancestors, attribute nodes and namespace nodes
            preceding-sibling:  Selects all siblings before the current node
            self:               Selects the current node
        num:                Specified a element if more than one element belong to a UI text. Acceptable value: int. Defalut value: 1
        section:            A locator which is used to narrow down the scope when the current page include more than one element with the same name.
                            Acceptable value: String/WebElement. Defalut value: None
        ui_name_partial:    Defalut value: False. If the ui_name contains "&nbsp;" in header or tail, you can set it as True to strip it.
    Return: BasicElementOperation instance.
    """
    def inputbox(self, **kwargs):
        return self.__webElement(**kwargs)
  
    def checkbox(self, **kwargs):
        return self.__webElement(**kwargs)
    
    def radiobutton(self, **kwargs):
        return self.__webElement(**kwargs)
        
    def select(self, **kwargs):
        return self.__webElement(**kwargs)
    
    def switch(self, **kwargs):
        return self.__webElement(**kwargs)
    
    def textarea(self, **kwargs):
        return self.__webElement(**kwargs)
    
    def uploadfile(self, **kwargs):
        return self.__webElement(**kwargs)

    def icon(self, **kwargs):
        return self.__webElement(**kwargs)
    
    ########################
    # This Description is suitable for the 'link','button','text'.
    ########################
    """
    Description: Locate the specified element in WEB UI.
    General Options:
        ui_name:        The display name of element in the WEB UI.
        ignore_hidden:  ignore the hidden text in the WEB UI or not. Acceptable value: True/False. Defalut value: False
        num:            Specified a element if more than one element belong to a UI text. Acceptable value: int. Defalut value: 1
        section:        A locator which is used to narrow down the scope when the current page include more than one element with the same name.
                        Acceptable value: String/WebElement. Defalut value: None
    Return: BasicElementOperation instance.
    """
    def link(self, **kwargs):
        return self.__webElement2(**kwargs)
        
    def button(self, **kwargs):
        return self.__webElement2(**kwargs)
    
    def text(self, **kwargs):
        return self.__webElement2(**kwargs)
        
    def auto_detect(self, **kwargs):
        """
        element_type:       Variable name in the resources, and the variable name should include the element type. example: "inputbox xxx"
        other parameters:   According to the 'element_type', the parameters are difference. See the description of element type for details.
        Return:             BasicElementOperation instance.
        """
        element_type = re.match(r'(\S+)',kwargs["element_type"]).group(1)
        return eval("self.%s(**kwargs)" % element_type)
            
        
class BasicElementOperation(object):
    def __init__(self,ele_type,ui_name=None,ele_loc=None,ele_xpath=None):
        self.type = ele_type
        self.ui_name = ui_name
        self.loc = ele_loc
        self.xpath = ('xpath',ele_xpath) if ele_xpath else None
    
    def is_existed(self):
        """
        Check the element which is in the BasicElement history is existed in the page.
        """
        if self.xpath:
            status = BasicElement().is_element_present(self.xpath[1])
            logger.info("[%s: '%s'] is existed: %s" % (self.type,self.ui_name,status))
            return status
        else:
            raise Exception("[%s: '%s'] xpath is None." % (self.type,self.ui_name))
        
    @property
    def text(self):
        text = self.loc.text
        logger.info("[%s: '%s'] text: %s" % (self.type,self.ui_name,text))
        return text
    
    @property    
    def attr_class(self):
        attr = self.loc.get_attribute('class')
        return attr
    
    def is_displayed(self):
        status = self.loc.is_displayed()
        logger.info("[%s: '%s'] is displayed: %s" % (self.type,self.ui_name,status))
        return status
    
    def is_enabled(self):
        status = self.loc.is_enabled()
        logger.info("[%s: '%s'] is enabled: %s" % (self.type,self.ui_name,status))
        return status
    
    def click(self,interval=0):
        self.loc.click()
        logger.info("[%s: '%s'] is clicked, and wait %s seconds." % (self.type,self.ui_name,interval))
        time.sleep(interval)
        
    def set(self, value=None):
        """
        Description: Set the value in the specified element. 
        Return: The value of the specified element.
        """
        logger.info("[%s: '%s'] is set as '%s'." % (self.type,self.ui_name,value))
        if self.type == "inputbox" or self.type == "textarea":
            self.loc.clear()
            self.loc.send_keys(value)
        elif self.type == "checkbox":
            if self.loc.is_selected() ^ value:
                self.loc.click()
        elif self.type == "radiobutton":
            self.loc.click()
        elif self.type == "select":
            Select(self.loc).select_by_visible_text(value)
        elif self.type == "switch":
            if self.loc.find_element_by_xpath('./input').is_selected() ^ value:
                self.loc.click()
        elif self.type == "uploadfile":
            self.loc.send_keys(value)
        else:
            pass
    
    @property
    def value(self):
        """
        Description: Get the current value of the specified element. 
        Return: The value of the specified element.
        """
        if self.type == "inputbox" or self.type == "textarea":
            val = self.loc.get_attribute("value")
        elif self.type == "checkbox" or self.type == "radiobutton":
            val = self.loc.is_selected()
        elif self.type == "select":
            val = Select(self.loc).first_selected_option.text.strip()
        elif self.type == "switch":
            val = self.loc.find_element_by_xpath('./input').is_selected()
        else:
            pass
        logger.info("[%s: '%s'] value: %s" % (self.type,self.ui_name,val))
        return val
        
    @property
    def options(self):
        """
        Description: Get all options of the specified element.
        Return: The all options of the specified element.
        """
        if self.type == "select":
            val = [x.text for x in Select(self.loc).options]
        else:
            pass
        logger.info("[%s: '%s'] options: %s" % (self.type,self.ui_name,val))
        return val
