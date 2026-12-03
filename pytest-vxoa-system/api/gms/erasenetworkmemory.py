from .report import TabReport

class EraseNetworkMemory(TabReport):
    """
    Load Erase Network Memory dialog from UI
    """
    def __init__(self):
        super(EraseNetworkMemory, self).__init__()
        self.el = self.be.el['gms_erase_network_memory']
        self.menu_nav = [self.be.el['gms_main_menu']['link administration'],self.be.el['gms_main_menu']['link mtn_erase_net_mem']]
        self.tb = self.tb(table=self.el['text title'])
    
    def isEraseMsgDisplayed(self, message, timeout=60, poll_frequency=0.5):
        """
        Check if the erase message is displayed
        element: element name
        message: message needs to be checked
        timeout: number of seconds before timeout
        poll_frequency: sleep interval between calls
        return: True/False
        """
        return self.ui.waitTextDisplayed("erase_message", timeout, poll_frequency, message)
