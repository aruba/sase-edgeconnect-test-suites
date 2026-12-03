import logging
from api.common.sel import Sel
from api.common.loaduielements import LoadUIElements
from api.common.globals import ApMgmGlobals
from api.common.basicelement import BasicElement

from selenium.common.exceptions import NoAlertPresentException,TimeoutException

logger=logging.getLogger(__name__)

class Login(object):
    """
    Login GMS UI
    """
    def __init__(self, sp=None):
        if sp == None:
            self.host = ApMgmGlobals.getAppliance()
        else:
            self.host = sp
        if ApMgmGlobals.APPLIANCEVERSION:
            logging.info('Appliance version is: ' + ApMgmGlobals.APPLIANCEVERSION)
        self.login_url = "https://" + self.host['mgmt_addr']
        self.ui = LoadUIElements("ap")
        self.ui.readUIData("Apmgm_ui_resources")
        self.alerttxt = None
        self.sel = Sel()
        self.be = BasicElement()
        self.el = self.be.el['vxoa_login']

    def login(self, username=None, password=None):
        """
        username: username to login appliance
        password: password to login appliance
        The default username/password value is from testbed infomation
        Return: True/False
        """
        if username is None:
            username = self.host["login"]
        if password is None:
            password = self.host["password"]
        self.sel.openURL(self.login_url)
        try:
            self.be.wait(60).until(self.be.ec.visibility_of_element_located(self.be.button(ui_name=self.el['button login']).xpath))
            self.be.wait(60).until(self.be.ec.element_to_be_clickable(self.be.button(ui_name=self.el['button login']).xpath))
        except:
            logger.info("Can not navigate to login page. Reopen the browser.")
            self.sel.quit()
            self.sel.driver = self.be.driver = ApMgmGlobals.getWebDriver()
            self.sel.openURL(self.login_url)
            self.be.wait(60).until(self.be.ec.visibility_of_element_located(self.be.button(ui_name=self.el['button login']).xpath))
            self.be.wait(60).until(self.be.ec.element_to_be_clickable(self.be.button(ui_name=self.el['button login']).xpath))
        self.be.inputbox(ui_name=self.el['inputbox username']).set(username)
        self.be.inputbox(ui_name=self.el['inputbox password']).set(password)
        self.be.button(ui_name=self.el['button login']).click(5)
        try:
            alerttxt= self.sel.alert("text")
            logger.info("Alert: %s" % alerttxt)
            self.sel.alert("cancel")
            return False
        except NoAlertPresentException:
            try:
                self.be.wait(120).until(self.be.ec.presence_of_element_located(('id', 'headerUser')))
                self.be.wait(60).until(self.be.ec.text_to_be_present_in_element(self.be.icon(attr=self.el['icon login_user'],attr_partial=False).xpath, username))
                self.be.wait(60).until(self.be.ec.invisibility_of_element_located(('id', 'waitingDialog')))
                return True
            except Exception as e:
                logger.info("Exception: %s" % e)
                return False

    def getLoginMsg(self):
        return self.ui.getLocator("text_login_msg").text
    
    def getBanner(self):
        return self.ui.getLocator("text_login_banner").text.strip()
