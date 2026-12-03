from .report import TabReport

class Httpscertificate(TabReport):
    """
    Load Https certificate dialog from UI
    """
    def __init__(self):
        super(Httpscertificate, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link gms_administration'], self.be.el['gms_main_menu']['link ga_https_certificate']]
        self.el = self.be.el['gms_https_certificate']

