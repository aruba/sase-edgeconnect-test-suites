from .report import TabReport
import time, logging

logger=logging.getLogger(__name__)

class GettingStartedWizard(TabReport):
    """
    Load alarm tab from UI
    """
    def __init__(self):
        super(GettingStartedWizard, self).__init__()
        self.el = self.be.el['gms_getting_started_wizard']
        self.menu_nav = [self.be.el['gms_main_menu']['link gms_administration'],self.be.el['gms_main_menu']['link ga_getting_started_wizard']]
    
    def isSummaryDialogDisplayed(self):
        dialog_loc = self.ui.getLocator("gsw_summary_dialog")
        return dialog_loc.is_displayed()
        
    def getSummary(self):
        conf_sum = {}
        div_loc = self.ui.getLocators("gsw_summary_data")
        for conf_line in div_loc:
            key = conf_line.find_element_by_class_name("wizSumLabel").text
            val = conf_line.find_element_by_class_name("wizSumData").text
            conf_sum[key] = val
        logger.info("Configuration Summary: %s" % conf_sum)
        return conf_sum
