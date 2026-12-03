from .report import TabReport

class Jitter(TabReport):
    """
    Load jitter from UI
    """
    def __init__(self):
        super(Jitter, self).__init__()
        self.el = self.be.el['gms_jitter']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],(self.be.el['gms_main_menu']['link tabs_summary'],8)]
