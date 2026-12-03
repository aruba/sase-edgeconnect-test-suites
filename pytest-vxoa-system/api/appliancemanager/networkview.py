from selenium.common.exceptions import StaleElementReferenceException
from api.appliancemanager.appliancemgmt import ApplianceMgmt
import time
import logging
logger=logging.getLogger(__name__)

class NetworkView(ApplianceMgmt):
    def __init__(self):
        super(NetworkView, self).__init__(["Network View"])
        self.el = self.be.el['vxoa_network_view']
        self.ftb = self.tb(table=self.be.icon(attr=self.el['icon flow_grid_ctn']).xpath)
    
    def getOptimization(self):
        """
        Get Optimization status
        """
        return self.ui.getLocator("dashbrd_opt_btn").get_attribute("value")
    
    def setOptimization(self, value):
        """
        Set Optimization
        value: On/Off
        """
        if self.getOptimization() != value:
            self.ui.getLocator("dashbrd_opt_btn").click()
            time.sleep(1)
            txt = self.ui.getLocator("dashbrd_opt_confirm").text
            self.ui.getLocator("dashbrd_opt_btn_ok").click()
            time.sleep(1)
            return txt.replace("\n"," ")

    def verifyCurrFlowsCount(self, loops=10, interval=5, expected=0):
        """
        Check if current flows table is empty
        loops: times to check, default is 10
        interval: time interval, default is 5 seconds
        expected: expected flows count
        """
        for i in range(loops):
            try:
                cft = self.ftb.data()
            except StaleElementReferenceException:
                time.sleep(2)
                cft = self.ftb.data()
            if len(cft) == expected:
                return True
            else:
                time.sleep(interval)
        return False
