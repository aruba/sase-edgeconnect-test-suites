from .report import TabReport

class Uma(TabReport):
    """
    API for web page user menu access.
    """
    def __init__(self):
        super(Uma, self).__init__()
        self.el = self.be.el['gms_uma']
        self.menu_nav = [self.be.el['gms_main_menu']['link gms_administration'],self.be.el['gms_main_menu']['link ga_uma']]
        self.tb = self.tb(table=self.el['text def_title'])
