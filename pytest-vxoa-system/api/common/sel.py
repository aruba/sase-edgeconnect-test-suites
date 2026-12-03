import logging
from api.common.globals import GmsTestGlobals
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
import sys
import os
import urllib.request, urllib.error, urllib.parse

logger=logging.getLogger(__name__)

class Sel(object):
    """
    Browser Operation for Selenium 
    """
    def __init__(self):
        self.driver = GmsTestGlobals.getWebDriver()

    def refresh(self):
        """
        Refresh the web page
        """
        self.driver.refresh()

    def quit(self):
        """
        Close browser
        """
        try:
            for win in self.driver.window_handles:
                self.driver.switch_to_window(win)
                for cookie in self.driver.get_cookies():
                    url = ''
                    if cookie['name'] == 'vxoaSessionID': url = 'https://'+cookie['domain']+'/rest/json/logout'
                    if cookie['name'] == 'gmsSessionID': url = 'https://'+cookie['domain']+'/gms/rest/authentication/logout'
                    if url:
                        logger.info("Logout URL %s" % url)
                        request = urllib.request.Request(url)
                        request.add_header('Cookie', cookie['name']+'='+cookie['value'])
                        response = urllib.request.urlopen(request)
        except:
            pass
        try:
            self.driver.quit()
            logger.info("Closed webdriver successfully!")
        finally:
            GmsTestGlobals.WEBDRIVER = None

    def title(self):
        """
        Get the current window title
        """
        return self.driver.title

    def openNewWindow(self):
        """
        Open a new window
        Return: the handle of new window
        """
        # create an anchor tag and append it to current page
        js = "var anchorTag = document.createElement('a');"
        js += "anchorTag.appendChild(document.createTextNode('selenium-new-window'));"
        js += "anchorTag.setAttribute('id', 'selenium-new-window');"
        js += "anchorTag.setAttribute('href', 'about:blank');"
        js += "anchorTag.setAttribute('style', 'display:block;');"
        js += "document.getElementsByClassName('siteheader')[0].appendChild(anchorTag);"
        self.driver.execute_script(js)
        # press 'shift' key, force to open a new window, not a tab
        ActionChains(self.driver).key_down(Keys.SHIFT).perform()
        self.driver.find_element_by_id("selenium-new-window").click()
        ActionChains(self.driver).key_up(Keys.SHIFT).perform()
        # refresh the page so as to remove the anchor tag
        self.driver.refresh()
        return self.driver.window_handles[-1]

    def getCurrentWindow(self):
        """
        Get the handle of the current window
        """
        return self.driver.current_window_handle

    def getAllWindows(self):
        """
        Get the handles of all windows
        """
        return self.driver.window_handles

    def switchWindow(self, window_handle):
        """
        Switch focus to the specified window
        window_handle: the handle of window to switch
        """
        self.driver.switch_to_window(window_handle)

    def closeCurrentWindow(self):
        """
        Close the current window
        After close, need to switch focus to the specified window
        """
        self.driver.close()

    def alert(self, action):
        """
        Do action for the alart dialog
        action: ok/cancel/text
        """
        alert = self.driver.switch_to_alert()
        if action == "text":
            return alert.text
        elif action == "ok":
            alert.accept()
        elif action == "cancel":
            alert.dismiss()
            
    def openURL(self, url):
        """
        Open an url in a brower window.
        """
        self.driver.get(url)
    
    def currentURL(self):
        """
        Get the current URL.
        """
        return self.driver.current_url

    def createScreenShotOnFailure(self, name):
        """
        Create screen shot when there is fialure or error.
        """
        if 'SCREENSHOTS_FOLDER' in os.environ:
            def_screenshots_folder = os.environ['SCREENSHOTS_FOLDER']
        else:
            def_screenshots_folder = '/tmp/'
        if sys.exc_info()[0]:
            image_name = def_screenshots_folder + '%s.png' % name
            logger.info('Creating screenshot %s' % image_name)
            self.driver.get_screenshot_as_file(image_name)
        else:
            pass
