from .report import TabReport

class Domains(TabReport):
    """
    Load Domains from UI
    """
    def __init__(self):
        super(Domains, self).__init__()
        self.el = self.be.el['gms_domains']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],self.be.el['gms_main_menu']['link tabs_domain']]
