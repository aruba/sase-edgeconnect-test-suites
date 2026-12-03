from .report import TabReport

class RebootServer(TabReport):
    def __init__(self):
        super(RebootServer, self).__init__()
        self.el = self.be.el['gms_reboot_server']
        self.menu_nav = [self.be.el['gms_main_menu']['link gms_administration'],self.be.el['gms_main_menu']['link ga_reboot_server']]
