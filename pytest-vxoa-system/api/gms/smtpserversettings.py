from .report import TabReport

class SMTP(TabReport):
    """
    Load SMTP Server Settings dialog from UI
    """
    def __init__(self):
        super(SMTP, self).__init__()
        self.el = self.be.el['gms_smtp_server_settings']
        self.menu_nav = [self.be.el['gms_main_menu']['link gms_administration'],self.be.el['gms_main_menu']['link ga_smtp_server_settings']]
    
    def configSMTP(self, settings):
        """
        Configure SMTP settings.
        """
        self.be.checkbox(ui_name=self.el['checkbox smtp_enable_ssl']).set(True)
        self.be.checkbox(ui_name=self.el['checkbox smtp_enable_authentication'], num=2).set(True)
        self.be.inputbox(ui_name=self.el['inputbox smtp_server']).set(settings[0])
        self.be.inputbox(ui_name=self.el['inputbox smtp_user'], num=2).set(settings[1])
        self.be.inputbox(ui_name=self.el['inputbox smtp_psw'], num=2).set(settings[2])
        self.be.inputbox(ui_name=self.el['inputbox smtp_email_sender']).set(settings[3])
        self.be.button(ui_name=self.el['button ok']).click(2)
        
