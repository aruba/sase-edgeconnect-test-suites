import logging
import time
from api.common.loaduielements import LoadUIElements

logger=logging.getLogger(__name__)

class Logout(object):
    """
    Logout GMS UI
    """
    def __init__(self):
        self.ui = LoadUIElements()
        self.ui.readUIData("Gms_ui_resources")

    def logout(self):
        for i in range(10):
            if self.ui.checkLocatorPresent("button_noty_release_dismiss", 1):
                self.ui.getLocator("button_noty_release_dismiss").click()
                time.sleep(3)
            else:
                break
        self.ui.getLocator("link_logout").click()
        if self.ui.checkLocatorPresent("text_login_msg"):
            logout_msg = self.ui.getLocator("text_login_msg").text
            logger.info("logout message: %s" % logout_msg)
            return True
        return False
