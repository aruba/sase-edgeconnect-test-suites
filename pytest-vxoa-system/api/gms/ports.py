from .report import TabReport

class Ports(TabReport):
    """
    Load Ports from UI
    """
    def __init__(self):
        super(Ports, self).__init__()
        self.el = self.be.el['gms_ports']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],self.be.el['gms_main_menu']['link tabs_ports']]
