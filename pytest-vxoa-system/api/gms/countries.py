from .report import TabReport

class Countries(TabReport):
    """
    Load Countries from UI
    """
    def __init__(self):
        super(Countries, self).__init__()
        self.el = self.be.el['gms_countries']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],self.be.el['gms_main_menu']['link tabs_countries']]
