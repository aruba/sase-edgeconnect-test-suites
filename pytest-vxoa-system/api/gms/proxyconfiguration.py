from .report import TabReport

class ProxyConfiguration(TabReport):
    """
    Load Proxy Configuration dialog from UI
    """
    def __init__(self):
        super(ProxyConfiguration, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link gms_administration'], self.be.el['gms_main_menu']['link ga_proxy_configuration']]
        self.el = self.be.el['gms_proxy_configuration']

