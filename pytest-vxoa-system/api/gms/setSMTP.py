from .report import TabReport

class SetSMTP(TabReport):
    """
    Class for SMTP server setting.
    """
    def __init__(self):
        super(SetSMTP, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link gms_administration'],self.be.el['gms_main_menu']['link ga_smtp_server_settings']]
        self.el = self.be.el['gms_set_smtp']
        
