from .report import TabReport

class GmsServerInfo(TabReport):
    def __init__(self):
        super(GmsServerInfo, self).__init__()
        self.el = self.be.el['gms_server_info']
        self.menu_nav = [self.be.el['gms_main_menu']['link gms_administration'],self.be.el['gms_main_menu']['link ga_server_info']]