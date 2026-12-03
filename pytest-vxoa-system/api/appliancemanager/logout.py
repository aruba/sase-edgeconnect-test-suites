import time
import urllib.request, urllib.error, urllib.parse
import logging
from api.common.basicelement import BasicElement
from api.common.sel import Sel
logger=logging.getLogger(__name__)

class Logout(object):
    """
    Logout Appliance WebUI
    """
    def __init__(self):
        self.be = BasicElement()
        self.el = self.be.el['vxoa_logout']
        self.sel = Sel()

    def logout(self):
        time.sleep(2)
        try:
            btn_savechange = self.be.button(ui_name=self.el['button save_changes'])
            if btn_savechange.is_displayed():
                btn_savechange.click()
                self.be.wait(10).until(self.be.ec.invisibility_of_element_located(btn_savechange.xpath))
            self.be.link(ui_name=self.el['link logout']).click(1)
            self.be.wait(10).until(self.be.ec.visibility_of_element_located(self.be.button(ui_name=self.be.el['vxoa_login']['button login']).xpath))
            return True
        except:
            return False
