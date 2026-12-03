import logging
from api.common.sel import Sel
from api.common.globals import GmsTestGlobals
from api.common.basicelement import BasicElement
from api.gms.gmsutils import *
import lab_credentials

logger=logging.getLogger(__name__)

class Login(object):
    def __init__(self):
        self.host = GmsTestGlobals.getGMSHost()
        if GmsTestGlobals.GMSVERSION:
            logging.info('GMS version is: ' + GmsTestGlobals.GMSVERSION)
        self.login_url = "https://" + self.host['mgmt_addr']
        self.sel = Sel()
        self.be = BasicElement()
        self.el = self.be.el['gms_login']

    def login(self, username=None, password=None, method=None,change_passwd=False,new_password=None):
        """
        username: username to login GMS
        password: password to login GMS
        The default username/password value is from testbed infomation
        Return: True/False
        """
        if username is None:
            username = self.host["login"]
        if password is None:
            password = self.host["password"]
        if new_password is None:
            new_password = lab_credentials.get('lab_password')
        self.sel.openURL(self.login_url)
        if not self.be.is_element_present(('id', self.el['id login_button']), timeout=10):
            dismissNotification()
            closeNotification()
            self.be.link(ui_name=self.el['link logout']).click(1)
            self.be.wait(20).until(self.be.ec.visibility_of_element_located(self.be.button(ui_name=self.be.el['vxoa_login']['button login']).xpath))
            self.sel.quit()
            self.sel.driver = self.be.driver = GmsTestGlobals.getWebDriver()
            self.sel.openURL(self.login_url)
            if not self.be.is_element_present(('id', self.el['id login_button']), timeout=10):
                return False
        self.be.wait(30).until(self.be.ec.element_to_be_clickable(('id', self.el['id login_button'])))
        self.be.inputbox(id=self.el['id user_name']).set(username)
        self.be.inputbox(id=self.el['id user_password']).set(password)
        if method != None:
            self.be.select(id=self.el["id login_selector"]).set(method)
        self.be.button(id=self.el['id login_button']).click(1)
        self.be.wait(30).until(self.be.ec.invisibility_of_element_located(('id',self.be.el['common_element']['id waiting_dialog'])))
        #added to handle fresh GMS deployments
        try:
            self.be.wait(30).until(
                self.be.ec.visibility_of_element_located(('id', self.el['id eulaagreebutton'])))
            self.be.button(id=self.el['id eulaagreebutton']).click(1)
        except Exception as error:
            logger.info(error)


        if self.be.is_element_present(('id', self.el['id header-title']),timeout=30):
            self.be.wait(60).until(self.be.ec.element_to_be_clickable(('id', self.el['id login_user'])))
            login_user = self.be.text(id=self.el['id login_user']).text
            logger.info("Login user name: %s" % login_user)
            time.sleep(5)
            dismissNotification()
            closeNotification()
            # self.be.button(id="theme-toggles").click(5)
            # dismissNotification()
            if change_passwd:
                try:
                    self.be.wait(30).until(
                        self.be.ec.visibility_of_element_located(('id', self.el['id chgpwd'])))
                    self.be.inputbox(id=self.el['id chgpwd']).set(new_password)
                    self.be.inputbox(id=self.el['id cfmpwd']).set(new_password)
                    self.be.button(id=self.el['id submitnewpasswordbtn']).click(1)
                except Exception as error:
                    logger.info(error)
                    raise

            return login_user == username
        else:
            err = self.be.text(id=self.be.el['common_element']['id global_msg_txt']).text
            logger.info(err)
            return False

    def oauth_login(self, username, password):
        self.sel.openURL(self.login_url)
        self.be.wait(30).until(self.be.ec.element_to_be_clickable(('class name', self.el['cls oauth_btn'])))
        self.be.button(cls=self.el['cls oauth_btn']).click(1)
        self.be.wait(30).until(self.be.ec.element_to_be_clickable(('id', self.el['id okta_submit'])))
        self.be.inputbox(id=self.el['id okta_username']).set(username)
        self.be.inputbox(id=self.el['id okta_password']).set(password)
        self.be.button(id=self.el['id okta_submit']).click(10)
        curr_url = self.sel.currentURL()
        logger.info("Current url: %s Login url: %s" % (curr_url,self.login_url))
        if curr_url.startswith(self.login_url):
            if self.be.is_element_present(('id', self.el['id header-title']),timeout=5):
                self.be.wait(60).until(self.be.ec.element_to_be_clickable(('id', self.el['id login_user'])))
                login_user = self.be.text(id=self.el['id login_user']).text
                logger.info("Login user name: %s" % login_user)
                return login_user == username
            else:
                err = self.be.text(id=self.be.el['common_element']['id global_msg_txt']).text
                logger.info(err)
                return False
        else:
            err = self.be.text(cls=self.el['cls okta_err']).text
            logger.info(err)
            return False

    def saml_login(self, username, password, login_btn_text=None):
        self.sel.openURL(self.login_url)
        self.be.wait(30).until(self.be.ec.element_to_be_clickable(('class name', self.el['cls saml_btn'])))
        if login_btn_text:
            self.be.button(ui_name=login_btn_text).click(1)
        else:
            self.be.button(cls=self.el['cls saml_btn']).click(1)
        self.be.wait(30).until(self.be.ec.element_to_be_clickable(('id', self.el['id okta_submit'])))
        self.be.inputbox(id=self.el['id okta_username']).set(username)
        self.be.inputbox(id=self.el['id okta_password']).set(password)
        self.be.button(id=self.el['id okta_submit']).click(10)
        curr_url = self.sel.currentURL()
        logger.info("Current url: %s Login url: %s" % (curr_url, self.login_url))
        if curr_url.startswith(self.login_url):
            if self.be.is_element_present(('id', self.el['id header-title']), timeout=5):
                self.be.wait(60).until(self.be.ec.element_to_be_clickable(('id', self.el['id login_user'])))
                login_user = self.be.text(id=self.el['id login_user']).text
                logger.info("Login user name: %s" % login_user)
                return login_user == username
            else:
                err = self.be.text(id=self.be.el['common_element']['id global_msg_txt']).text
                logger.info(err)
                return False
        else:
            err = self.be.text(cls=self.el['cls okta_err']).text
            logger.info(err)
            return False

    def getbriefInfo(self):
        """
        Get the brief infomation from GMS website header
        Return: the brief infomation - {"Uptime": "12h 1m 12s", "Release": "6.1.0.19294"}
        """
        release = self.be.text(id=self.el['id header-release']).text
        uptime = self.be.text(id=self.el['id header-uptime']).text
        login_user = self.be.text(id=self.el['id login_user']).text
        return {'Uptime':uptime, 'Release':release, 'User':login_user}
