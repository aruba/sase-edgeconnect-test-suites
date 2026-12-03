from .report import TabReport

class Bypass(TabReport):
    """
    Load Bypass dialog from UI
    """
    def __init__(self):
        super(Bypass, self).__init__()
        self.el = self.be.el['gms_bypass']
        self.menu_nav = [self.be.el['gms_main_menu']['link administration'],self.be.el['gms_main_menu']['link mtn_bypass']]
        self.tb = self.tb(table=self.el['text title'])
    
    def isBypassMsgDisplayed(self, message, timeout=60, poll_frequency=0.5):
        """
        Check if the bypass message is displayed
        element: element name
        message: message needs to be checked
        timeout: number of seconds before timeout
        poll_frequency: sleep interval between calls
        return: True/False
        """
        return self.ui.waitTextDisplayed("bypass_message", timeout, poll_frequency, message)
    
    def enableBypass(self):
        """
        Select 'Enable' radio button
        """
        self.be.radiobutton(ui_name=self.el['radiobutton enable'], num=1).set()
    
    def disableBypass(self):
        """
        Select 'Disable' radio button
        """
        self.be.radiobutton(ui_name=self.el['radiobutton disable'], num=2).set()
        
